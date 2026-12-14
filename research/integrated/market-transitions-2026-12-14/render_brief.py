"""Render the reviewed market board as a portable, interactive HTML report."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GIT = "https://github.com/roylkng/market-research/tree/main/research/integrated/market-transitions-2026-12-14"


def read(path):
    return json.loads((ROOT / path).read_text())


def esc(value):
    return html.escape(str(value), quote=True)


def money(value, decimals=2):
    return f"₹{value:,.{decimals}f}"


def signed(value):
    return f"{value:+.2f}%".replace("-", "−")


def link(url, label):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "Market_Intelligence_2026-12-14_Evening.html")
    args = parser.parse_args()
    board = read("market-event-board.json")
    price = read("performance/seven-name-price-followthrough-2026-12-14.json")
    broader_quotes = read("performance/conditional-quotes-2026-12-14.json")
    plan = read("performance/original-comparison.json")
    horizons = plan["future_comparison"]["horizons_sessions"]
    assert horizons == price["registered_horizons_sessions"]
    primary = plan["future_comparison"]["primary_descriptive_horizon_sessions"]
    assert primary == price["primary_descriptive_horizon_sessions"]
    elgi = read("elgi/opportunity.json")
    tega = read("tega/cash-bridge.json")
    source_digests = []
    for folder in ["tega", "elgi"]:
        for s in read(f"{folder}/source-manifest.json")["original_pdf_sources"]:
            source_digests.append({"name": s["source_id"], "url": s["requested_url"], "sha256": s["sha256"], "bytes": s["bytes"]})
    for e in board["events"]:
        source_digests.append({"name": e["symbol"] + " 14 December", "url": e["source_url"], "sha256": e["source_sha256"]})
    for s in read("watchlist/source-manifest.json")["raw_acquisitions"]:
        if s["name"].endswith(".pdf"):
            source_digests.append({"name": s["name"], "url": s["requested_url"], "sha256": s["sha256"], "bytes": s["bytes"]})
    unique = {s["sha256"]: s for s in source_digests}
    source_digests = list(unique.values())
    event_cards = []
    for e in board["events"]:
        timing = e["exchange_disseminated_at_ist"][11:19] + " IST"
        blocks = "".join(f'<dt>{label}</dt><dd>{esc(e[key])}</dd>' for key, label in [
            ("facts", "Reported fact"), ("issuer_claim", "Issuer statement"),
            ("inference", "Our interpretation"), ("next_observation", "Next evidence"),
            ("decision_effect", "Research consequence"), ("do_not_infer", "Boundary")])
        event_cards.append(f'''<article class="event" data-family="{e['family']}" data-symbol="{e['symbol']}">
<div class="eyebrow">{esc(e['family'].replace('_',' '))} <span>{esc(e['symbol'])}</span></div>
<h3>{esc(e['title'])}</h3><p class="event-number">{esc(e['headline'])}</p>
<p class="stage">{esc(e['stage'].replace('_',' ').lower())}</p>
<p>{esc(e['inference'])}</p>
<details><summary>Evidence and next decision</summary><dl>{blocks}</dl>
<p class="small">{link(e['source_url'],'Original disclosure')} · PDF page(s) {', '.join(map(str,e['source_pages']))}<br>
NSE dissemination: 14 December {timing}. {'After the regular close.' if e['after_14_dec_regular_close'] else 'Before the regular close.'}
No same-session price reaction is established.</p><p class="hash">SHA256 {e['source_sha256']}</p></details></article>''')
    bars = []
    table_rows = []
    names = {"HDFCBANK": "HDFC Bank", "ICICIBANK": "ICICI Bank", "CMSINFO": "CMS Info Systems", "RSYSTEMS": "R Systems", "INFY": "Infosys", "TCS": "TCS", "POWERGRID": "Power Grid"}
    for row in price["rows"]:
        v = row["raw_price_change_pct"]
        width = abs(v) / 40 * 100
        left = 50 if v >= 0 else 50 - width
        group = row["group"]
        bars.append(f'<div class="bar-row" data-group="{group}"><span>{names[row["symbol"]]}</span><div class="plot"><i class="zero"></i><i class="bar {"negative" if v < 0 else "positive"}" style="left:{left:.5f}%;width:{width:.5f}%"></i></div><strong>{signed(v)}</strong></div>')
        table_rows.append(f'<tr><th>{names[row["symbol"]]}</th><td>{money(row["entry_close_inr"])}</td><td>{money(row["end_close_inr"])}</td><td>{signed(v)}</td><td>{"Original candidate" if group=="candidate" else "Other reviewed"}</td></tr>')
    horizon_cards = "".join(f'<div class="horizon"><strong>{h} sessions</strong><span>{"Primary" if h==primary else "Registered"}</span><progress max="{h}" value="{price["elapsed_completed_regular_sessions_after_entry"]}"></progress><small>10 elapsed · immature</small></div>' for h in horizons)
    broader_rows = "".join(f'<tr><th>{esc(r["symbol"])}</th><td>{money(r["quote"]["close_inr"])}</td><td>{signed(r["one_session_raw_price_change_pct"])}</td><td>{esc(r["prior_scorecard_latest_research_status"])}</td></tr>' for r in broader_quotes["records"])
    cash_rows = "".join(f'<tr><th>{esc(label)}</th><td>{money(value,3)} cr</td></tr>' for label, value in [
        ("Operating cash after cash tax",tega['cash_items_crore']['cfo']),
        ("Less gross cash capex",-tega['cash_items_crore']['cash_capex']),
        ("Less finance cost paid",-tega['cash_items_crore']['finance_paid']),
        ("Less lease interest and principal",-tega['cash_items_crore']['lease_interest_paid']-tega['cash_items_crore']['lease_principal_paid']),
        ("Selected residual",tega['selected_residual_crore']),
        ("Working-capital inflow included in CFO",tega['net_working_capital_contribution_crore']),
        ("Diagnostic residual excluding that inflow",tega['selected_residual_without_net_working_capital_cash_crore']),
    ])
    source_rows = "".join(f'<li>{link(s["url"],s["name"])}<code>{s["sha256"]}</code></li>' for s in source_digests)
    data = {"board": board, "elgi": elgi, "tega_cash_bridge": tega,
            "performance": {k: v for k, v in price.items() if k not in {"source_custody", "rows"}},
            "prices": [{k: v for k,v in r.items() if not k.endswith("raw_row")} for r in price["rows"]],
            "broader_quote_observations": broader_quotes,
            "source_digests": source_digests,
            "horizons_read_from_original_plan": horizons}
    data_json = json.dumps(data,ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    document = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Investment intelligence · 14 December 2026 evening</title>
<style>
:root{--bg:#f6f5ef;--paper:#fff;--ink:#172d30;--muted:#5e6c6c;--teal:#126b65;--lime:#dcebbf;--line:#d8dfd8;--amber:#9b611e;--red:#a4493e;--pale:#eaf3ef}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:var(--teal);text-underline-offset:3px}button,select,input{font:inherit}button{cursor:pointer}header{background:#163f40;color:#f5f7ed;padding:42px max(5vw,20px) 36px}header .wrap,main{max-width:1200px;margin:auto}h1{font-size:clamp(32px,4vw,52px);line-height:1.08;letter-spacing:-1.3px;max-width:900px;margin:14px 0 18px}h2{font-size:28px;letter-spacing:-.5px;margin:0 0 20px}h3{font-size:21px;line-height:1.25;margin:12px 0}p{margin:0 0 14px}.eyebrow{text-transform:uppercase;letter-spacing:1.5px;font-size:12px;font-weight:750}.eyebrow span{float:right;letter-spacing:.4px}.lede{font-size:19px;max-width:850px;color:#deebe2}nav{position:sticky;top:0;z-index:5;background:#fffef9eb;backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:13px max(5vw,20px);display:flex;gap:23px;flex-wrap:wrap}nav a{font-size:14px;text-decoration:none;font-weight:700}main{padding:32px 20px 60px}section{scroll-margin-top:78px;margin:0 0 44px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}.triple{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.card,.event{background:var(--paper);padding:25px;border:1px solid var(--line);border-radius:16px}.dark{background:#173f40;color:#f6f8ee}.dark p{color:#deebe2}.tag{display:inline-block;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:800;background:var(--pale);color:var(--teal)}.amber{background:#f9ecda;color:var(--amber)}.big{font-size:36px;font-weight:780;letter-spacing:-1px;line-height:1.2}.big small{font-size:17px;font-weight:500;letter-spacing:0}.caption,.small{font-size:13px;color:var(--muted)}.dark .small{color:#d0ded6}.callout{border-left:4px solid var(--amber);background:#fbefdf;padding:16px 20px;border-radius:0 10px 10px 0;margin:20px 0}.facts{display:flex;gap:25px;flex-wrap:wrap;margin-top:25px}.facts strong{display:block;font-size:27px}.facts span{font-size:13px;color:#c6ddd2}.ratio{margin:22px 0}.track{height:12px;background:#e4e9e3;border-radius:8px;overflow:hidden}.track b{display:block;height:100%;background:var(--teal)}.track-label{display:flex;justify-content:space-between;font-size:14px;margin-bottom:5px}.subhead{display:flex;align-items:baseline;justify-content:space-between;gap:20px;flex-wrap:wrap}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:0 0 18px}input,select,button{border:1px solid #bccdc6;border-radius:8px;padding:9px 13px;background:#fff;color:var(--ink)}button.active{background:var(--teal);color:white}input{min-width:240px}.events{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.event-number{font-size:21px;font-weight:750;color:var(--teal);margin:0 0 10px}.stage{font-size:12px;color:var(--amber);text-transform:uppercase;letter-spacing:.7px}details{border-top:1px solid var(--line);padding-top:12px;margin-top:15px}summary{cursor:pointer;font-weight:700;color:var(--teal)}dl{font-size:14px}dt{font-weight:750;margin-top:15px}dd{margin:4px 0 0;color:#445659}.hash{font:10px/1.5 ui-monospace,monospace;color:var(--muted);overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:11px 10px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:650}thead{background:#edf3ee}td.num{text-align:right}.scroll{overflow:auto}.bar-row{display:grid;grid-template-columns:125px 1fr 80px;gap:12px;align-items:center;margin:17px 0;font-size:14px}.bar-row strong{text-align:right}.plot{height:20px;position:relative;background:linear-gradient(to right,#f4f5f0,#f8faf5)}.zero{position:absolute;left:50%;width:1px;height:100%;background:#7f9390}.bar{position:absolute;top:3px;height:14px;border-radius:3px}.positive{background:var(--teal)}.negative{background:var(--red)}.axis{display:flex;justify-content:space-between;margin:0 92px 0 137px;font-size:11px;color:var(--muted)}.horizons{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:20px}.horizon{padding:16px;background:#edf2e9;border-radius:12px}.horizon strong,.horizon span,.horizon small{display:block}.horizon span,.horizon small{font-size:12px;color:var(--muted)}progress{width:100%;height:7px;accent-color:var(--teal)}.metric{font-size:28px;font-weight:750}.muted{color:var(--muted)}.sources li{margin:0 0 15px}.sources code{display:block;font-size:10px;overflow-wrap:anywhere;color:var(--muted)}.footer{border-top:1px solid var(--line);padding-top:20px;font-size:13px;color:var(--muted)}[hidden]{display:none!important}.warning{color:var(--red);font-weight:700}.spaced{margin-top:24px}.theme{padding:15px 0;border-bottom:1px solid var(--line)}.theme strong{display:block;margin-bottom:4px}
@media(max-width:800px){.grid,.events,.triple{grid-template-columns:1fr}.horizons{grid-template-columns:repeat(2,1fr)}nav{gap:14px;padding:12px 20px}.bar-row{grid-template-columns:100px 1fr 65px;gap:8px}.axis{margin:0 73px 0 108px}.card,.event{padding:20px}h2{font-size:25px}}
@media print{nav,.controls,.export{display:none}body{background:white;font-size:11px}header{padding:20px;background:white;color:#172d30}header p,header .lede,header .facts span{color:#445659}h1{font-size:30px}.card,.event{break-inside:avoid}details{display:block}.grid,.events{gap:12px}section{margin-bottom:24px}}
</style></head><body>
<header><div class="wrap"><div class="eyebrow">Investment research · 14 December 2026 · evening IST</div>
<h1>From market events to shareholder consequences</h1>
<p class="lede">A material asset sale enters diligence. Tega's cash and claims become clearer. Earlier picks gain a new official price observation, with a reporting error corrected.</p>
<div class="facts"><div><strong>243</strong><span>issuers in one received NSE snapshot</span></div><div><strong>7</strong><span>selected new originals reviewed</span></div><div><strong>1</strong><span>new priority diligence lead</span></div><div><strong>10</strong><span>sessions in the seven-name follow-through</span></div></div></div></header>
<nav aria-label="Report sections"><a href="#decisions">Decisions</a><a href="#market">Market map</a><a href="#picks">Earlier picks</a><a href="#method">System progress</a><a href="#sources">Sources</a></nav>
<main>
<section id="decisions"><div class="subhead"><h2>What changes our work now</h2><span class="tag amber">Research judgments, no portfolio action</span></div>
<div class="grid"><article class="card"><span class="tag">New priority lead · ELGIRUBCO</span><h3>A large disposal could change the debt burden</h3>
<div class="big">₹172.25 <small>crore gross consideration</small></div><p class="spaced">Elgi Rubber reports completing the sale of 3.25 acres. The debt-reduction program was already public. Execution, the named buyer and this tranche's price are the new evidence in the inspected documents.</p>
<div class="ratio"><div class="track-label"><span>September consolidated borrowings</span><strong>₹257.06 cr</strong></div><div class="track"><b style="width:100%"></b></div></div>
<div class="ratio"><div class="track-label"><span>December gross sale consideration</span><strong>67.0% of those borrowings</strong></div><div class="track"><b style="width:67.00885%"></b></div></div>
<p class="small">Different dates and different concepts. This comparison does not establish actual repayment, unrestricted cash or current net debt.</p>
<div class="callout"><strong>The counterweight:</strong> H1 pre-tax profit was ₹55.06 crore, including ₹54.16 crore of property gains. Removing those gains and an identified ₹9.44 crore noncash investment gain gives a <strong>diagnostic loss of ₹8.54 crore</strong>. It is not a normalized forecast.</div>
<p><strong>Decision:</strong> priority asset-realization diligence. Establish net receipts, lender releases, actual repayment and overseas obligations. Then test whether the remaining business preserves the balance-sheet benefit.</p>
<details><summary>Price, claims and the boundary</summary><p class="small spaced">The official 14 December close is ₹49.86. Multiplying by the latest verified 30 September count of 50,050,000 shares gives a ₹249.55 crore equity reference. It is not a fully diluted valuation or a subsequent capital-event audit. The sale was disclosed after that close. No price reaction is inferred.</p><p class="small">Gross property value is conversion of an existing asset. Tax, costs, prior advances, security releases, guarantees and continuing losses determine its transmission to shareholders. No value is assigned to the approximately 3.24 acres remaining by disclosed-area arithmetic.</p><p>ELGI_LINKS</p></details></article>
<article class="card"><span class="tag">Existing watch retained · TEGA</span><h3>Cash generation must survive the claims</h3>
<p>The 8 December update concerns Tega McNally tax reassessment proceedings. The issuer reports that they were set aside and quantifies financial impact as none. This does not establish a refund, final legal extinguishment or Molycop deleveraging.</p>
<div class="scroll"><table><thead><tr><th>H1 group cash bridge</th><th>₹crore</th></tr></thead><tbody>TEGA_CASH_ROWS</tbody></table></div>
<p class="small spaced">The selected residual precedes nonlease principal, acquisition consideration, equity dividends and unreconciled claims. Removing working capital is a diagnostic, not a normalized forecast. The period includes only four months of Molycop.</p>
<p><strong>Claims reconciliation:</strong> the ₹710.14 crore put liability replaces the corresponding ₹675.11 crore Apollo NCI in the reported accounting. Counting both for the same interest would double count. Other reported NCI remains separate. A conditional share swap is an alternative settlement path, with pricing unresolved.</p>
<p><strong>Decision:</strong> retain the acquisition and deleveraging watch. Seek debt reduction funded by operating cash after reinvestment and claims, and repeat paid orders from the reported consumables trial.</p><p class="small">TEGA_LINKS</p></article></div>
<div class="grid spaced"><article class="card"><h3>RateGain: corroboration, no new promotion</h3><p>The 11 December original corroborates the lender control and 33% promoter-ownership undertaking already known in the 10 December case. The generic exchange title had understated its relevance. Original-loan repayment remains evidenced. Comparable operating cash remains unresolved.</p><p class="small">This closes a pending document review. It does not discover a new covenant or newly clear the operating thesis. RATEGAIN_LINK</p></article><article class="card"><h3>Existing watches: auditable no change</h3><p>The received 14 December announcement and financial responses contain no exact-symbol or ISIN match to the nine screened watches. Their prior dispositions remain. Tega's older event was reviewed separately.</p><p class="small">This is bounded NSE-response coverage. It does not establish absence from BSE, issuer websites, omitted rows or later filings. Vesuvius and Foseco retain a shared parent timetable with separate security outcomes. No transaction milestone was newly cleared.</p></article></div></section>
<section id="market"><div class="subhead"><h2>Seven events, different economic stages</h2><span class="tag">Manual original-document review</span></div>
<p>Approval, commissioning, a signed contract and cash paid are different states. The next question follows the actual state. Six of these filings were disseminated after the regular close.</p>
<div class="controls"><label for="family" class="small">Mechanism <select id="family"><option value="ALL">All mechanisms</option><option value="CAPACITY">Capacity</option><option value="CUSTOMER_DEMAND">Customer demand</option><option value="OPERATING_RISK">Operating risk</option><option value="CAPITAL_ALLOCATION">Capital allocation</option></select></label><input id="search" aria-label="Search event cards" placeholder="Search company or question"><span id="event-count" class="small" aria-live="polite">7 events shown</span></div>
<div class="events">EVENT_CARDS</div><p class="small spaced">Selection spans several economic mechanisms. It is judgmental and covers 7 of 276 received announcement rows. The other 269 rows are unreviewed in this board, not classified immaterial. No whole-market ranking or selection edge is claimed.</p></section>
<section id="picks"><h2>How the original seven names are performing</h2><div class="grid"><article class="card"><p class="eyebrow">30 November close to 14 December close</p><h3>One name dominates the candidate mean</h3>
<div class="controls" aria-label="Display cohort"><button class="active" data-cohort="ALL">All seven</button><button data-cohort="candidate">Original four</button><button data-cohort="other_reviewed">Other three</button></div>
PRICE_BARS<div class="axis"><span>−20%</span><span>0</span><span>+20%</span></div>
<p class="small spaced">Display filters do not redefine the cohort. Raw closing-price changes only. No executed fills, costs, dividends, exhaustive corporate-action adjustment or total-return alpha.</p></article>
<article class="card dark"><div class="eyebrow">Concentration diagnostic</div><h3>Original four-candidate mean</h3><div class="big">+4.13%</div><p class="spaced">R Systems contributes +4.32 percentage points to this mean. The other three together contribute −0.19 points.</p><div class="triple spaced"><div><div class="metric">−0.26%</div><p class="small">mean excluding R Systems, diagnostic only</p></div><div><div class="metric">−0.68%</div><p class="small">Nifty 500 price index</p></div><div><div class="metric">10</div><p class="small">completed sessions after the entry date</p></div></div><p>There is no defensible selection-skill conclusion from this short, concentrated observation.</p></article></div>
<div class="card spaced scroll"><table><thead><tr><th>Company</th><th>30 Nov close</th><th>14 Dec close</th><th>Raw change</th><th>Original group</th></tr></thead><tbody>PRICE_TABLE</tbody></table><p class="small spaced">PRICE_LINKS. Baseline originals were re-materialized from pinned Git and matched their retained hashes. The recovered entry convention is a research measurement mark, not an executable-fill claim.</p></div>
<div class="callout"><strong>Reporting correction:</strong> the earlier report's 20/60/120-session wording was wrong for this cohort. The unchanged original plan specifies <strong>HORIZON_LABELS</strong>, with <strong>PRIMARY sessions primary</strong>. The rendering now reads the retained plan. All original horizons remain immature. The separate eleven first-positive quote observations are not this cohort.</div><div class="horizons">HORIZON_CARDS</div>
<details class="card spaced"><summary>Broader earlier suggestions: eleven quote updates</summary><p class="small spaced">These eleven names retain the earlier audit's first-positive selection. The status column preserves that audit at its 10 December endpoint, including later passes and withdrawals. It is not a new 14 December recommendation. The one-session change uses verified 11 and 14 December closes. No return since a historical recommendation is reconstructed.</p><div class="scroll"><table><thead><tr><th>Symbol</th><th>14 Dec close</th><th>11 to 14 Dec</th><th>Preserved historical audit label</th></tr></thead><tbody>BROADER_QUOTE_ROWS</tbody></table></div></details></section>
<section id="method"><h2>Is this becoming a market intelligence system?</h2><p><strong>The research loop is more coherent. Autonomous market-wide judgment and investment edge remain unproved.</strong> This pass creates explicit event states, question updates, dated decisions and outcome observations. It does not turn more documents into a success metric.</p>
<div class="triple"><article class="card"><div class="eyebrow">Coverage</div><div class="big">7 / 276</div><p>Selected originals economically reviewed from one received NSE response. The denominator and unreviewed remainder stay visible.</p></article><article class="card"><div class="eyebrow">Judgment</div><div class="big">1 new lead</div><p>Elgi enters priority diligence. Tega and RateGain retain prior dispositions. GESHIP closes final buyback facts while its dated price-sensitive pass remains. No existing watch is promoted.</p></article><article class="card"><div class="eyebrow">Learning</div><div class="big">1 error fixed</div><p>The horizon-label error is corrected without rewriting the original plan. Concentration and immature outcomes remain explicit.</p></article></div>
<div class="card spaced scroll"><table><thead><tr><th>Failure mode</th><th>Concrete change in this pass</th><th>What is still missing</th></tr></thead><tbody>
<tr><th>Serial company profiles</th><td>One broad feed, selected economic mechanisms, a shared watch matrix and a new lead.</td><td>Consistent review coverage beyond the selected rows and sources.</td></tr>
<tr><th>Titles mistaken for meaning</th><td>RateGain's original is classified as financing evidence and checked against prior knowledge.</td><td>A reliable general classifier with measured misses and review escalation.</td></tr>
<tr><th>Announcements mistaken for cash</th><td>Separate approved capex, operating capacity, estimated contracts, completed sale and paid buyback.</td><td>Net cash and continuing shareholder economics for the promising events.</td></tr>
<tr><th>Related names mistaken for exposure</th><td>Keep TMML, Molycop, Apollo's instruments and the Apollo hospital buyer distinct. Share the RHI parent timeline only where supported.</td><td>Documented customer, ownership, guarantee and cash-transfer links.</td></tr>
<tr><th>Attractive averages mistaken for skill</th><td>Preserve the original cohort, show R Systems concentration and restore original horizons.</td><td>Mature linked forecasts, valid counterfactuals and eligible return treatment.</td></tr>
</tbody></table></div>
<div class="grid spaced"><article class="card"><h3>The automatic pipeline is still partial</h3><p>The pinned 14 December 10:51 IST source summary reports <strong>1,039 unreviewed financial periods</strong>, <strong>8 original news attachments read</strong> and <strong>0 verified economic events</strong> in its automated ledger. All 30 automated decision-context cards remain evidence blocked.</p><p class="small">This pass reads that published summary and adds separate assisted research. It does not independently re-audit every source object, rerun the workflow or write manual judgments into the automatic ledger. Published summary: SOURCE_STATE_LINK.</p></article><article class="card"><h3>The next useful decisions are concrete</h3><div class="theme"><strong>Elgi Rubber</strong>Net realization, security release, debt application and surviving-business cash.</div><div class="theme"><strong>Tega</strong>Claim terms, entity-level cash access and debt reduction funded by operations.</div><div class="theme"><strong>Broader market</strong>Commissioning into utilization, contracts into collections, and buybacks into post-payment liquidity.</div><p class="small spaced">No new numerical forecast or complete-identity forecast link is invented to raise a counter. Existing registered forecasts and capital restrictions remain unchanged.</p></article></div></section>
<section id="sources"><h2>Evidence and reproducibility</h2><p>The report carries primary-source links, distinct publication and acquisition clocks, exact identities, original-byte hashes and the limits of each judgment. The retained packet contains the full cash bridges, no-change matrix, explicit horizon correction and independent arithmetic reviews.</p><p>PACKET_LINK</p><button id="export" class="export">Download report data</button><button class="export" onclick="window.print()">Print report</button>
<details><summary>Primary documents and SHA256 fingerprints</summary><ol class="sources">SOURCE_ROWS</ol></details>
<details><summary>Assessment boundaries</summary><p class="small spaced">These are bounded updates. Full leadership, governance, competition, liquidity, valuation and portfolio-alternative underwriting has not been repeated for every issuer. Observed facts, issuer expectations, analyst interpretations and missing evidence are distinguished. Price context uses the official completed 14 December NSE session. Source cutoffs differ by reviewed document and are recorded in the data. No subsequent event has been backdated into earlier judgments.</p></details></section>
<footer class="footer">Assessment: 14 December 2026 IST. This standalone report is a dated research record. It does not claim continuous live coverage. Existing decisions, original protocols and historical null outcomes are preserved.</footer></main>
<script type="application/json" id="report-data">REPORT_DATA</script>
<script>
const report=JSON.parse(document.getElementById('report-data').textContent)
const family=document.getElementById('family')
const query=document.getElementById('search')
function filterEvents(){let visible=0;document.querySelectorAll('.event').forEach(card=>{const ok=(family.value==='ALL'||card.dataset.family===family.value)&&card.textContent.toLowerCase().includes(query.value.toLowerCase());card.hidden=!ok;if(ok)visible++});document.getElementById('event-count').textContent=visible+' of '+report.board.events.length+' events shown'}
family.addEventListener('change',filterEvents)
query.addEventListener('input',filterEvents)
document.querySelectorAll('[data-cohort]').forEach(button=>button.addEventListener('click',()=>{document.querySelectorAll('[data-cohort]').forEach(b=>b.classList.toggle('active',b===button));document.querySelectorAll('.bar-row').forEach(row=>{row.hidden=button.dataset.cohort!=='ALL'&&row.dataset.group!==button.dataset.cohort})}))
document.getElementById('export').addEventListener('click',()=>{const blob=new Blob([JSON.stringify(report,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='Market_Intelligence_2026-12-14_Data.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)})
</script></body></html>'''
    replacements = {
        "ELGI_LINKS": link("https://nsearchives.nseindia.in/corporate/ELGIRUBCO_14122026170317_Intimation_TrichyRoad_Sale_14122026.pdf", "Sale disclosure") + " · " + link("https://nsearchives.nseindia.com/corporate/ELGIRUBCO_12112026211147_ELGIRUBCO_BM_OUTCOME_12112026.pdf", "Signed financial results") + " · " + link(GIT + "/elgi", "Complete bounded case"),
        "TEGA_CASH_ROWS": cash_rows,
        "TEGA_LINKS": link("https://nsearchives.nseindia.com/corporate/TEGA_05112026145213_Intimation_Outcome_Board_Meeting_sd.pdf", "Signed results") + " · " + link("https://nsearchives.nseindia.com/corporate/TEGA_08122026153008_Intimation_update_on_material_subsidiary_sd.pdf", "Tax update") + " · " + link(GIT + "/tega", "Claims and cash review"),
        "RATEGAIN_LINK": link(GIT + "/watchlist", "Original and prior-knowledge reconciliation"),
        "EVENT_CARDS": "".join(event_cards), "PRICE_BARS": "".join(bars),
        "PRICE_TABLE": "".join(table_rows), "HORIZON_CARDS": horizon_cards,
        "BROADER_QUOTE_ROWS": broader_rows,
        "HORIZON_LABELS": ", ".join(map(str,horizons)) + " trading sessions", "PRIMARY": str(primary),
        "PRICE_LINKS": link("https://nsearchives.nseindia.in/content/cm/BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip", "Official NSE stock file") + " and " + link("https://archives.nseindia.com/content/indices/ind_close_all_14122026.csv", "index closes"),
        "SOURCE_STATE_LINK": link("https://github.com/roylkng/market-research/blob/bd40e3f4bb325c19adb0b03cf1d63de3884812e5/latest.json", "pinned state"),
        "SOURCE_ROWS": source_rows, "PACKET_LINK": link(GIT, "Open the complete research packet"),
        "REPORT_DATA": data_json,
    }
    for needle,value in replacements.items():
        document = document.replace(needle,value)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(document)
    print(json.dumps({"output":str(args.output),"bytes":args.output.stat().st_size,"sha256":hashlib.sha256(args.output.read_bytes()).hexdigest(),"events":len(board['events']),"horizons":horizons,"unique_primary_pdf_hashes":len(source_digests)}))


if __name__ == "__main__":
    main()
