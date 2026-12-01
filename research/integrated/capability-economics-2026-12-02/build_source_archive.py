#!/usr/bin/env python3
"""Package only hash-verified source originals from the captured manifests.

Run while the source paths in the manifests are available. Failed captures,
web-only readings and the private working extracts are not original sources.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(output):
    groups = []
    manifests = []
    for lane in ('shaily', 'cartrade', 'rategain', 'discovery'):
        path = ROOT/lane/'source-manifest.json'
        manifest = read(path)
        records = manifest.get('sources', manifest.get('captures'))
        assert isinstance(records, list), (lane, list(manifest))
        groups.append((lane, records))
        manifests.append((path, f'manifests/{lane}.json'))
    market = ROOT/'market_reference.json'
    groups.append(('market', read(market)['sources']))
    manifests.append((market, 'manifests/market_reference.json'))
    records, unique, excluded = [], {}, []
    occupied = set()
    for lane, entries in groups:
        for source in entries:
            status = str(source.get('status', '')).upper()
            if any(term in status for term in ('FAILED', 'CHALLENGE', 'WEB_ONLY')):
                excluded.append({'lane': lane, 'id': source.get('id'), 'url': source.get('url'),
                                 'status': source.get('status'), 'reason': 'Not a valid retained source original.'})
                continue
            location = source.get('local_path', source.get('path'))
            assert location and source.get('sha256'), (lane, source)
            path = Path(location)
            digest = sha(path)
            assert digest == source['sha256'], str(path)
            size = path.stat().st_size
            assert size == source.get('bytes', source.get('size', size)), str(path)
            if isinstance(source.get('status'), int):
                assert 200 <= source['status'] < 300, source
            if path.suffix.lower() == '.pdf':
                assert path.read_bytes().startswith(b'%PDF'), str(path)
            if path.suffix.lower() == '.zip':
                with zipfile.ZipFile(path) as z:
                    assert z.testzip() is None, str(path)
            if digest not in unique:
                filename = re.sub(r'[^A-Za-z0-9._-]', '_', path.name)
                archive_path = f'originals/{lane}/{filename}'
                if archive_path in occupied:
                    archive_path = f'originals/{lane}/{digest[:12]}_{filename}'
                occupied.add(archive_path)
                unique[digest] = {'source_path': path, 'archive_path': archive_path, 'bytes': size}
            records.append({'lane': lane, 'id': source.get('id'), 'url': source.get('url'),
                            'source_path': str(path), 'archive_path': unique[digest]['archive_path'],
                            'sha256': digest, 'bytes': size, 'status': source.get('status'),
                            'observed_utc': source.get('observed_utc', source.get('captured_at_utc'))})
    custody = {'assessment_date_ist': '2026-12-02', 'source_record_count': len(records),
               'unique_original_count': len(unique), 'unique_original_bytes': sum(v['bytes'] for v in unique.values()),
               'originals_reverified_sha256': True, 'records': records, 'excluded_inline_records': excluded,
               'limitations': [
                   'Hash verification establishes retained-byte identity, not the truth of source claims.',
                   'Web-only RHI readings and failed challenge responses are separately disclosed in the discovery manifest.',
                   'The archive contains exact valid originals. Working text extractions and rendered review images are excluded.',
                   'Reconstructed Shaily model diagnostics are not source originals and remain in the research repository.',
               ]}
    (ROOT/'custody.json').write_text(json.dumps(custody, ensure_ascii=False, indent=2)+'\n')
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for source in sorted(unique.values(), key=lambda value: value['archive_path']):
            archive.write(source['source_path'], source['archive_path'])
        for path, archive_path in manifests:
            archive.write(path, archive_path)
        archive.write(ROOT/'custody.json', 'custody.json')
        archive.writestr('README.txt', 'Capability economics source archive, assessed 2 December 2026 IST.\n'
                         'Exact originals are mapped by SHA256 in custody.json. Read each source manifest for scope, dates and limitations.\n'
                         'Models, independent reviews and investment conclusions are retained in the corresponding research repository packet.\n')
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        for digest, source in unique.items():
            assert hashlib.sha256(archive.read(source['archive_path'])).hexdigest() == digest
    return {'path': str(output), 'bytes': output.stat().st_size, 'sha256': sha(output),
            'unique_original_count': len(unique), 'source_record_count': len(records)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.output), indent=2))
