"""Render the bounded price update from verified observations."""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
report = json.loads((ROOT / "seven-name-price-followthrough-2026-12-14.json").read_text())
old = json.loads((ROOT / "prior-followthrough.json").read_text())
quotes = json.loads((ROOT / "conditional-quotes-2026-12-14.json").read_text())
watch = json.loads((ROOT / "watchlist-quotes-2026-12-14.json").read_text())
benchmark = next(row for row in report["price_benchmarks"] if row["index_name"] == "Nifty 500")
groups = {row["group"]: row for row in report["group_summaries"]}
concentration = report["concentration_diagnostic"]

lines = [
    "# Price followthrough: 14 December 2026",
    "",
    "**The official 14 December close is now appended to the unchanged seven-name cohort.** R Systems continues to dominate the original four-candidate group mean. This is an interim raw-price diagnostic, with no portfolio, realized-return or predictive-skill claim.",
    "",
    "## Material correction: use the original registered horizons",
    "",
    "The original 27 November plan specifies **63, 126, 252 and 756 trading sessions**, with **252 as the primary descriptive horizon**. The previous activation report and chat used 20/60/120 for this seven-name comparison. Those labels were incorrect for this cohort. The source plan, historical entry nulls and outcome nulls remain unchanged. Ten completed regular sessions have elapsed, so none of the actual registered horizons is mature.",
    "",
    "The eleven first-positive quote observations below are a different sample. The seven-name plan's horizons are not assigned to them.",
    "",
    "## Unchanged seven-name cohort",
    "",
    "| Company | Original group | 30 Nov close, ₹ | 11 Dec close, ₹ | 14 Dec close, ₹ | 30 Nov to 14 Dec | 11 Dec to 14 Dec |",
    "|---|---|---:|---:|---:|---:|---:|",
]
names = {"HDFCBANK": "HDFC Bank", "ICICIBANK": "ICICI Bank", "CMSINFO": "CMS Info Systems", "RSYSTEMS": "R Systems", "INFY": "Infosys", "TCS": "TCS", "POWERGRID": "Power Grid"}
for row in report["rows"]:
    group = "Original conditional cohort" if row["group"] == "candidate" else "Other reviewed"
    lines.append(f"| {names[row['symbol']]} | {group} | {row['entry_close_inr']:,.2f} | {row['prior_close_inr']:,.2f} | {row['end_close_inr']:,.2f} | {row['raw_price_change_pct']:+.2f}% | {row['one_session_raw_price_change_pct']:+.2f}% |")
lines += [
    "",
    f"Nifty 500 price index: **{benchmark['raw_price_change_pct']:+.2f}%** from 30 November to 14 December. Its 14 December closing level is {benchmark['end_level']:,.2f}, versus {benchmark['entry_level']:,.2f} at entry.",
    "",
    "| Diagnostic | Raw price change |",
    "|---|---:|",
    f"| Original four-candidate mean | {groups['candidate']['equal_notional_mean_price_change_pct']:+.2f}% |",
    f"| Other three reviewed mean | {groups['other_reviewed']['equal_notional_mean_price_change_pct']:+.2f}% |",
    f"| All seven mean | {groups['all_seven']['equal_notional_mean_price_change_pct']:+.2f}% |",
    f"| Original candidate mean excluding R Systems, concentration check only | {concentration['candidate_mean_without_rsystems_pct']:+.2f}% |",
    "",
    f"R Systems contributes {concentration['r_s_contribution_to_candidate_group_price_change_pp']:.2f} percentage points to the four-name mean of {groups['candidate']['equal_notional_mean_price_change_pct']:.2f}%. The other three contribute {concentration['other_three_combined_contribution_pp']:+.2f} percentage points combined. The exclusion does not reselect or redefine the cohort.",
    "",
    "The cohort is a retained research comparison, not a current holdings list. Later watch, pass or withdrawal decisions remain part of the research history. A rising share price does not establish that the original economic thesis worked.",
    "",
    "## Eleven earlier first-positive symbols: dated quote observations",
    "",
    "Prior research statuses remain dated 10 December. These closes and one-session changes do not refresh recommendations or reconstruct returns from the original suggestion. CONTROLPR's withdrawal, CAMS's later pass and HDFC Bank's later watch remain visible.",
    "",
    "| Symbol | 14 Dec close, ₹ | 11 Dec to 14 Dec raw price change | Retained status as of 10 Dec |",
    "|---|---:|---:|---|",
]
for row in quotes["records"]:
    lines.append(f"| {row['symbol']} | {row['quote']['close_inr']:,.2f} | {row['one_session_raw_price_change_pct']:+.2f}% | {row['prior_scorecard_latest_research_status']} |")
