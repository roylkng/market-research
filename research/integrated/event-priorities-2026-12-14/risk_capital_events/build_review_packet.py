"""Rebuild derived research outputs without changing primary originals or receipts.

Run with Python 3.11+ from any working directory. This helper is local and offline.
The initial actual review clock is frozen in review-clock.json for faithful reruns.
The source manifest intentionally excludes itself to avoid a circular hash.
"""

from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json

ROOT = Path(__file__).resolve().parent
FEED_PATH = ROOT / 'retained-announcements-2026-12-14.json'
EXPECTED_FEED_SHA = '111f122cab761b6237f4e25fca9898aced5baf42e237ce7c7a23838882b68ff6'
RAW_ROW_HASH_RECIPE = "sha256(UTF-8(json.dumps(full_row, sort_keys=True, separators=(',', ':'), ensure_ascii=False))), without a trailing newline"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text())


def write(name, value):
    (ROOT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


feed_bytes = FEED_PATH.read_bytes()
assert sha(feed_bytes) == EXPECTED_FEED_SHA
feed = json.loads(feed_bytes)
selected = read('selected-metadata.json')['records']
definitions = read('review-definitions.json')['records']
identities = {x['symbol']: x for x in read('identity-observations.json')['records']}
assert len(feed) == 276
assert len(selected) == len(definitions) == 15

clock_path = ROOT / 'review-clock.json'
if clock_path.exists():
    reviewed_at = read(clock_path.name)['finalized_at_utc']
else:
    reviewed_at = datetime.now(timezone.utc).isoformat()
    write(clock_path.name, {
        'schema': 'actual-review-finalization-clock-v1',
        'finalized_at_utc': reviewed_at,
        'note': 'Actual packet finalization after primary text and specified visual review. Frozen on reproduction. Acquisition clocks remain in unchanged receipts.'
    })

records = []
for m in selected:
    row = feed[m['row_index_zero_based']]
    for key in ['seq_id', 'symbol', 'sm_isin', 'attchmntFile']:
        assert row[key] == m[key], (key, row['seq_id'])
    seq = row['seq_id']
    stem = row['symbol'] + '-' + seq
    receipt = read(stem + '-receipt.json')
    original = (ROOT / receipt['path']).read_bytes()
    assert original.startswith(b'%PDF')
    assert receipt['status'] == 200
    assert receipt['sha256'] == sha(original)
    assert receipt['bytes'] == len(original)
    row_sha = sha(json.dumps(row, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8'))
    assert row_sha == receipt['raw_row_sha256']
    assert receipt['feed_sha256'] == EXPECTED_FEED_SHA
    assert receipt['requested_url'] == row['attchmntFile']
    observed = identities[row['symbol']]['observed']
    assert len(observed) == 1
    current = observed[0]
    same = row['sm_isin'] == current['isin']
    if row['symbol'] == 'SPAL':
        identity_status = 'CORPORATE_ACTION_LINK_EVIDENCED_OLD_TO_CURRENT_ISIN'
        identity_note = 'The exact old and current ISINs are linked by the five-for-one split confirmations in SPAL-106886421.pdf pages 1-3. Both original feed metadata and observed current identity are retained. No price or return was calculated.'
    elif same:
        identity_status = 'MATCHED_ISIN_CURRENT_SERIES_' + current['series']
        identity_note = 'Exact feed and observed current ISIN match. The observation comes from the retained 14 December official final bhavcopy. No price join was performed.'
    else:
        identity_status = 'FEED_CURRENT_ISIN_MISMATCH_UNRESOLVED'
        identity_note = 'Feed and observed current ISIN differ. No historical corporate-action mapping is inferred from the symbol. No current price or valuation join is allowed on this evidence alone.'
        if row['symbol'] == 'OSIAHYPER':
            identity_note += ' The current ISIN is also printed on the original cover, but this does not reconcile the old feed identity. Observed series is BZ.'
    r = {
        'review_id': 'risk-capital-2026-12-14-' + seq,
        'seq_id': seq,
        'row_index_zero_based': m['row_index_zero_based'],
        'symbol': row['symbol'],
        'issuer_name': row['sm_name'],
        'feed_isin': row['sm_isin'],
        'observed_current_isin': current['isin'],
        'observed_series': current['series'],
        'identity_linkage_status': identity_status,
        'identity_source': 'identity-observations.json',
        'identity_note': identity_note,
        'current_price_join_performed': False,
        'feed_sha256': EXPECTED_FEED_SHA,
        'raw_row_sha256': row_sha,
        'raw_row_hash_recipe': RAW_ROW_HASH_RECIPE,
        'publication_time_as_reported': row['an_dt'],
        'publication_timezone': 'Asia/Kolkata',
        'exchange_dissemination_as_reported': row.get('exchdisstime'),
        'original_url': row['attchmntFile'],
        'original_sha256': sha(original),
        'original_bytes': len(original),
        'captured_at_utc': receipt['captured_at_utc'],
        'reviewed_at_utc': reviewed_at,
        'original_path': receipt['path'],
        'original_receipt_path': stem + '-receipt.json',
        'report_path': stem + '-review.md',
        'page_extraction_path': stem + '-pages.json',
        'source_status': 'ORIGINAL_REVIEWED',
        'review_scope': 'Bounded event review of the stated pages in the exact issuer or RP original. It does not verify the full company, every issuer assertion, legal merits, investment valuation or trade readiness.',
        'voice_summary_used': False,
        'current_price': None,
        'current_valuation': None,
        'expected_return': None,
        'recommendation_promotion': False,
    }
    r.update(definitions[seq])
    for fact in r['facts']:
        fact.setdefault('claim_status', 'issuer_reported_in_retained_primary_original' if row['symbol'] != 'OSIAHYPER' else 'resolution_professional_statement_in_retained_primary_original')
        assert fact['page'] in r['reviewed_pages']
    assert max(r['reviewed_pages']) <= receipt['pdf_pages']
    pages = read(r['page_extraction_path'])
    assert isinstance(pages, dict) and pages['source_pdf']['sha256'] == sha(original)
    for page in r['visual_verification_pages']:
        assert (ROOT / f'{stem}-verify-page{page}.png').is_file()
    if row['symbol'] == 'SPAL':
        r['identity_linkage_evidence'] = identities['SPAL']['corporate_action_linkage']
    records.append(r)

source_cutoff = max(x['captured_at_utc'] for x in records)
packet = {
    'schema_version': 1,
    'finalized_at_utc': reviewed_at,
    'source_cutoff_utc': source_cutoff,
    'feed_path': FEED_PATH.name,
    'feed_sha256': EXPECTED_FEED_SHA,
    'feed_captured_at_utc': '2026-12-14T13:19:42.080102Z',
    'raw_row_hash_recipe': RAW_ROW_HASH_RECIPE,
    'review_count': len(records),
    'issuer_count': len({r['symbol'] for r in records}),
    'scope': '15 selected exact rows from the retained 276-row, 243-symbol NSE response. This is not a new full-day or full-market scan. The retained response ends at 18:48:29 IST. No outside-feed absence claim is made.',
    'current_price_or_valuation_added': False,
    'automatic_recommendation_promotions': 0,
    'records': records,
}
write('reviews.json', packet)

for r in records:
    lines = [
        '# ' + r['title'], '',
        '**Decision effect:** ' + r['change'], '',
        '| Field | Observed state |', '|---|---|',
        f"| Row and identity | {r['row_index_zero_based']} / {r['seq_id']} / {r['symbol']} / feed `{r['feed_isin']}` |",
        f"| Current identity observation | `{r['observed_current_isin']}` / {r['observed_series']} |",
        f"| Identity linkage | {r['identity_linkage_status']} |",
        f"| Publication / dissemination | {r['publication_time_as_reported']} / {r['exchange_dissemination_as_reported']} IST |",
        f"| Original captured | {r['captured_at_utc']} |",
        f"| Review finalized | {r['reviewed_at_utc']} |",
        f"| Economic stage | {r['stage']} |",
        f"| Disposition | {r['disposition']} |", '',
        '## Question and evidence', '', r['question'], '',
    ]
    for f in r['facts']:
        lines.append(f"- **Page {f['page']}**, {f['claim_status']}: {f['text']}")
    lines.extend(['', '## What is new and what was already known', '', r['novelty_assessment'], '', r['prior_state'], '',
                  '## Interpretation and limits', '', r['do_not_infer'], '', r['identity_note'], ''])
    lines.extend('- ' + x for x in r['unresolved'])
    lines.extend(['', '## Next observation and gate', ''])
    lines.extend('- ' + x for x in r['next_observables'])
    lines.extend(['', r['gate'], '', '## Source custody and scope', '',
                  f"[Original exchange attachment]({r['original_url']}) · [Retained PDF]({r['original_path']}) · [Acquisition receipt]({r['original_receipt_path']}) · [Page extraction]({r['page_extraction_path']})", '',
                  f"Original SHA-256: `{r['original_sha256']}`. Bytes: {r['original_bytes']:,}.", '',
                  f"Feed SHA-256: `{r['feed_sha256']}`. Full row SHA-256: `{r['raw_row_sha256']}`.", '',
                  'Reviewed pages: ' + ', '.join(map(str, r['reviewed_pages'])) + '. Visual verification pages: ' + (', '.join(map(str, r['visual_verification_pages'])) or 'none, text review only') + '.', '',
                  r['review_scope'], '', r.get('additional_review_scope', ''), '',
                  'Current price, valuation and expected return remain null. No investment recommendation was promoted. The receipt preserves its acquisition-time pending-review state. The reviewed state is recorded here and in reviews.json.', ''])
    (ROOT / r['report_path']).write_text('\n'.join(lines))

relationships = [
    {'seq_id': '106886550', 'from': 'MEDPLUS', 'to': 'Optival Health Solutions Private Limited', 'relationship': 'parent_to_subsidiary', 'pages': [1], 'supported_effect': 'The disclosed licence interruption is at one subsidiary store.', 'limit': 'It is distinct from the parent buyback and is not a group-wide licence cancellation.'},
    {'seq_id': '106886485', 'from': 'Dabur India', 'to': 'Dabur International to Dabur Middle East', 'relationship': 'wholly_owned_step_down_chain', 'pages': [1, 2], 'supported_effect': 'The new Saudi entity remains 100% within the group ownership chain.', 'limit': 'No acquired external revenue, plant budget or consolidated cash remittance is established.'},
    {'seq_id': '106886509', 'from': 'OSIAHYPER CoC', 'to': 'Tata Capital, Bank of Baroda, Deutsche Bank and Bank of Maharashtra', 'relationship': 'reported_creditor_classification_and_CoC_membership', 'pages': [13], 'supported_effect': 'The RP describes added financial creditors and Bank of Maharashtra reclassification to an operational creditor.', 'limit': 'No fresh rescue funding, claim repayment or financial materiality for any lender is established.'},
    {'seq_id': '106886509', 'from': 'OSIAHYPER', 'to': 'Former store lessors', 'relationship': 'lease_cancellation_and_fixed_asset_settlement', 'pages': [14, 20], 'supported_effect': 'Unresolved removal or settlement of fixtures can affect lease claims and recoverable cash.', 'limit': 'Agenda proposals and valuation figures are not completed asset-sale proceeds.'},
    {'seq_id': '106886411', 'from': 'MTNL', 'to': 'BSNL', 'relationship': 'same_executive_additional_finance_charge', 'pages': [1, 2], 'supported_effect': 'The government order continues an existing shared finance responsibility.', 'limit': 'No merger, debt transfer or funding commitment follows from this relationship.'},
    {'seq_id': '106886421', 'from': 'SPAL', 'to': 'CDSL and NSDL', 'relationship': 'depository_confirmed_security_conversion', 'pages': [2, 3], 'supported_effect': 'Both confirmations link old and current ISINs and reconcile the split quantities.', 'limit': 'The letters establish no material revenue event for the depositories and no stock return for SPAL.'},
]
by_seq = {x['seq_id']: x for x in records}
for x in relationships:
    r = by_seq[x['seq_id']]
    x.update(original_path=r['original_path'], original_sha256=r['original_sha256'], original_url=r['original_url'], reviewed_at_utc=reviewed_at)
write('supported-relationships.json', {'schema': 'source_bound_event_relationships_v1', 'scope': 'Only relationships explicitly supported by the retained originals. Mechanism comparisons do not establish common counterparties or sector-wide materiality.', 'records': relationships})

checks = {
    'feed_rows': len(feed),
    'selected_rows': len(records),
    'unique_seq_ids': len({r['seq_id'] for r in records}),
    'issuers': len({r['symbol'] for r in records}),
    'successful_originals': len(records),
    'original_bytes': sum(r['original_bytes'] for r in records),
    'original_pdf_pages': sum(read(r['original_receipt_path'])['pdf_pages'] for r in records),
    'all_source_and_row_hashes_match': True,
    'current_price_or_valuation_joins': 0,
    'recommendation_promotions': 0,
    'medplus_spend_inr_to_crore': str(Decimal('1298278494.81') / Decimal('10000000')),
    'medplus_share_reduction': 120156156 - 118064434,
    'medplus_share_reduction_equals_bought': 120156156 - 118064434 == 2091722,
    'medplus_potential_revenue_loss_inr': str(Decimal('0.48') * Decimal('100000')),
    'dabur_initial_subscription_sar': 5000 * 100,
    'spal_old_depository_sum': 1440831 + 23698052,
    'spal_new_depository_sum': 7204155 + 118490260,
    'spal_ratio_and_nominal_capital_reconcile': (1440831 + 23698052) * 5 == 7204155 + 118490260 == 125694415 and 25138883 * 10 == 125694415 * 2,
    'drreddy_disclosed_penalty_lakh': str(Decimal('1211446') / Decimal('100000')),
    'schaeffler_aggregate_grants_inr': 10 * 200000,
    'unitdspr_score_point_change': str(Decimal('71.4') - Decimal('72.8')),
    'unresolved_identity_symbols': sorted({r['symbol'] for r in records if r['identity_linkage_status'] == 'FEED_CURRENT_ISIN_MISMATCH_UNRESOLVED'}),
    'spal_identity_conversion_evidenced': True,
    'osiahyer_observed_series': 'BZ',
    'scope_limit': 'These are byte, identity, page-bound and arithmetic checks. They do not validate issuer assertions, financial legality, investment attractiveness or a model.'
}
assert checks['medplus_share_reduction_equals_bought']
assert checks['spal_ratio_and_nominal_capital_reconcile']
assert checks['unresolved_identity_symbols'] == ['DRREDDY', 'OSIAHYPER', 'SCHAEFFLER']
write('packet-checks.json', {'schema': 'bounded_research_packet_checks_v1', 'checked_at_utc': reviewed_at, 'checks': checks})

def role(path):
    if path.suffix == '.pdf': return 'primary_original'
    if path.name.endswith('-receipt.json'): return 'unchanged_acquisition_receipt'
    if path.suffix == '.png': return 'derived_visual_verification'
    if path.name.endswith('-pages.json'): return 'derived_page_text_extraction'
    if path.name == FEED_PATH.name: return 'exact_retained_announcement_response'
    if path.suffix == '.py': return 'portable_reproduction_helper'
    return 'derived_review_or_metadata'

write('source-manifest.json', {
    'schema': 'risk_capital_source_manifest_v1',
    'generated_at_utc': reviewed_at,
    'source_cutoff_utc': source_cutoff,
    'feed_sha256': EXPECTED_FEED_SHA,
    'note': 'Manifest excludes itself. Original PDF and acquisition receipt bytes are preserved. Derived review files do not alter the acquisition-time receipt state.',
    'files': [
        {'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes()), 'role': role(p)}
        for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name != 'source-manifest.json' and '__pycache__' not in p.parts
    ]
})
print(json.dumps({'reviews': len(records), 'issuers': checks['issuers'], 'original_bytes': checks['original_bytes'], 'original_pages': checks['original_pdf_pages'], 'reviewed_at_utc': reviewed_at, 'source_cutoff_utc': source_cutoff, 'reviews_sha256': sha((ROOT / 'reviews.json').read_bytes()), 'manifest_sha256': sha((ROOT / 'source-manifest.json').read_bytes()), 'checks': 'passed'}, ensure_ascii=False))
