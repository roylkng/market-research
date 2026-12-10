"""Build source and decision manifests from existing bytes, without rerunning valuation."""
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[4]
LANE = Path(__file__).parent


def build():
    rows = sum((json.loads(p.read_text()) for p in sorted(LANE.glob('capture-*.json'))), [])
    meta = {
        'annual_fy26.pdf': ('C1', '2026-08-27', 'Audited14May2026, exchange filing27August2026', 'Text checked: capital allocation, share capital, PDF109 cash,118-119 assets/loans,126 leases. No fresh financial-page image inspection.'),
        'h1fy27.pdf': ('C2', '2026-11-13', 'H1 to30September2026', 'PDF7-9 consolidated profit, balance and cash statements text checked.'),
        'call_h1fy27.pdf': ('C3', '2026-11-18', 'Call14November2026', 'Text checked: business/mix, capital claims, PDF12-13 capex/aging and20 customer loan.'),
        'presentation_h1fy27.pdf': ('C4', '2026-11-13', 'H1 FY27', 'Original retained and text extracted. Continuity corroboration, no new independent claim.'),
        'agm_voting.pdf': ('C5', '2026-09-21', 'AGM cutoff14September2026', 'Original retained and text extracted. Current denominator established byC12/C15.'),
        'announcements_20261128_20261210.json': ('C6A', None, '28November-10December query', 'One row,4December meeting notice. Bounded query, not certified exchange completeness.'),
        'sast_20261128_20261210.json': ('C6B', None, '28November-10December query', 'Empty acqNameList/data. Positive BSE disclosureC12 exposes coverage limitation.'),
        'rbi_oct2026.html': ('C7', None, 'October2026 provisional', 'Header, total row and26numeric columns read in HTML and primary web extraction. Value units INR000.'),
        'rbi_oct2025.html': ('C8', None, 'October2025 provisional', 'Header, total row and26numeric columns read in HTML and primary web extraction. Value units INR000.'),
        'rbi_psi_oct2026.html': ('C9', None, 'October2026 provisional', 'Primary table text inspected for scope. Not mixed with bankwise ATM counts.'),
        'cms_ir_index.html': ('C10', None, 'Live page observed10December', 'Investor index and latest period read. Not a complete exchange inventory.'),
        'cms_disclosure_index.html': ('C11', None, 'Live page observed10December', 'Titles and allotment/buyback links inspected. Latest exchange coverage incomplete.'),
        'sbi_disposal_20261204.pdf': ('C12', '2026-12-04', 'Letter3December, transaction2December', 'Image-only2pagePDF. Both pages rendered and visually inspected.160063415shares, market sale.'),
        'investor_meeting_20261204.pdf': ('C13', '2026-12-04', 'Scheduled10December11:00-12:00IST', 'Primary web text read. Public information notice, not proof of meeting outcome.'),
        'esop_june2026.pdf': ('C15', '2026-06-19', '19June allotment after buyback', 'Original1pagePDF text checked. Exact365000newshares,4939126retired and160063415post-event.'),
        'buyback_extinguishment_202606.pdf': ('C16', None, 'Optional historical closure source', 'Timed out. No original. June allotmentC15 independently supplies complete bridge.'),
    }
    for row in rows:
        ident, pub, period, inspection = meta[row['id']]
        row.update(source_id=ident, publication_date=pub, source_period=period, inspection=inspection)
        if row.get('relative_original_path'):
            path = ROOT / row['relative_original_path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
            assert path.stat().st_size == row['bytes']
            if row['id'].endswith('.html'):
                row['status'] = 'ORIGINAL_HTML_BYTES_CAPTURED_CONTENT_SCOPE_INSPECTED'
    market = ROOT / 'work/india-capacity-value/originals/market/nse-equities-20261210.zip'
    market_hash = hashlib.sha256(market.read_bytes()).hexdigest()
    assert market_hash == 'abfebd1f29d736f876f4dd2548cce77a16a0df60a023281998f41708c3cf9dfd'
    with zipfile.ZipFile(market) as archive:
        names = [n for n in archive.namelist() if n.lower().endswith('.csv')]
        assert len(names) == 1
        records = csv.DictReader(io.StringIO(archive.read(names[0]).decode('utf-8-sig')))
        price = next(r for r in records if r['TckrSymb'] == 'CMSINFO' and r['SctySrs'] == 'EQ')
    assert price['ISIN'] == 'INE925R01014' and price['ClsPric'] == '212.08' and price['TradDt'] == '2026-12-10'
    manifest = {
        'scope': 'Primary originals and bounded responses captured10December2026. Text and rendered PNG derivatives are not source originals.',
        'sources': rows,
        'shared_market_source': {'source_id': 'M', 'original_path': market.relative_to(ROOT).as_posix(), 'sha256': market_hash, 'inspection': 'CMS EQ row independently parsed from shared original ZIP, exact date/ISIN/close matched.'},
        'failed_non_numerical_attempts': [
            {'type': 'HTML link parsing', 'failure': 'BeautifulSoup ModuleNotFoundError', 'resolution': 'Standard-library and bounded HTML inspection. No valuation executed.'},
            {'type': 'Search-service primary PDF open', 'source': 'C12', 'failure': 'Web provider could not open BSE PDF', 'resolution': 'Original downloaded directly, rendered and visually inspected.'},
            {'type': 'Metadata assembly helper', 'failure': 'SyntaxError in final summary print, before any statements executed', 'resolution': 'Corrected in retained assemble_metadata.py. No valuation executed or result produced.'},
        ],
        'numerical_executions': [{'path': 'execution/v001', 'status': 'SUCCESS', 'result_path': 'execution/v001/results.json', 'new_market_evidence_count': 0, 'new_fdr_contribution': 0}],
    }
    (LANE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    output = LANE / 'execution/v001/results.json'
    result = json.loads(output.read_text())
    working = result['main_scenarios']['working']
    decision = {
        'decision_date': '2026-12-10', 'price_date': '2026-12-10', 'price': 212.08, 'symbol': 'CMSINFO',
        'disposition': 'WATCH_CASH_CONVERSION_AND_RENEWAL', 'conditional_purchase_candidate': True,
        'funding_gate': 'Core cash paths need no new debt or primary equity. Physical capital adequacy remains conditional.',
        'integrity_gate': 'No new established veto. Specific disclosure questions remain.',
        'working_irr_5y': working['values']['5']['irr'], 'working_irr_10y': working['values']['10']['irr'],
        'working_retained_operating_valuation_5y': working['retained_operating_valuation']['5']['irr'],
        'working_retained_operating_valuation_10y': working['retained_operating_valuation']['10']['irr'],
        'strongest_positive_case': 'Persistently lower recurring capital intensity, fixed-fee margins and sound collections. One-year guidance does not establish this.',
        'highest_value_next_evidence': 'Cash schedule reconciling H1investment payments and customer-loan/aged-receivable collections, with renewal capital requirements.',
        'probability_of_beating_benchmark': None, 'position_size': None,
        'reason_for_null': 'No calibrated return probabilities or portfolio sizing authority.',
        'source_output': 'execution/v001/results.json', 'source_output_sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
        'scope': 'Derived decision summary, no additional numerical model execution.',
    }
    (LANE / 'decision.json').write_text(json.dumps(decision, indent=2) + '\n')
    return {'sources': len(rows), 'originals': sum('relative_original_path' in r for r in rows), 'original_bytes': sum(r.get('bytes', 0) for r in rows), 'price_verified': price['ClsPric']}


if __name__ == '__main__':
    print(json.dumps(build(), indent=2))