lines += [
    "",
    "Pricol's missing original 10 December outcome remains missing in that historical scorecard. The 11 and 14 December quotes are later observations. The older scorecard lacks historical ISIN and exchange fields. Exact ISIN/EQ continuity between these two quote dates does not certify its entire earlier security or corporate-action chain.",
    "",
    "## Source and timing checks",
    "",
    "- The 14 December final UDiFF ZIP returned HTTP 200 and contains 3,749 rows. Every trade and business date is 14 December.",
    "- Exact symbol, ISIN, EQ series, CM segment, STK instrument and F1 session identity match for each selected row. Final `ClsPric` is used rather than `LastPric` or settlement price.",
    "- The original 30 November and 11 December stock and index files were re-materialized from the pinned public repository. All four hashes match the previous custody records exactly. The original source capture clocks and actual 13 December entry recovery remain separate from today's retrieval.",
    "- Both current official files were acquired at about 18:49 IST, after the registered 15:30 IST close. The retained calendar contains ten regular sessions strictly after 30 November through 14 December. Its unresolved 8 November special date is outside this window.",
    "- No new full action, dividend, delisting-settlement or cost reconciliation was performed. Price-index comparison is not a total-return comparison. Even after a time horizon matures, the original economic-return requirements must be met before that result can be certified.",
    "",
    "## Source files",
    "",
    f"- [14 December official NSE final bhavcopy]({report['source_custody']['current_stock']['url']}). ZIP SHA-256 `{report['source_custody']['current_stock']['raw_sha256']}`.",
    f"- [14 December official index close file]({report['source_custody']['current_indices']['url']}). SHA-256 `{report['source_custody']['current_indices']['sha256']}`.",
    "- `seven-name-price-followthrough-2026-12-14.json` preserves exact selected raw rows, original cohort membership, source locators, session dates, arithmetic and limitations.",
    "- `horizon-label-correction-2026-12-14.json` links the correction to the unchanged original plan and its exact hash.",
    "- `watchlist-quotes-2026-12-14.json` separately supplies current quote context for the ten existing question-linked watches, with no historical returns calculated.",
    "- `price-update-validation.json` records the actual source-identity, hash, timing, arithmetic and horizon checks.",
]
(ROOT / "price-followthrough-2026-12-14.md").write_text("\n".join(lines) + "\n")

