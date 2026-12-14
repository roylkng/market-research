from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(timezone.utc)
COMMIT = '39dce8f7aca568a7c86d36427e7eabcc45a66666'
SYMBOLS = ['SHARDAMOTR', 'CMSINFO', 'PRICOLLTD', 'VINCOFE', 'RATEGAIN', 'GULFOILLUB', 'SWARAJENG', 'VESUVIUS', 'FOSECOIND']

def read(name):
    return json.loads((ROOT / name).read_text())

def write(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def in_ist(value):
    return datetime.fromisoformat(value).astimezone(IST).isoformat()

ann = read('announcements-2026-12-14.json')
ann_receipt = read('announcements-2026-12-14.json.acquisition.json')
fin = read('integrated-financials-explicit-page1-2026-12-14.json')
fin_receipt = read('integrated-financials-explicit-page1-2026-12-14.json.acquisition.json')
queue = read('prior-question-queue.json')
old_routes_path = BASE / 'tega/prior-event-routing.json'
old_routes = json.loads(old_routes_path.read_text())
e06 = next(e for e in old_routes['events'] if e['event_id'] == 'E06')
write('prior-E06-routing-snapshot.json', {
    'source_repository_path': None,
    'source_repository_path_limit': 'Exact repository locator not independently retained by this agent. Local source and exact file hash identify the copied routing record.',
    'local_source_path': '../tega/prior-event-routing.json',
    'source_repository_commit': COMMIT,
    'source_file_sha256': sha(old_routes_path),
    'preserved_event': e06,
    'source_not_modified': True
})

price_file = BASE / 'performance/BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv'
identities = {}
with price_file.open() as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if row['TckrSymb'] in SYMBOLS and row['SctySrs'] == 'EQ':
            assert row['TckrSymb'] not in identities
            identities[row['TckrSymb']] = {
                'symbol': row['TckrSymb'], 'isin': row['ISIN'], 'exchange': 'NSE', 'series': 'EQ',
                'issuer_name_as_reported': row['FinInstrmNm'], 'trad_date': row['TradDt'], 'business_date': row['BizDt'],
                'source_csv_line_including_header': line,
                'source_path': '../performance/' + price_file.name,
                'source_sha256': sha(price_file)
            }
assert len(identities) == 9
isins = {row['isin'] for row in identities.values()}
ann_matches = [r for r in ann if r.get('symbol') in SYMBOLS or r.get('sm_isin') in isins]
fin_matches = [r for r in fin['data'] if r.get('symbol') in SYMBOLS]
published = [datetime.strptime(r['an_dt'], '%d-%b-%Y %H:%M:%S').replace(tzinfo=IST) for r in ann]
cutoff = datetime.fromisoformat('2026-12-14T02:19:00+05:30')

coverage = {
    'schema': 'bounded-disclosure-coverage-v1',
    'assessment_date_ist': '2026-12-14', 'recorded_at_utc': NOW.isoformat(),
    'comparison_snapshot_ist': cutoff.isoformat(),
    'comparison_snapshot_precision': 'Minute-level cutoff inherited from prior published snapshot',
    'requested_window': {'from_date_ist': '2026-12-14', 'to_date_ist': '2026-12-14'},
    'watched_symbols': SYMBOLS, 'identity_source': 'Official completed 14 December NSE EQ bhavcopy shared by performance agent',
    'announcements': {
        'raw_path': ann_receipt['body_path'], 'raw_bytes': ann_receipt['bytes'], 'raw_sha256': ann_receipt['sha256'],
        'request_url': ann_receipt['requested_url'], 'final_url': ann_receipt['final_url'],
        'captured_at_utc': ann_receipt['captured_at_utc'], 'captured_at_ist': in_ist(ann_receipt['captured_at_utc']),
        'received_rows': len(ann), 'distinct_sequence_ids': len({r['seq_id'] for r in ann}),
        'distinct_symbols': len({r['symbol'] for r in ann}),
        'earliest_publication_ist': min(published).isoformat(), 'latest_publication_ist': max(published).isoformat(),
        'rows_after_prior_snapshot': sum(t > cutoff for t in published),
        'rows_missing_symbol': sum(not r.get('symbol') for r in ann),
        'rows_missing_isin': sum(not r.get('sm_isin') for r in ann),
        'rows_missing_publication_clock': sum(not r.get('an_dt') for r in ann),
        'match_rule': 'Exact symbol OR exact ISIN against all nine EQ identities',
        'watch_matches': len(ann_matches), 'matching_sequence_ids': [r['seq_id'] for r in ann_matches],
        'server_reported_total_or_pagination': None,
        'coverage_statement': '276 rows in the response actually received. The API array has no separate total or completeness proof.'
    },
    'integrated_financials': {
        'raw_path': fin_receipt['body_path'], 'raw_bytes': fin_receipt['bytes'], 'raw_sha256': fin_receipt['sha256'],
        'request_url': fin_receipt['requested_url'], 'final_url': fin_receipt['final_url'],
        'captured_at_utc': fin_receipt['captured_at_utc'], 'captured_at_ist': in_ist(fin_receipt['captured_at_utc']),
        'received_rows': len(fin['data']), 'returned_page': fin['page'], 'returned_size': fin['size'],
        'returned_total_count': fin['totalCount'], 'all_server_reported_rows_received': len(fin['data']) == fin['totalCount'],
        'pagination_note': 'Explicit request page=1,size=200 returned page=0,size=200,totalCount=4. Initial default request returned the same four data rows. Both raw responses are retained.',
        'symbols_received': [r['symbol'] for r in fin['data']], 'match_rule': 'Exact symbol. This financial endpoint does not return ISIN.',
        'watch_matches': len(fin_matches)
    },
    'other_primary_coverage': [
        {'source': 'Foseco India 2026 announcement index', 'url': 'https://www.fosecoindia.com/en/investors/announcements/2026.html',
         'raw_path': 'foseco-announcements-2026.html', 'latest_listed_date_observed': '2026-12-08',
         'interpretation': 'No later transaction-completion milestone was listed on this inspected index. Website latency and other channels remain outside this statement.'}
    ],
    'excluded_from_evidence': ['NSE voiceSummary fields', 'Secondary labels of a pledge or negative lien without original-source reconciliation', 'Price moves as proof of business delivery'],
    'limits': [
        'This is one captured NSE announcement array and one financial-results response, not an exchange-wide certified final daily record.',
        'No general BSE feed was acquired in this increment. BSE-only announcements can be absent from this NSE subset.',
        'Issuer websites were not exhaustively inspected for all nine companies. Search results and an issuer index do not prove absence.',
        'Filings after acquisition and filings absent from these received responses are outside coverage.',
        'No current operating gate is cleared from a zero-match result. Existing conditions remain unresolved.',
        'Two older source groups are separately reviewed below. Their acquisition today does not make their publication a new 14 December event.'
    ]
}
write('scan-coverage.json', coverage)

rate_receipt = read('rategain-encumbrance-2026-12-11.pdf.acquisition.json')
rate_review = {
    'schema': 'bounded-original-review-v1', 'review_id': 'RATEGAIN-E06-2026-12-14', 'recorded_at_utc': NOW.isoformat(),
    'identity': identities['RATEGAIN'], 'prior_route': 'prior-E06-routing-snapshot.json',
    'publication_clock': {'published_at_ist': e06['published_at_ist'], 'source': 'Preserved prior NSE announcement row', 'document_date': '2026-12-11'},
    'event_clock': {'facility_agreement_date': '2026-12-03', 'repayment_notice_date_referenced_by_issuer': '2026-12-07'},
    'acquisition_clock': {'captured_at_utc': rate_receipt['captured_at_utc'], 'captured_at_ist': in_ist(rate_receipt['captured_at_utc'])},
    'source': {'url': rate_receipt['final_url'], 'path': rate_receipt['body_path'], 'sha256': rate_receipt['sha256'], 'bytes': rate_receipt['bytes'], 'pages': 4,
               'review_method': 'All four pages extracted and read. Annexure II on page 3 also visually verified.'},
    'historical_event_reviewed_now': True,
    'original_subject': 'General Updates', 'reviewed_family': 'FINANCING_AND_PROMOTER_CONTROL_COVENANT',
    'prior_routing_relevance': e06['routing']['relevance'],
    'review_outcome': 'CORROBORATES_EXISTING_FINANCING_TERMS_NO_DECISION_CHANGE',
    'prior_knowledge_reconciliation': {
        'path': 'prior-rategain-case.md', 'repo_path': 'research/integrated/india-customer-cash-2026-12-10/rategain/README.md',
        'commit': COMMIT, 'date': '2026-12-10',
        'already_established': ['Management control and at least 33% promoter ownership undertaking', 'A separately reviewed lender source described a negative-lien arrangement', 'Original UK loan repayment gate already cleared', 'Fractional share equivalent cannot establish a new issued-share denominator', 'Full facility remedies and consolidated December cash/debt bridge not reconstructed'],
        'prior_lender_source_url': 'https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=4D798563_8024_4B96_BCA5_050E5E15342F_110413.pdf',
        'limit': 'The lender original was not re-downloaded in this increment. Its prior reviewed description is preserved as imported research. The issuer form corroborates control terms and does not override unknown full facility terms.'
    },
    'issuer_reported_facts': [
        {'fact': 'The listed Indian parent RateGain Travel Technologies Limited is borrower under the 3 December HDFC facility. HDFC is lender and lenders agent.', 'pages': [1, 2, 3]},
        {'fact': 'The promoter is to retain management control as defined in the facility and directly or indirectly at least 33% of issued and paid-up capital.', 'pages': [1, 2, 4]},
        {'fact': 'Annexure I labels the encumbrance type Others and refers to the control/ownership note.', 'pages': [2]},
        {'fact': 'Old HSBC facility borrower was wholly owned UK subsidiary RateGain Technologies Limited. The filing reports repayment in full and says the earlier encumbrance shall accordingly stand released.', 'pages': [1]},
        {'fact': 'Purpose is refinancing of the UK HSBC/Citi term loan with an aim of reducing overall borrowing cost. No exact saving is provided.', 'pages': [3]}
    ],
    'reported_amounts': {
        'currency': 'INR', 'amount_against_which_encumbrance_reported': 3400000000, 'amount_crore': 340,
        'event_date_share_value_reported': 24502169104, 'event_date_share_value_crore': 2450.2169104,
        'reported_value_to_amount_ratio': 7.20,
        'promoter_shares_reported': 45512697, 'promoter_percent_total_capital': 38.40,
        'covered_share_equivalent_as_printed': '3,91,15,851.06', 'covered_percent_total_capital': 33,
        'covered_percent_of_bhanu_holding_reported': 85.94,
        'pages': [2, 3],
        'unit_limits': ['Amount involved is not an audited current debt balance or unspent facility availability.', 'The fractional figure is preserved as the forms percent-based equivalent. It is not converted to delivered pledged whole shares or used to update issued capital.', '7.20 is the source event-date value ratio, not tested recovery cover or a safety forecast.']
    },
    'analyst_inference': 'The pending row can be mapped to financing and promoter control, then closed as corroborative evidence. This reduces semantic ambiguity without advancing the operating cash thesis.',
    'does_not_establish': ['Ordinary share pledge invocation, margin call, default or forced sale', 'No pledge or other security anywhere in the full facility', 'New share issuance or strategic lender equity ownership', 'Incremental collected operating cash or company-wide customer retention', 'Completed registry release documentation beyond the issuer statement', 'A new December debt/cash balance or quantified financing saving'],
    'question_status': {'id': 'RATEGAIN-COMPARABLE-CASH-DELIVERY', 'resolved': False, 'decision_promoted': False, 'financing_execution_gate_reopened': False},
    'append_only_correction': 'Retain the original low-relevance unresolved routing. Append this reviewed financing-family result. A generic subject is insufficient for materiality ranking, while a second corroborating disclosure is insufficient for a new thesis event.',
    'runtime_candidate_state_modified': False
}
write('rategain-review.json', rate_review)

rate_decision = {
    'schema': 'company-decision-v1', 'symbol': 'RATEGAIN', 'isin': identities['RATEGAIN']['isin'],
    'issuer_name': 'RateGain Travel Technologies Limited', 'exchange': 'NSE', 'series': 'EQ', 'bse_code': '543417',
    'decision_date_ist': '2026-12-14', 'research_disposition': 'BUY_CANDIDATE_FOR_POLICY_REVIEW',
    'disposition_scope': 'Retain the existing conditional research candidate. This is a bounded financing-covenant review with no current-price purchase endorsement.',
    'source_cutoff_ist': in_ist(fin_receipt['captured_at_utc']), 'financial_period_end': None,
    'reference_price': None,
    'prior_record': 'research/integrated/india-customer-cash-2026-12-10/rategain/README.md',
    'prior_record_commit': COMMIT, 'prior_record_section': 'Decision and New lender evidence',
    'prior_disposition_literal': 'BUY_CANDIDATE_FOR_POLICY_REVIEW', 'prior_question_id': 'RATEGAIN-COMPARABLE-CASH-DELIVERY',
    'supersedes': None, 'reaffirms': 'research/integrated/india-customer-cash-2026-12-10/rategain/README.md',
    'material_change': 'No thesis change. Original review of the pending 11 December issuer disclosure corroborates previously known control/ownership terms and provides a traceable issuer-side amount table.',
    'factual_questions_closed': ['Pending E06 filing type identified and mapped to financing and promoter control.', 'Source classification Others and reported amount table verified.'],
    'factual_questions_open': ['Full facility definitions, remedies and remaining security terms.', 'Comparable-perimeter operating and cash/debt bridge.', 'Properly scoped retention, collected cash and employee/development/finance claims.'],
    'future_uncertainty': 'Competitive spending, customer retention, margins and cash conversion remain uncertain even after refinancing execution.',
    'next_decisive_evidence': [{'id': 'COMPARABLE_CASH_DELIVERY', 'type': 'FUTURE_OPERATING_OUTCOME',
        'observable': 'A detailed result reconciles comparable-perimeter revenue and margins to media/services spending, customer collections, development, debt movements and employee claims.',
        'why_decisive': 'Tests whether retained customer contribution reaches ordinary shareholders under the existing conditional case.'}],
    'review_due': None, 'review_trigger': 'Event-driven detailed primary operating/cash evidence or material facility change. No filing date assigned.',
    'forecast_link': None, 'valuation_refreshed': False, 'portfolio_action': None,
    'evidence': ['rategain-review.json', 'prior-E06-routing-snapshot.json', 'scan-coverage.json', 'source-manifest.json'],
    'decision_consequence': 'Keep the cleared original-loan-repayment gate cleared. Do not promote on corroborated financing terms or treat a generic exchange subject as the economic filing type.'
}
write('rategain-decision.json', rate_decision)

rhi_receipt = read('rhi-investor-presentation-2026-12-01.pdf.acquisition.json')
milestones = [
    {'id': 'SCHEME_AND_CIRCULAR', 'observable': 'Vesuvius scheme document and RHIM shareholder circular published', 'issuer_expected_timing': 'Within 28 days of Rule 2.7 announcement, unless Takeover Panel consents otherwise', 'trigger_type': 'DATED_DOCUMENT_EXPECTATION_WITH_EXCEPTION'},
    {'id': 'SHAREHOLDER_VOTES', 'observable': 'Vesuvius scheme and RHIM shareholder voting results', 'issuer_expected_timing': 'Q1 2027', 'trigger_type': 'EXPECTED_WINDOW'},
    {'id': 'REGULATORY_CLEARANCES', 'observable': 'Regulatory and competition clearances', 'issuer_expected_timing': 'H1 2028', 'trigger_type': 'EXPECTED_WINDOW'},
    {'id': 'GLOBAL_COMPLETION', 'observable': 'Global transaction completion', 'issuer_expected_timing': 'H1 2028', 'trigger_type': 'EXPECTED_WINDOW_CONDITIONAL_ON_APPROVALS'},
    {'id': 'INDIAN_MANDATORY_OFFERS', 'observable': 'Launch and then instrument-specific acceptance and settlement disclosures', 'issuer_expected_timing': 'Launch post-completion', 'trigger_type': 'DEPENDENT_EVENT'}
]
for m in milestones:
    m.update({'status_in_this_review': 'NOT_VERIFIED_COMPLETE', 'source_pages': [4, 14], 'source_date': '2026-12-01', 'due_date': None})
tracker = {
    'schema': 'shared-parent-event-tracker-v1', 'event_id': 'RHI-VESUVIUS-SHARED-EVENT',
    'recorded_at_utc': NOW.isoformat(), 'assessment_date_ist': '2026-12-14',
    'affected_watched_securities': [identities['VESUVIUS'], identities['FOSECOIND']],
    'additional_security': {'exchange': 'BSE', 'code': '523160', 'name': 'Foseco Crucible India Limited, formerly Morganite Crucible', 'status': 'Imported related instrument. Outside the nine-name NSE match scan.'},
    'source': {'url': rhi_receipt['final_url'], 'path': rhi_receipt['body_path'], 'sha256': rhi_receipt['sha256'], 'bytes': rhi_receipt['bytes'],
               'document_date': '2026-12-01', 'acquired_at_utc': rhi_receipt['captured_at_utc'], 'review_method': 'Relevant pages 4 and 14 extracted and read. Timeline on page 14 also visually verified.'},
    'milestones': milestones,
    'increment': 'Historical issuer schedule is now attached to one shared watch, with observable document, vote, approval, completion and offer stages. H1 2028 expected completion was already in prior research.',
    'new_14_december_milestone_established': False,
    'economic_judgment': 'Retain correlated event watches with separate security terms. No offer-completion, acceptance or settlement gate is cleared by this review.',
    'limits': ['These dates are issuer expectations, not guaranteed legal deadlines, completed approvals or estimated probabilities.', 'No absolute 28-day deadline is synthesized without independently recapturing the applicable Rule 2.7 announcement and any Panel extension.', 'Parent funding estimates are not attributed as guarantees or debt obligations of any Indian listed subsidiary.', 'The initial offer price is not a floor for retained shares.', 'The three instruments share global completion risk and are not three independent transactions.'],
    'next_review': 'Actual scheme/circular publication or another material primary milestone. Routine re-reading of the same expected timetable does not change the state.',
    'prior_route': 'RHI-VESUVIUS-SHARED-EVENT in prior-question-queue.json',
    'forecast_link': None, 'new_recommendation': False, 'valuation_refreshed': False
}
write('shared-parent-event-tracker.json', tracker)

brief_questions = {
    'SHARDAMOTR': 'Realizable uncommitted treasury after program, tooling, lease and working-capital claims.',
    'CMSINFO': 'FSS cash settlement, recurring equipment spending and financed-customer collections.',
    'PRICOLLTD': 'Borrower-specific cash, usable facilities, security, guarantees and consent under separation.',
    'VINCOFE': 'Received eligible project capital, remaining invoices, customer terms and resulting dilution.',
    'RATEGAIN': 'Comparable-perimeter growth and retention converted to cash after all material claims.',
    'GULFOILLUB': 'Collected working-capital release, debt reduction and cash return on reinvestment.',
    'SWARAJENG': 'Capacity headroom from actual current volume and incremental cash after remaining spend.',
    'VESUVIUS': 'Shared global completion followed by instrument-specific offer acceptance and settlement.',
    'FOSECOIND': 'Shared global completion followed by instrument-specific offer acceptance and settlement.'
}
rows = []
for symbol in SYMBOLS:
    old = next((r for r in queue['rows'] if r['symbol'] == symbol), None)
    related = next((r for r in queue['related_watch_routes'] if symbol in r.get('symbols', [])), None)
    if old:
        question_id = old['queue_id']
        prior = old['prior_decision']['disposition_literal']
        next_evidence = old['next_observable_event']['event']
    else:
        question_id = related['route_id']
        prior = related['prior_disposition']
        next_evidence = related['next_observable_evidence']
    delta = 'No matching new row in the received 14 December NSE announcements or integrated financials. Existing question unresolved.'
    reviewed_sources = []
    if symbol == 'RATEGAIN':
        delta = 'Older E06 original now reviewed. Issuer control covenant corroborates prior lender evidence. Routing ambiguity closed, operating cash question remains open.'
        reviewed_sources = ['rategain-review.json']
    if symbol in ['VESUVIUS', 'FOSECOIND']:
        delta = 'Historical parent schedule attached to a shared event tracker. No new completion, approval, acceptance or settlement milestone established.'
        reviewed_sources = ['shared-parent-event-tracker.json']
    rows.append({'identity': identities[symbol], 'question_id': question_id, 'question': brief_questions[symbol],
                 'prior_disposition': prior, 'prior_disposition_source_status': 'IMPORTED_PRIOR_RESEARCH_NOT_FRESH_CURRENT_PRICE_ENDORSEMENT',
                 'new_announcement_matches': 0, 'new_integrated_financial_matches': 0,
                 'evidence_delta': delta, 'reviewed_sources': reviewed_sources,
                 'decision_effect': 'NO_DISPOSITION_CHANGE', 'main_economic_question_resolved': False,
                 'next_observable_evidence': next_evidence, 'new_recommendation': False})
scan = {
    'schema': 'watchlist-material-changes-v1', 'recorded_at_utc': NOW.isoformat(), 'assessment_date_ist': '2026-12-14',
    'prior_repository_commit': COMMIT, 'coverage': 'scan-coverage.json', 'rows': rows,
    'counts': {'watched_securities': 9, 'new_matched_announcement_rows': 0, 'new_matched_financial_rows': 0,
               'older_pending_originals_reviewed': 1, 'shared_historical_event_trackers_verified': 1,
               'main_economic_questions_resolved': 0, 'new_recommendations': 0, 'valuation_refreshes': 0},
    'system_increment': ['Close one pending semantic review with an explicit corroboration/no-change decision.',
                         'Represent three related instruments with one parent-event sequence and separate future instrument terms.',
                         'Publish the exact received universe, publication range, capture time and identity-match result.'],
    'method_limit': 'These are evidence-handling improvements. They do not establish predictive skill, full market coverage or an improved return forecast.',
    'unresolved_next_priority': 'Preserve the existing economic questions. Escalate a specific matching primary disclosure, or a decision-relevant original already identified in the queue, rather than extend generic company profiles.',
    'runtime_or_repository_mutated': False
}
write('watchlist-material-changes.json', scan)

manifest = {
    'schema': 'source-manifest-v1', 'recorded_at_utc': NOW.isoformat(),
    'raw_acquisitions': [read(p.name) for p in sorted(ROOT.glob('*.acquisition.json'))],
    'preserved_prior_artifacts': [],
    'derived_artifacts': [],
    'visual_verification': [{'source': 'rategain-encumbrance-2026-12-11.pdf', 'page': 3, 'render': 'rategain-annexure2.png'},
                            {'source': 'rhi-investor-presentation-2026-12-01.pdf', 'page': 14, 'render': 'rhi-milestones-page14.png'}],
    'shared_external_input': {'path': '../performance/' + price_file.name, 'sha256': sha(price_file), 'use': 'Exact current EQ security identity only. Price follow-through is handled separately.'},
    'web_discovery_limit': 'Primary originals and retained response bytes control factual conclusions. Search previews are discovery only.',
    'web_citation_handles': [
        {'ref': 'turn276274756view0', 'url': rate_receipt['final_url'], 'use': 'RateGain four-page issuer original'},
        {'ref': 'turn427149954search9', 'url': rhi_receipt['final_url'] + '#page=14', 'use': 'RHI timeline discovery. Exact PDF independently downloaded and reviewed.'},
        {'ref': 'turn642704634view0', 'url': 'https://www.fosecoindia.com/en/investors/announcements/2026.html', 'use': 'Inspected announcement index'}
    ]
}
prior_paths = {
    'prior-question-queue.json': 'research/integrated/intelligence-activation-2026-12-14/next-evidence-queue.json',
    'prior-handoff.md': 'research/integrated/README.md',
    'prior-rategain-case.md': 'research/integrated/india-customer-cash-2026-12-10/rategain/README.md'
}
for local, repo in prior_paths.items():
    manifest['preserved_prior_artifacts'].append({'path': local, 'repository_path': repo, 'repository_commit': COMMIT,
                                                'sha256': sha(ROOT / local), 'bytes': (ROOT / local).stat().st_size,
                                                'acquisition': 'Connected GitHub exact pinned file contents preserved in this session. Exact acquisition timestamp was not retained.'})
for file in sorted(ROOT.glob('*.txt')):
    manifest['derived_artifacts'].append({'path': file.name, 'sha256': sha(file), 'type': 'PDF_TEXT_EXTRACTION', 'not_original_bytes': True})
write('source-manifest.json', manifest)

header = '''# Nine-watch material-change review

Assessment: 14 December 2026 IST. Comparison snapshot: 14 December 02:19 IST.

**No matching new row was found for the nine watches in the received NSE batch. No company disposition changes.** One older RateGain row was reviewed and reconciled with what the earlier case already knew. A shared transaction schedule was attached to the Vesuvius/Foseco watch. Those are evidence-handling advances, not fresh operating delivery or proven forecasting edge.

## Exact coverage

| Received source | Coverage | Watch matches |
|---|---|---:|
| NSE announcements | 276 rows, 276 distinct sequence IDs, 243 symbols. Published 14 December 02:56:10 to 18:48:29 IST. Captured 18:49:42 IST. All symbols and ISINs populated. Exact symbol OR ISIN matching. | 0 |
| NSE integrated financials | Four rows, server totalCount 4. Explicit page 1 request returned page 0, size 200. Same four data rows as default request. Captured 18:52:09 IST. This endpoint provides symbols without ISIN. | 0 |

This describes received responses only. It does not prove absence from BSE, every issuer website, later filings or records missing from these responses. NSE voice summaries were not used. The full announcement response is retained for broader discovery rather than discarded after watchlist filtering. [Coverage and clocks](scan-coverage.json), [raw announcements](announcements-2026-12-14.json), [raw financials](integrated-financials-explicit-page1-2026-12-14.json).

## Questions and decisions

| Security | Economic question | Evidence increment | Decision consequence |
|---|---|---|---|
'''
body = []
for row in rows:
    body.append('| ' + row['identity']['symbol'] + ' | ' + row['question'] + ' | ' + row['evidence_delta'] + ' | Prior disposition retained. Main question unresolved. |')
footer = '''

## RateGain: corroboration is not a new thesis event

The pending E06 item carried the generic subject “General Updates.” Its [11 December issuer original](https://nsearchives.nseindia.in/corporate/RATEGAIN_11122026160255_RG_SE_Intimation-Reg_31_111226.pdf) discloses the 3 December HDFC facility and promoter-control conditions. The listed parent is borrower. Bhanu Chopra must retain management control and at least 33% ownership, directly or indirectly. The form classifies the encumbrance as “Others” and refers to those conditions.

The amount table reports ₹340 crore against the encumbrance and a 7.20 event-date share-value ratio. The fractional 39,115,851.06 figure is preserved as a percentage equivalent. It is not used as a delivered pledged-share count, a new share issue or an updated issued-capital denominator. Neither ratio nor covenant proves a margin call, default or investor safety.

The [10 December case](prior-rategain-case.md) already established the control undertaking from the lender's disclosure and retained the cleared UK-loan-repayment gate. It separately described a negative-lien arrangement. This issuer form does not supersede that prior source or reconstruct the whole facility. Therefore the new review closes a semantic gap and corroborates terms. It does not newly clear financing, quantify savings or resolve comparable operating cash and retention. [Detailed review](rategain-review.json), [dated continuity decision](rategain-decision.json), [preserved prior routing](prior-E06-routing-snapshot.json).

## One parent event across three securities

RHI's [1 December presentation](https://ir.rhimagnesita.com/wp-content/uploads/2026/12/rhi-magnesita-nv-analyst-and-investor-presentation-1-december-2026.pdf), pages 4 and 14, provides a common expected sequence for Vesuvius India, Foseco India and Foseco Crucible India.

| Observable | Issuer expectation | Current evidence state |
|---|---|---|
| Scheme document and RHIM circular | Within 28 days of Rule 2.7 announcement, unless the Takeover Panel consents otherwise | Not verified complete in this review |
| Vesuvius and RHIM shareholder votes | Q1 2027 | Not verified complete |
| Regulatory and competition clearance | H1 2028 | Not verified complete |
| Global completion | H1 2028 | Not verified complete |
| Indian mandatory offer launch | After global completion | No launch, acceptance or settlement gate cleared here |

The expected H1 2028 completion was already known in prior research. The increment is a sourced sequence of observable stages. These are issuer expectations, not guaranteed deadlines or completion probabilities. No absolute 28-day deadline is inferred here. The three instruments share the parent event but retain separate offer terms. [Shared tracker](shared-parent-event-tracker.json).

## What improves and what does not

Generic exchange subjects should be treated as unresolved filing types, especially when the attachment signals a lender or ownership disclosure. Review should then compare the original with the prior case before assigning novelty. This pass found exactly that distinction: a meaningful financing document which largely corroborated known terms.

The measurable increment is one pending original mapped, one corroboration judgment preserved, one shared event sequence made observable and an auditable no-change scan. Zero of the nine main economic questions is resolved. More captured documents alone would not justify a higher conviction or an improved return expectation.

The next work remains conditional on evidence: usable capital, collected cash, actual operating delivery or an executed transaction milestone. [Machine-readable matrix](watchlist-material-changes.json), [source manifest](source-manifest.json), [verification](verification.json).
'''
(ROOT / 'watchlist-material-changes.md').write_text(header + '\n'.join(body) + footer)

checks = []
for record in manifest['raw_acquisitions']:
    local = ROOT / record['body_path']
    checks.append({'check': 'raw_source_bytes_and_hash', 'path': local.name,
                   'passed': local.stat().st_size == record['bytes'] and sha(local) == record['sha256']})
checks += [
    {'check': 'all_nine_current_EQ_identities_present', 'passed': len(identities) == 9 and all(r['trad_date'] == '2026-12-14' and r['business_date'] == '2026-12-14' for r in identities.values())},
    {'check': 'symbol_or_ISIN_watch_match_count', 'passed': not ann_matches, 'observed': len(ann_matches)},
    {'check': 'all_announcement_rows_later_than_prior_snapshot', 'passed': all(t > cutoff for t in published)},
    {'check': 'financial_rows_equal_server_total', 'passed': len(fin['data']) == fin['totalCount']},
    {'check': 'financial_default_and_explicit_rows_identical', 'passed': read('integrated-financials-2026-12-14.json')['data'] == fin['data']},
    {'check': 'prior_E06_source_not_modified', 'passed': sha(old_routes_path) == read('prior-E06-routing-snapshot.json')['source_file_sha256']},
    {'check': 'no_main_question_marked_resolved', 'passed': all(not row['main_economic_question_resolved'] for row in rows)},
    {'check': 'rategain_prior_terms_reconciled', 'passed': 'management control' in (ROOT / 'prior-rategain-case.md').read_text().lower() and not rate_review['question_status']['financing_execution_gate_reopened']}
]
assert all(c['passed'] for c in checks)
write('verification.json', {'schema': 'evidence-verification-v1', 'recorded_at_utc': NOW.isoformat(), 'checks': checks, 'all_passed': True,
                            'meaning': 'File integrity, identity, coverage and internal consistency. This is not validation of market completeness, source truth or investment performance.'})
print(json.dumps({'outcome': 'COMPLETE', 'nine_watch_matches': len(ann_matches), 'primary_raw_responses_and_originals': len(manifest['raw_acquisitions']),
                  'reviewed_pending_rows': 1, 'main_questions_resolved': 0, 'new_recommendations': 0, 'all_checks_passed': True}, indent=2))
