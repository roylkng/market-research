#!/usr/bin/env python3
"""Package observed source bytes with hashes and explicit same-byte aliases."""
from pathlib import Path
from collections import defaultdict
import datetime
import hashlib
import json
import mimetypes
import zipfile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'output'
EXCLUDED = {'baseline', 'prior_sources', 'runtimes', 'output', 'stage', 'library_helpers_current', 'revision_history', 'archive', '__pycache__'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(value):
    if isinstance(value, list):
        for item in value:
            yield from records(item)
    elif isinstance(value, dict):
        if any(key in value for key in ['url', 'source_url']) and any(key in value for key in ['file', 'local_path', 'path', 'sha256', 'bytes']):
            yield value
        else:
            for item in value.values():
                if isinstance(item, (list, dict)):
                    yield from records(item)


def main():
    OUTPUT.mkdir(exist_ok=True)
    manifests, rows, selected = [], [], set()
    for path in ROOT.rglob('*.json'):
        relative = path.relative_to(ROOT)
        if set(relative.parts) & EXCLUDED:
            continue
        if not (path.name.startswith('capture') or path.name in {'source_captures.json', 'source_register.json', 'sources.json'}):
            continue
        data = json.loads(path.read_text())
        manifests.append({'path': relative.as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size})
        for n, item in enumerate(records(data)):
            row = dict(item)
            row['input_manifest'] = relative.as_posix()
            row['record_id'] = f'{relative.as_posix()}#{item.get("id", n)}'
            raw = item.get('local_path') or item.get('path') or item.get('file')
            resolved = None
            if isinstance(raw, str):
                for candidate in [Path(raw), path.parent / raw, ROOT / raw, ROOT.parent / raw]:
                    if candidate.is_file():
                        resolved = candidate.resolve()
                        break
            if resolved:
                actual = sha(resolved)
                declared = item.get('sha256')
                if declared:
                    assert actual == declared, f'Source bytes changed: {row["record_id"]}'
                if item.get('bytes') is not None:
                    assert resolved.stat().st_size == item['bytes'], row['record_id']
                selected.add(resolved)
                row['verified_workspace_path'] = str(resolved)
                row['verified_sha256'] = actual
                row['verified_bytes'] = resolved.stat().st_size
                row['archive_status'] = 'VERIFIED_ORIGINAL_RETAINED'
            else:
                row['archive_status'] = 'NO_LOCAL_ORIGINAL_FOR_THIS_RECORD'
            rows.append(row)

    # Retain current original responses even where a capture-only index was not
    # promoted to a claim. Their status is not inferred to mean semantic validation.
    for lane in ['sjs', 'control_print', 'discovery', 'fiem', 'counterparty', 'market']:
        for path in (ROOT / lane).rglob('*'):
            if path.is_file() and 'originals' in path.relative_to(ROOT).parts:
                selected.add(path.resolve())

    by_hash = defaultdict(list)
    for path in sorted(selected):
        by_hash[sha(path)].append(path)
    canonical, alias_map = [], {}
    for checksum, paths in sorted(by_hash.items(), key=lambda pair: str(pair[1][0])):
        current = [p for p in paths if 'prior_sources' not in p.relative_to(ROOT).parts]
        chosen = current[0] if current else paths[0]
        relative = chosen.relative_to(ROOT)
        if 'prior_sources' in relative.parts:
            archive_path = 'originals/inherited_control_print/' + chosen.name
        else:
            parts = list(relative.parts)
            if 'originals' in parts:
                parts.remove('originals')
            archive_path = 'originals/' + '/'.join(parts)
        data = chosen.read_bytes()
        validation = 'RESPONSE_BYTES_RETAINED_ONLY'
        if chosen.suffix.lower() == '.pdf':
            assert data.startswith(b'%PDF-'), chosen
            validation = 'PDF_SIGNATURE_ONLY'
        elif chosen.suffix.lower() == '.zip':
            with zipfile.ZipFile(chosen) as z:
                assert z.testzip() is None
            validation = 'ZIP_CRC_PASS'
        elif chosen.suffix.lower() == '.json':
            json.loads(data)
            validation = 'JSON_PARSED'
        associated = [r for r in rows if r.get('verified_sha256') == checksum]
        item = {'archive_path': archive_path, 'workspace_path': str(chosen), 'sha256': checksum,
            'bytes': len(data), 'media_type': mimetypes.guess_type(chosen.name)[0],
            'format_validation': validation,
            'aliases': [p.relative_to(ROOT).as_posix() for p in paths],
            'source_urls': sorted({r.get('url') or r.get('source_url') for r in associated if r.get('url') or r.get('source_url')}),
            'source_record_ids': [r['record_id'] for r in associated],
            'scope': 'Source custody only. Review scopes and claim limits remain in the individual source records and case notes.'}
        canonical.append(item)
        for p in paths:
            alias_map[p.relative_to(ROOT).as_posix()] = archive_path
        for r in associated:
            r['canonical_archive_path'] = archive_path

    custody = {'schema_version': 1, 'as_of': '2026-11-30',
        'assembled_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'purpose': 'Original public source bytes supporting the franchise-options packet, including inherited originals newly inspected.',
        'counting_contract': 'Identical byte hashes have one canonical file and multiple aliases. Re-downloads, issuer mirrors and restored source bytes are not independent corroboration.',
        'scope_limits': ['Retained bytes are not proof that a claim is correct.', 'Observation timestamps are not publication dates.', 'Source records without retained originals remain explicitly unverified.', 'Inherited originals preserve prior observation dates. Their rehydration is not a new public capture.', 'Capture-only API/index responses do not automatically substantiate investment claims.'],
        'counts': {'canonical_originals': len(canonical), 'file_aliases': len(selected),
            'duplicate_byte_aliases': len(selected) - len(canonical),
            'canonical_bytes': sum(r['bytes'] for r in canonical), 'source_records': len(rows),
            'records_without_original': sum(r['archive_status'] != 'VERIFIED_ORIGINAL_RETAINED' for r in rows)},
        'input_manifests': manifests, 'canonical_originals': canonical, 'source_records': rows,
        'alias_to_canonical_archive_path': alias_map}
    (ROOT / 'source_custody.json').write_text(json.dumps(custody, indent=2, ensure_ascii=False) + '\n')
    archive = OUTPUT / 'franchise_options_sources_2026-11-30.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for item in canonical:
            z.write(item['workspace_path'], item['archive_path'])
        z.write(ROOT / 'source_custody.json', 'source_custody.json')
        z.writestr('README.txt', 'Original public sources for the 30 November 2026 franchise-options research.\nUse source_custody.json to resolve aliases, observation dates, hashes and claim limits.\nThe archive contains original source material, not a claim of independent investment validation.\nCalculators and decisions are maintained separately in the reviewed Git repository.\n')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for item in canonical:
            data = z.read(item['archive_path'])
            assert hashlib.sha256(data).hexdigest() == item['sha256']
    receipt = {'filename': archive.name, 'workspace_path': str(archive),
        'sha256': sha(archive), 'bytes': archive.stat().st_size,
        'source_custody_sha256': sha(ROOT / 'source_custody.json'), 'counts': custody['counts'],
        'zip_crc': 'PASS', 'all_original_hashes_inside_archive': 'PASS'}
    (ROOT / 'source_archive_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
