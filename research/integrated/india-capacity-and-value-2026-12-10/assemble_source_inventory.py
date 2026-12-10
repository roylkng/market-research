"""Normalize retained source custody without running a financial model."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET
import zipfile

PACKET = Path(__file__).resolve().parent
PREFIX = 'work/india-capacity-value/originals/'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def format_check(path, raw):
    suffix = path.suffix.lower()
    result = {'status': 'PASS', 'semantic_claim_validation': False}
    if suffix == '.pdf':
        assert b'%PDF-' in raw[:1024], path
        assert b'%%EOF' in raw[-4096:], path
        result.update(kind='PDF', method='Header and end marker checked. No fresh page-level interpretation implied.')
    elif suffix == '.json':
        obj = json.loads(raw)
        result.update(kind='JSON', method='Standard-library JSON parse', top_level_type=type(obj).__name__)
        if isinstance(obj, list):
            result['top_level_rows'] = len(obj)
    elif suffix == '.xml':
        obj = ET.fromstring(raw)
        result.update(kind='XML', method='Standard-library XML parse', root_tag=obj.tag)
    elif suffix == '.csv':
        rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        assert rows, path
        result.update(kind='CSV', method='Standard-library CSV parse', data_rows=len(rows))
    elif suffix == '.html':
        assert b'<html' in raw[:1000000].lower() or b'<!doctype html' in raw[:1000000].lower(), path
        result.update(kind='HTML', method='HTML document marker checked. No fresh page-level interpretation implied.')
    elif suffix == '.zip':
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            assert archive.testzip() is None, path
            members = [{'name': info.filename, 'bytes': info.file_size} for info in archive.infolist()]
        result.update(kind='ZIP', method='Every member CRC checked', members=members)
    else:
        raise ValueError(f'Unclassified original format: {path}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originals-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=PACKET / 'source-originals.json')
    args = parser.parse_args()
    root = args.originals_root.resolve()
    originals = {}
    receipts = {}
    failures = {}
    processing = []

    def read(name, json_value=True):
        path = PACKET / name
        raw = path.read_bytes()
        receipts[name] = {'path': name, 'bytes': len(raw), 'sha256': digest(raw)}
        return json.loads(raw) if json_value else raw.decode('utf-8')

    def relative(value):
        value = value.removeprefix(PREFIX)
        path = PurePosixPath(value)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError(f'Unsafe source path: {value}')
        return path.as_posix()

    def add_record(record, receipt, alias_id=None, inspection=None):
        record = dict(record)
        value = next((record[k] for k in ('path', 'source_path', 'original_path', 'relative_original_path') if record.get(k)), None)
        url = record.get('url', record.get('requested_url'))
        observed = record.get('observed_at_utc', record.get('observed_utc'))
        alias = {
            'receipt_path': receipt,
            'source_id': alias_id or record.get('source_id', record.get('id', record.get('file'))),
            'recorded_id': record.get('id', record.get('file')),
            'requested_url': url,
            'final_url': record.get('final_url'),
            'source_date': record.get('source_date', record.get('publication_date', record.get('publication_or_period', record.get('publication')))),
            'source_period': record.get('source_period'),
            'observed_at_utc': observed,
            'raw_capture_status': record.get('capture_status', record.get('status', record.get('status_scope'))),
            'http_status': record.get('http_status', record.get('status_code')),
            'source_scope': record.get('source_scope', record.get('scope', record.get('limitation'))),
        }
        if value is None:
            key = (url, observed)
            failure = failures.setdefault(key, {
                'requested_url': url, 'observed_at_utc': observed,
                'capture_state': 'NO_ORIGINAL_PAYLOAD_RETAINED',
                'error': record.get('error'), 'aliases': [], 'inspection_records': [],
            })
            failure['aliases'].append(alias)
            if inspection:
                failure['inspection_records'].append(inspection)
            return
        rel = relative(value)
        path = root / rel
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'Missing or symlinked original: {path}')
        if rel not in originals:
            raw = path.read_bytes()
            originals[rel] = {
                'path': rel, 'repository_path': PREFIX + rel,
                'archive_member': 'originals/' + rel,
                'bytes': len(raw), 'sha256': digest(raw),
                'capture_state': 'ORIGINAL_BYTES_RETAINED_AND_REHASHED',
                'format_check': format_check(path, raw),
                'aliases': [], 'inspection_records': [],
            }
        item = originals[rel]
        if 'bytes' in record:
            assert item['bytes'] == record['bytes'], (receipt, rel, 'byte count')
        if 'sha256' in record:
            assert item['sha256'] == record['sha256'], (receipt, rel, 'hash')
        item['aliases'].append(alias)
        if inspection and inspection not in item['inspection_records']:
            item['inspection_records'].append(inspection)

    def evidence(state, details, path):
        return {'state': state, 'details': details, 'evidence_path': path, 'attribution': 'Recorded in the named lane or integration source note. Inventory assembly rechecks custody and format only.'}

    market = read('market-sources.json')
    for record in market:
        add_record(record, 'market-sources.json', inspection=evidence('STRUCTURED_SOURCE_PARSED_SELECTED_ROWS_VERIFIED', record['limitation'], 'market-and-scope.md'))
    initial_market = read('reviews/market-capture-initial.json')
    for record in initial_market:
        add_record(record, 'reviews/market-capture-initial.json')
        processing.append({'record_source': 'reviews/market-capture-initial.json', 'stage': 'Initial row selection', 'associated_path': record['path'], 'error': record['error'], 'resolution': 'Corrected selectors reparsed the same retained bytes. No new capture or financial-model execution.', 'details': record['limitation']})

    competition_inspection = {
        'COMP-TATA-2023': ('SELECTED_TABLE_VISUALLY_INSPECTED', 'Original two-page filing retained. Capacity table on PDF page 2 visually inspected.'),
        'COMP-TATA-FY26': ('SELECTED_TEXT_INSPECTED', 'Relevant Solubles and production-facility wording read in original HTML.'),
        'COMP-LDC-2023': ('PUBLISHER_TEXT_INSPECTED_WITHOUT_RETAINED_ORIGINAL', 'Publisher text inspected through web retrieval. Direct original-byte request returned HTTP 403. No original payload in this archive.'),
        'COMP-OFI-2026': ('SELECTED_TEXT_INSPECTED', 'Supplier capability wording read. Marketing assertions remain attributed to the supplier.'),
    }
    for record in read('competition-sources.json'):
        state, detail = competition_inspection[record['id']]
        add_record(record, 'competition-sources.json', inspection=evidence(state, detail, 'competition-challenge.md'))

    vintage = read('vintage-source.json')
    add_record(vintage, 'vintage-source.json', alias_id='V1', inspection=evidence('SELECTED_TEXT_INSPECTED', 'Call printed pages 3–5 and 9 inspected. Management statements remain attributed claims.', 'vintage-discovery.md'))
    for record in read('vintage-capital-sources.json'):
        warrant = 'warrants' in record['path']
        record['source_date'] = '2026-11-11' if warrant else '2026-11-12 filing, September 2026 reporting period'
        add_record(record, 'vintage-capital-sources.json', alias_id='V2' if warrant else 'V3', inspection=evidence('SELECTED_TABLE_VISUALLY_INSPECTED' if warrant else 'SELECTED_TEXT_AND_UTILIZATION_TABLE_INSPECTED', 'PDF pages 1 and 3, warrant table visually inspected.' if warrant else 'PDF pages 4 and 6–10 initially inspected. During integration, root also checked PDF page 13 table header (printed 12), PDF page 15 total (printed 14), and PDF page 16 footnote. The dated table states ₹191.33cr utilized and ₹0 unutilized through 30 September 2026. The report is not an audit.', 'vintage-discovery.md'))
    record = read('vintage-announcement-receipt.json')
    add_record(record, 'vintage-announcement-receipt.json', inspection=evidence('STRUCTURED_RESPONSE_PARSED', 'Three rows in the bounded symbol/date response. Not comprehensive exchange coverage.', 'vintage-discovery.md'))

    ccl_doc = read('ccl/source-ledger.md', False)
    for record in read('ccl/capture-receipts.json'):
        row = next(line for line in ccl_doc.splitlines() if line.startswith('| S') and f"`{record['file']}`" in line)
        cells = [part.strip() for part in row.split('|')]
        state = 'SELECTED_SOURCE_CONTENT_INSPECTED'
        if 'visually' in cells[3]:
            state = 'SELECTED_PAGES_VISUALLY_INSPECTED'
        if record['file'].endswith('.json'):
            state = 'STRUCTURED_RESPONSE_PARSED'
        add_record(record, 'ccl/capture-receipts.json', alias_id=cells[1], inspection=evidence(state, cells[3] + ' ' + cells[4], 'ccl/source-ledger.md'))
    add_record({'path': 'market/nse-equities-20261210.zip', 'id': 'M1', 'scope': 'Shared official equity archive used for the CCL row.'}, 'ccl/source-ledger.md', inspection=evidence('SELECTED_ROW_CHECKED', 'CCL EQ, ISIN INE421D01022, completed close used rather than last trade.', 'ccl/source-ledger.md'))
    add_record({'path': 'ccl/tata-q2-fy27.pdf', 'id': 'C3', 'scope': 'Shared Tata presentation used in the integrated competition challenge.'}, 'competition-challenge.md', inspection=evidence('SELECTED_TEXT_INDEPENDENTLY_INSPECTED_DURING_INTEGRATION', 'PDF page 21 was also read independently during integration.', 'competition-challenge.md'))

    pricol_doc = read('pricol/source-notes.md', False)
    for record in read('pricol/source-manifest.json')['sources']:
        key = record['note_key']
        row = next(line for line in pricol_doc.splitlines() if line.startswith('| ' + key + ' |'))
        detail = row.split('|')[3].strip()
        add_record(record, 'pricol/source-manifest.json', alias_id=key, inspection=evidence('SELECTED_SOURCE_CONTENT_INSPECTED', detail, 'pricol/source-notes.md'))

    cms = read('cms/source-manifest.json')
    for record in cms['sources']:
        state = 'SELECTED_SOURCE_CONTENT_INSPECTED'
        if record['source_id'] in ('C4', 'C5'):
            state = 'TEXT_EXTRACTED_FOR_CONTINUITY_NO_NEW_INDEPENDENT_CLAIM'
        elif record['source_id'] == 'C12':
            state = 'BOTH_PAGES_VISUALLY_INSPECTED'
        elif record['source_id'] == 'C16':
            state = 'NO_ORIGINAL_INSPECTION_RETRIEVAL_FAILED'
        elif record['source_id'].startswith('C6'):
            state = 'STRUCTURED_RESPONSE_PARSED'
        add_record(record, 'cms/source-manifest.json', inspection=evidence(state, record['inspection'], 'cms/source-manifest.json'))
    shared = cms['shared_market_source']
    add_record(shared, 'cms/source-manifest.json', alias_id='M', inspection=evidence('SELECTED_ROW_INDEPENDENTLY_PARSED', shared['inspection'], 'cms/source-manifest.json'))
    for name in ('cms/capture-01.json', 'cms/capture-02.json', 'cms/capture-03.json'):
        for record in read(name):
            add_record(record, name)
    for failure in cms['failed_non_numerical_attempts']:
        processing.append({'record_source': 'cms/source-manifest.json', **failure})
    processing.extend([
        {'record_source': 'market-and-scope.md', 'stage': 'Web reader', 'associated_path': 'market/nse-indices-20261210.csv', 'error': 'Web-search reader could not open index CSV', 'resolution': 'Direct acquisition succeeded. Original CSV retained and parsed.'},
        {'record_source': 'vintage-discovery.md', 'stage': 'Web reader', 'associated_path': 'competition/vintage-monitoring-20261112.pdf', 'error': 'The .in URLs failed in web reader', 'resolution': 'Direct retrieval and .com web reading succeeded. Original bytes retained.'},
    ])
    for name in ('market-and-scope.md', 'competition-challenge.md', 'vintage-discovery.md'):
        read(name, False)

    excluded = []
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel in originals:
            continue
        if path.suffix.lower() not in ('.txt', '.png'):
            raise ValueError(f'Unmanifested non-derivative file: {rel}')
        raw = path.read_bytes()
        excluded.append({'path': rel, 'bytes': len(raw), 'sha256': digest(raw), 'reason': 'Extracted text or rendered page derivative. Not a publisher original and not an archive member.'})
    source_rows = [originals[key] for key in sorted(originals)]
    group_totals = {}
    for item in source_rows:
        group = item['path'].split('/')[0]
        count = group_totals.setdefault(group, {'original_file_count': 0, 'original_bytes': 0})
        count['original_file_count'] += 1
        count['original_bytes'] += item['bytes']
    failure_rows = sorted(failures.values(), key=lambda row: row['requested_url'])
    result = {
        'schema_version': 1,
        'scope': 'Original-source custody for India capital choices, 10 December 2026. This inventory is not a financial result or a new market observation.',
        'verified_at_utc': datetime.now(timezone.utc).isoformat(),
        'originals_root_repository_relative': PREFIX.rstrip('/'),
        'path_conventions': {'original_path': 'originals[].path is relative to --originals-root', 'archive_member': 'originals/ followed by original path', 'receipt_and_evidence_paths': 'Relative to this packet directory'},
        'definitions': {
            'capture_state': 'Actual retained bytes were rehashed and matched to every applicable receipt. This alone does not validate the source statements.',
            'format_check': 'Structural parse or document signature check performed during inventory assembly. Not a fresh semantic audit.',
            'inspection_records': 'Dated session inspection scope documented by the named author or integrator. Raw pending-inspection capture labels are preserved in aliases.',
            'deduplication': 'One member per actual relative file path. Identical contents at different source paths remain distinct requests and are not counted as independent economic evidence.',
            'derivatives': 'Extracted text and rendered PNG files were identified and rehashed but excluded from original counts, bytes and ZIP membership.',
        },
        'totals': {'original_file_count': len(source_rows), 'original_bytes': sum(row['bytes'] for row in source_rows), 'source_alias_records': sum(len(row['aliases']) for row in source_rows), 'retrieval_failure_events': len(failure_rows), 'processing_failure_records': len(processing), 'excluded_derivative_count': len(excluded), 'excluded_derivative_bytes': sum(row['bytes'] for row in excluded)},
        'groups': group_totals,
        'originals': source_rows,
        'retrieval_failures': failure_rows,
        'processing_failures': processing,
        'excluded_derivatives': excluded,
        'manifest_receipts': [receipts[key] for key in sorted(receipts)],
        'limitations': ['All source dates and observation dates remain source-specific. Capturing an older filing does not make it a new financial observation.', 'Bounded empty exchange responses do not prove the absence of other disclosures.', 'The source bundle contains no acquired payload for failed LDC and optional CMS requests.', 'This archive does not include earlier-period source originals referenced by historical research outside this session.'],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        raise FileExistsError(args.output)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'output': str(args.output), 'totals': result['totals'], 'groups': group_totals}, indent=2))


if __name__ == '__main__':
    main()
