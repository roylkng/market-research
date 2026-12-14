"""Render a self-contained, searchable source and decision board."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GITHUB = 'https://github.com/roylkng/market-research/blob/main/'
PACKET = 'research/integrated/event-priorities-2026-12-14/'


def main():
    coverage = json.loads((ROOT / 'coverage_snapshot.json').read_text())
    register = json.loads((ROOT / 'event_register.json').read_text())
    priorities = json.loads((ROOT / 'priority_queue.json').read_text())
    latest = coverage['latest_response_lineage']
    response = next(s for s in coverage['snapshots'] if s['feed_sha256'] == latest['feed_sha256'])
    lineage = {r['row_sha256']: r for r in latest['rows']}
    new = {r['seq_id']: r for r in register['records']}
    rows = []
    for r in response['rows']:
        item = new.get(r['event_id'].removeprefix('NSE-'))
        state = lineage[r['row_sha256']]
        links = state['matched_earlier_response_review_links']
        review = item['review_reference']['path'] if item else (
            links[0]['review_path'] if links else None)
        rows.append({'symbol': r['symbol'], 'event': r['event_id'],
            'subject': r['exchange_subject'], 'published': r['disseminated_at_ist'],
            'status': 'reviewed' if state['has_source_bound_review'] else
                      'missing' if r['source_url'] is None else 'unread',
            'basis': 'Direct later-response review' if state['direct_review_in_latest_response'] else
                     'Exact earlier-row review match' if state['has_source_bound_review'] else
                     'No source-bound review',
            'source': r['source_url'], 'review': GITHUB + review if review else None,
            'stage': item['stage'].replace('_', ' ').lower() if item else None,
            'change': item['change'] if item else None,
            'boundary': item['do_not_infer'] if item else None,
            'next': item['next_observables'] if item else []})
    cards = []
    for p in priorities['entries'][:5]:
        cards.append('<article><div class="eyebrow">' + html.escape(p['priority'].replace('_', ' ')) +
                     '</div><h3>' + html.escape(p['symbol']) + '</h3><p>' +
                     html.escape(p['question']) + '</p><p class="muted">Next: ' +
                     html.escape(p['next_evidence']) + '</p><a href="' + GITHUB + PACKET +
                     p['source_review'] + '" target="_blank" rel="noopener">Read source review ↗</a></article>')
    data = json.dumps(rows, ensure_ascii=False).replace('<', '\\u003c')
    page = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Market intelligence | Event priorities | 14 December 2026</title>
<style>
:root{--ink:#163044;--muted:#5b6e7b;--green:#197b70;--amber:#c68430;--gray:#a8b3bf;--line:#d9e3e9;--bg:#f3f7fa}
*{box-sizing:border-box}body{margin:0;background:var(--bg);font:16px/1.55 system-ui,-apple-system,sans-serif;color:var(--ink)}
main{max-width:1200px;margin:auto;padding:38px 24px 64px}h1{font-size:clamp(30px,4vw,48px);line-height:1.1;letter-spacing:-1.2px;margin:12px 0 18px}h2{font-size:25px;margin:0 0 10px}h3{margin:5px 0 12px;font-size:23px}
p{margin:9px 0 14px}.lead{max-width:920px;font-size:19px}.muted{color:var(--muted)}.eyebrow{font-size:12px;font-weight:750;letter-spacing:1.4px;color:var(--muted)}a{color:#126b9a;text-underline-offset:3px}section{margin-top:32px}.panel,article{background:#fff;border:1px solid var(--line);border-radius:15px;padding:23px}
.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.metric strong{font-size:37px;display:block}.metric span{font-size:14px;color:var(--muted)}.stack{height:30px;display:flex;border-radius:8px;overflow:hidden;margin:20px 0 12px}.reviewed{background:var(--green)}.unread{background:var(--amber)}.missing{background:var(--gray)}.legend{display:flex;gap:25px;flex-wrap:wrap;font-size:14px}.dot{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:7px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid article p{font-size:14px}.grid article:nth-child(n+4){background:#f8fbfd}
table{width:100%;border-collapse:collapse;font-size:14px}th{text-align:left;font-size:12px;letter-spacing:.5px;text-transform:uppercase;color:var(--muted);background:#f2f6f8}th,td{padding:13px 12px;border-bottom:1px solid var(--line);vertical-align:top}.tablewrap{overflow-x:auto}.notes{border-left:4px solid var(--amber);padding:8px 18px;background:#fff8ec}.controls{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}input,select,button{font:inherit;border:1px solid #b9c9d3;border-radius:8px;padding:9px 12px;background:#fff;color:var(--ink)}input{flex:1;min-width:230px}button{cursor:pointer}button:hover{background:#edf4f8}.pill{display:inline-block;border-radius:20px;padding:3px 8px;font-size:11px;font-weight:700;white-space:nowrap}.pill.reviewed{color:#fff}.pill.unread{color:#603e09;background:#fae8cc}.pill.missing{color:#3c4b59;background:#e5eaf0}details summary{cursor:pointer;font-weight:650}details p{font-size:14px;max-width:780px}footer{font-size:13px;color:var(--muted);margin-top:30px}.twocol{display:grid;grid-template-columns:1fr 1fr;gap:18px}.small{font-size:13px}.returns td:nth-child(2){font-variant-numeric:tabular-nums;font-weight:650}
@media(max-width:760px){main{padding:24px 14px}.grid,.metrics,.twocol{grid-template-columns:1fr}.metric strong{font-size:31px}.panel,article{padding:18px}th,td{padding:10px 8px}.lead{font-size:17px}}
@media print{body{background:white}.controls,button{display:none}.panel,article{break-inside:avoid}main{max-width:none}.grid{grid-template-columns:repeat(2,1fr)}}
</style></head><body><main>
<div class="eyebrow">INVESTMENT RESEARCH · 14 DECEMBER 2026 · LATEST RETAINED RESPONSE 22:21 IST</div>
<h1>From announcements<br>to economic decisions</h1>
<p class="lead">Broader discovery now separates commitments, funding, delivery and cash. The next research priorities are <b>Pace Digitek, Dynacons and Time Technoplast</b>, with explicit questions to resolve before judging investment value.</p>
<section class="metrics"><div class="panel metric"><strong>52 / 348</strong><span>Latest rows with a source-bound review</span></div><div class="panel metric"><strong>33</strong><span>Additional original-document reviews this pass</span></div><div class="panel metric"><strong>72</strong><span>New sequences in the later response</span></div></section>
<section class="panel"><h2>Coverage, with the remaining work visible</h2><p class="muted">300 symbols in the response. Reviewed rows cover 47 issuers. Selection is purposeful and does not establish full-market recall.</p>
<div class="stack" aria-label="52 reviewed rows,237 unread original URLs,59 missing original URLs"><div class="reviewed" style="width:14.9425%"></div><div class="unread" style="width:68.1035%"></div><div class="missing" style="width:16.9540%"></div></div>
<div class="legend"><span><i class="dot reviewed"></i>52 reviewed or exact-row matched</span><span><i class="dot unread"></i>237 unread with URL</span><span><i class="dot missing"></i>59 without a usable URL</span></div>
<p class="small muted">The earlier276-row response now has46 reviews. The later348-row response contributes6 direct reviews and reuses46 exact unchanged-row review lineages. Denominators are not added. The changed XPROINDIA row stays uncovered. Original clocks remain intact.</p></section>
<section><h2>Where the next unit of research goes</h2><p class="muted">Priorities for resolving economics. No expected-return ranking or BUY classification.</p><div class="grid">__CARDS__</div></section>
<section class="panel"><h2>Same growth theme, different evidence</h2><div class="tablewrap"><table><thead><tr><th>Company</th><th>Stage evidenced</th><th>Economic distinction</th></tr></thead><tbody>
<tr><td>KPI Green</td><td>Groundbreaking and proposed investment</td><td>₹5,000cr first-phase plan does not establish committed funding or customer offtake.</td></tr>
<tr><td>Dynacons</td><td>Five-year BHEL LOI</td><td>₹122.07cr excluding GST. Customer OPEX can still require supplier capital.</td></tr>
<tr><td>Pace Digitek</td><td>Coal India EPC and O&M LOA</td><td>₹1,073.737cr includes GST and15-year O&M. Isolate milestone cash and lifecycle obligations.</td></tr>
<tr><td>Powerica</td><td>Prior award progresses to signed PPA</td><td>Same50MW project. A new stage does not create a second award.</td></tr>
<tr><td>L&T / LTN Compute</td><td>Shares subscribed and allotted</td><td>₹218.6cr from NVIDIA and₹1,238.5cr from Vyoma. Customer demand and project returns remain open.</td></tr>
<tr><td>ACME Solar</td><td>Partial BESS commissioned</td><td>New25.59MW /102.36MWh discharge capacity. COD stated for16December. Full FDRE delivery remains distinct.</td></tr>
<tr><td>MedPlus</td><td>Actual repurchase deployment reported</td><td>₹129.83cr excluding costs. Final settlement, extinguishment and cash reconciliation still matter.</td></tr>
</tbody></table></div><p class="small muted">These are stage descriptions across different businesses, not a universal ranking of investment quality. Exact originals and caveats are linked in the searchable register below.</p></section>
<section class="twocol"><div class="panel"><h2>Errors this pass prevents</h2><p><b>One event, several filings.</b> Aurionpro's two announcements describe one contract. ITC and Happiest Minds confirm one11% secondary transfer.</p><p><b>Follow-through is not another cash event.</b> Mankind's collateral release follows its October redemption.</p><p><b>Risk has a scope.</b> MedPlus reports one store's two-day suspension and₹48,000 estimated revenue loss. Dr Reddy's disclosed penalty is not the whole tax demand.</p></div>
<div class="panel"><h2>Source recovery stays honest</h2><p><b>CLEANMAX:</b> the advertised standalone XML still returns404. The same original exchange row supplies a working standalone HTML filing with matching issuer and period.</p><p>That recovers assisted evidence. It does not mark the failed queue successful or automatically approve a financial extraction.</p><p><a href="__GITHUB__cleanmax_source/README.md" target="_blank" rel="noopener">Read the recovery evidence ↗</a></p></div></section>
<section class="panel"><h2>Earlier suggestions: unchanged14December close</h2><div class="twocol"><div><table class="returns"><thead><tr><th>Tracked name</th><th>Raw price change</th></tr></thead><tbody>
<tr><td>HDFC Bank</td><td>+0.08%</td></tr><tr><td>ICICI Bank</td><td>−0.40%</td></tr><tr><td>CMS Info Systems</td><td>−0.45%</td></tr><tr><td>R Systems</td><td>+17.30%</td></tr><tr><td>Infosys</td><td>+0.41%</td></tr><tr><td>TCS</td><td>+0.55%</td></tr><tr><td>Power Grid</td><td>−4.11%</td></tr></tbody></table></div>
<div><p><b>Four-candidate mean: +4.13%</b><br>Nifty500price index: −0.68%.</p><p>Excluding R Systems: −0.26%. This is a concentration diagnostic, not a revised portfolio.</p><p class="notes">Ten sessions after30November. Original63/126/252/756-session horizons remain immature. These observations are carried forward without a new quote refresh. They do not establish alpha, total returns or actual fills.</p><a href="https://github.com/roylkng/market-research/tree/main/research/integrated/market-transitions-2026-12-14/performance" target="_blank" rel="noopener">Original performance evidence ↗</a></div></div></section>
<section class="panel"><h2>Search the complete latest response</h2><p class="muted">Expand reviewed events for their research effect and next observation. All348rows remain in the denominator, including administrative items.</p>
<div class="controls"><input id="search" type="search" aria-label="Search companies or subjects" placeholder="Search company, subject or event"><select id="status" aria-label="Filter review status"><option value="all">All348 rows</option><option value="reviewed">52 reviewed or matched</option><option value="unread">237 unread with URL</option><option value="missing">59 missing original URL</option></select><button id="reset">Reset</button></div>
<p id="count" class="small muted" aria-live="polite"></p><div class="tablewrap"><table><thead><tr><th>Issuer / event</th><th>Exchange subject</th><th>Coverage and research</th><th>Sources</th></tr></thead><tbody id="events"></tbody></table></div></section>
<section class="notes"><b>The unresolved system gap:</b> reliable recall across the market and measured improvement in investment outcomes.52covered rows are evidence of completed work. They are not evidence that the system finds every important event or predicts returns.</section>
<footer><a href="__GITHUB__README.md" target="_blank" rel="noopener">Full research and method report</a> · <a href="__GITHUB__coverage_snapshot.json" target="_blank" rel="noopener">Coverage provenance</a> · <a href="__GITHUB__priority_queue.json" target="_blank" rel="noopener">Research queue</a><p>Source and assisted review clocks are retained. Full-row matching does not re-fetch attachments or independently certify review accuracy. No current-price valuation, new return trial or scheduled task was created by this packet.</p></footer>
<script id="data" type="application/json">__DATA__</script><script>
const rows=JSON.parse(document.getElementById('data').textContent);
const search=document.getElementById('search'),status=document.getElementById('status'),body=document.getElementById('events');
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function link(text,url){const e=el('a',text);e.href=url;e.target='_blank';e.rel='noopener';return e}
function render(){const q=search.value.toLowerCase().trim();const matches=rows.filter(r=>(status.value==='all'||r.status===status.value)&&[r.symbol,r.event,r.subject,r.stage,r.change].filter(Boolean).join(' ').toLowerCase().includes(q));body.replaceChildren();document.getElementById('count').textContent=matches.length+' of348 retained rows shown';
for(const r of matches){const tr=el('tr'),id=el('td');id.append(el('strong',r.symbol),el('div',r.event,'small muted'));const subject=el('td',r.subject);const detail=el('td');detail.append(el('span',r.status==='reviewed'?'REVIEWED':r.status==='missing'?'SOURCE MISSING':'UNREAD','pill '+r.status));detail.append(el('div',r.basis,'small muted'));
if(r.change){const d=el('details');d.append(el('summary',r.stage));d.append(el('p',r.change),el('p','Boundary: '+r.boundary));const ul=el('ul');for(const n of r.next)ul.append(el('li',n));d.append(el('strong','Next observations'),ul);detail.append(d)}const sources=el('td');if(r.source)sources.append(link('Original ↗',r.source));if(r.review){sources.append(el('br'),link('Review ↗',r.review))}if(!r.source)sources.append(el('span','Unresolved','muted'));tr.append(id,subject,detail,sources);body.append(tr)}}
search.addEventListener('input',render);status.addEventListener('change',render);document.getElementById('reset').addEventListener('click',()=>{search.value='';status.value='all';render()});render();
</script></main></body></html>'''
    replacements = {'earlier276': 'earlier 276', 'has46': 'has 46', 'later348': 'later 348',
        'contributes6': 'contributes 6', 'reuses46': 'reuses 46', 'and15-year': 'and 15-year',
        'Same50MW': 'Same 50 MW', 'and₹': 'and ₹', 'New25.59MW /102.36MWh': 'New 25.59 MW / 102.36 MWh',
        'for16December': 'for 16 December', 'one11%': 'one 11%', 'returns404': 'returns 404',
        'unchanged14December': 'unchanged 14 December', 'Nifty500price': 'Nifty 500 price',
        'after30November': 'after 30 November', 'Original63/126': 'Original 63/126',
        'All348': 'All 348', 'of348': 'of 348', 'outcomes.52covered': 'outcomes. 52 covered'}
    for old, new_text in replacements.items():
        page = page.replace(old, new_text)
    page = page.replace('__CARDS__', ''.join(cards)).replace('__GITHUB__', GITHUB + PACKET).replace('__DATA__', data)
    (ROOT / 'Market_Intelligence_2026-12-14_Event_Priorities.html').write_text(page)
    print('Rendered348-row searchable board with33 new reviews')


if __name__ == '__main__':
    main()