table_rows = "".join(f"<tr><th scope='row'>{escape(names[row['symbol']])}<small>{'Original conditional cohort' if row['group'] == 'candidate' else 'Other reviewed'}</small></th><td>₹{row['entry_close_inr']:,.2f}</td><td>₹{row['end_close_inr']:,.2f}</td><td class='{'up' if row['raw_price_change_pct'] >= 0 else 'down'}'>{row['raw_price_change_pct']:+.2f}%</td><td>{row['one_session_raw_price_change_pct']:+.2f}%</td></tr>" for row in report["rows"])
quote_rows = "".join(f"<tr><th>{escape(row['symbol'])}<small>{escape(row['quote']['isin'])}</small></th><td>₹{row['quote']['close_inr']:,.2f}</td><td>{row['one_session_raw_price_change_pct']:+.2f}%</td><td class='status'>{escape(row['prior_scorecard_latest_research_status'])}</td></tr>" for row in quotes["records"])
watch_rows = "".join(f"<tr><th>{escape(row['symbol'])}</th><td>{escape(row['isin'])}</td><td>₹{row['close_inr']:,.2f}</td><td>{row['csv_row']}</td></tr>" for row in watch["records"])
bars = []
for row in report["rows"]:
    value = row["raw_price_change_pct"]
    start = min(22, 22 + value * 3.2)
    width = abs(value) * 3.2
    bars.append(f"<div class='bar-row'><span>{escape(names[row['symbol']])}</span><div class='track'><i style='left:{start:.5f}%;width:{width:.5f}%;background:{'#126e65' if value >= 0 else '#b64237'}'></i><b class='zero'></b></div><strong>{value:+.2f}%</strong></div>")
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dated price followthrough | 14 December 2026</title><style>
:root{{color-scheme:light}}*{{box-sizing:border-box}}body{{margin:0;background:#f4f1ea;color:#202c35;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1060px;margin:auto;padding:38px 24px}}h1{{font-size:clamp(30px,5vw,52px);line-height:1.1;margin:10px 0 18px}}h2{{font-size:25px;margin:0 0 14px}}h3{{font-size:19px}}p{{max-width:90ch}}.eyebrow{{text-transform:uppercase;letter-spacing:.13em;font-size:12px;font-weight:750;color:#54646d}}.lead{{font-size:19px}}.card{{background:white;border:1px solid #d9deda;border-radius:12px;padding:24px;margin:22px 0}}.correction{{background:#fff4d7;border-left:5px solid #a47b16}}.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.stat{{background:#183c43;color:white;border-radius:10px;padding:20px}}.stat strong{{font-size:34px;display:block}}.stat span{{font-size:14px}}.muted,small{{color:#5b6970}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{padding:12px;border-bottom:1px solid #dfe4e1;text-align:right;vertical-align:top;white-space:nowrap}}th:first-child,td:first-child,.status{{text-align:left}}thead{{background:#edf2ef}}small{{display:block;font-weight:400;font-size:11px}}.status{{white-space:normal;min-width:210px}}.up{{color:#126e65;font-weight:700}}.down{{color:#b64237;font-weight:700}}.bar-row{{display:grid;grid-template-columns:155px 1fr 75px;gap:10px;align-items:center;margin:16px 0;font-size:14px}}.bar-row strong{{text-align:right}}.track{{position:relative;height:20px;background:#f0f2f1}}.track i{{position:absolute;height:20px;border-radius:2px}}.zero{{position:absolute;left:22%;width:1px;height:25px;top:-3px;background:#405057}}a{{color:#075d73}}code{{overflow-wrap:anywhere;white-space:normal;font-size:12px}}details{{margin:16px 0}}summary{{cursor:pointer;font-weight:700}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px;background:#f3f5f4;padding:16px}}footer{{font-size:12px;color:#58666b;margin-top:28px}}@media(max-width:700px){{main{{padding:25px 14px}}.stats{{grid-template-columns:1fr}}.card{{padding:18px}}.bar-row{{grid-template-columns:112px 1fr 60px;font-size:12px}}}}
</style></head><body><main><div class="eyebrow">Investment research / dated observation / 14 December 2026</div><h1>The result still depends<br>heavily on one company.</h1><p class="lead">The official 14 December close is appended to the same seven names and the same 30 November entry marks. No names were reselected. This is a raw-price diagnostic.</p><div class="stats"><div class="stat"><span>Original four-candidate mean</span><strong>+{groups['candidate']['equal_notional_mean_price_change_pct']:.2f}%</strong><span>30 Nov to 14 Dec</span></div><div class="stat"><span>Same group excluding R Systems</span><strong>{concentration['candidate_mean_without_rsystems_pct']:+.2f}%</strong><span>Concentration check only</span></div><div class="stat"><span>Nifty 500 price index</span><strong>{benchmark['raw_price_change_pct']:+.2f}%</strong><span>Matching dated endpoints</span></div></div><section class="card correction"><h2>A correction to the prior report</h2><p>The seven-name plan registered <b>63, 126, 252 and 756 trading sessions</b>, with <b>252 primary</b>. The earlier 20/60/120 wording was incorrect for this cohort. The original plan and null outcomes remain unchanged. Only <b>10 regular sessions</b> have elapsed, so none of the registered horizons is mature.</p></section><section class="card"><h2>Same cohort, one later close</h2><p class="muted">Raw price change from the 30 November final close through the 14 December final close. The zero line is fixed across rows.</p>{''.join(bars)}<p>R Systems contributes <b>{concentration['r_s_contribution_to_candidate_group_price_change_pp']:.2f} percentage points</b> to the four-name mean. The other three contribute <b>{concentration['other_three_combined_contribution_pp']:+.2f} percentage points</b> combined.</p><div class="scroll"><table><thead><tr><th>Company</th><th>30 Nov entry</th><th>14 Dec close</th><th>From entry</th><th>11 Dec to 14 Dec</th></tr></thead><tbody>{table_rows}</tbody></table></div><p class="muted">The original conditional grouping is a research cohort, not a current holdings list. All seven mean: {groups['all_seven']['equal_notional_mean_price_change_pct']:+.2f}%. Other reviewed group mean: {groups['other_reviewed']['equal_notional_mean_price_change_pct']:+.2f}%.</p></section><section class="card"><h2>Eleven earlier first-positive names</h2><p>Fresh dated quote observations. Research statuses remain as recorded at the <b>10 December</b> scorecard endpoint. The one-session price change is not performance from the original recommendation.</p><div class="scroll"><table><thead><tr><th>Symbol / ISIN</th><th>14 Dec close</th><th>One-session change</th><th>Retained 10 Dec status</th></tr></thead><tbody>{quote_rows}</tbody></table></div><p class="muted">CONTROLPR remains withdrawn in the retained record. CAMS and HDFC Bank retain their later status changes. Pricol's missing original outcome remains unchanged. This eleven-name set does not inherit the seven-name plan's horizons.</p></section><section class="card"><h2>Existing watches: price context</h2><p>No historical returns or valuation reruns are inferred from these ten closing quotes.</p><div class="scroll"><table><thead><tr><th>Symbol</th><th>ISIN</th><th>14 Dec close</th><th>CSV row</th></tr></thead><tbody>{watch_rows}</tbody></table></div></section><section class="card"><h2>What this observation can establish</h2><p>Two new official originals were acquired at about <b>18:49 IST</b>. The final bhavcopy contains 3,749 rows, all dated 14 December. Selected symbols match their exact ISIN and EQ series. <b>ClsPric</b> is used, even where the last-trade field differs.</p><p>Four historical market originals were re-materialized and match their retained hashes exactly. Original capture clocks, retrospective entry recovery and today's acquisition remain separate.</p><p><b>What remains unproved:</b> a dividend-inclusive or action-complete return, executable fills, after-cost performance, sector-adjusted skill or a causal link between the price move and the original business thesis. Session maturity alone will not satisfy the original economic-return requirements.</p><p><a href="{escape(report['source_custody']['current_stock']['url'])}">Official 14 December bhavcopy</a> · <a href="{escape(report['source_custody']['current_indices']['url'])}">Official index closes</a></p><details><summary>Source fingerprints and preserved scope</summary><pre>{escape(json.dumps({'source_custody':report['source_custody'],'registered_horizons_sessions':report['registered_horizons_sessions'],'limitations':report['limitations']},indent=2))}</pre></details></section><footer>Price observation date 14 December 2026. Entry 30 November 2026. Prior observation 11 December 2026. No new recommendation, allocation or executed trade.</footer></main></body></html>"""
(ROOT / "Price_Followthrough_2026-12-14.html").write_text(html)
print(json.dumps({"markdown": "price-followthrough-2026-12-14.md", "html": "Price_Followthrough_2026-12-14.html", "html_bytes": len(html.encode())}))
