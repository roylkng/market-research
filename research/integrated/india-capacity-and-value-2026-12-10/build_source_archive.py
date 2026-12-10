"""Build and validate a source-only ZIP from an explicit originals root."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

HERE = Path(__file__).resolve().parent
FIXED_MEMBER_TIME = (2026, 12, 10, 0, 0, 0)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_relative(value):
    path = PurePosixPath(value)
    if path.is_absolute() or '..' in path.parts or '\\' in value:
        raise ValueError(f'Unsafe relative path: {value}')
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originals-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, default=HERE / 'source-originals.json')
    parser.add_argument('--readme', type=Path, default=HERE / 'SOURCE_ARCHIVE_README.md')
    args = parser.parse_args()
    started = datetime.now(timezone.utc).isoformat()
    root = args.originals_root.resolve()
    output = args.output.resolve()
    receipt_path = output.with_suffix('.receipt.json')
    if output.exists() or receipt_path.exists():
        raise FileExistsError('Source archive or receipt exists. Choose a new destination.')
    if output.is_relative_to(root):
        raise ValueError('Archive output must be outside the originals root')
    manifest_raw = args.manifest.read_bytes()
    readme_raw = args.readme.read_bytes()
    manifest = json.loads(manifest_raw)
    if manifest['schema_version'] != 1:
        raise ValueError('Unsupported manifest schema')
    originals = manifest['originals']
    if len(originals) != manifest['totals']['original_file_count']:
        raise ValueError('Original count differs from manifest total')
    if sum(row['bytes'] for row in originals) != manifest['totals']['original_bytes']:
        raise ValueError('Original bytes differ from manifest total')
    expected = {
        'README.md': {'bytes': len(readme_raw), 'sha256': sha(readme_raw)},
        'source-originals.json': {'bytes': len(manifest_raw), 'sha256': sha(manifest_raw)},
    }
    seen_paths = set()
    for row in originals:
        relative = safe_relative(row['path'])
        member = safe_relative(row['archive_member']).as_posix()
        if member != 'originals/' + relative.as_posix():
            raise ValueError(f'Archive member does not match path: {member}')
        if relative.as_posix() in seen_paths or member in expected:
            raise ValueError(f'Duplicate source path or archive member: {member}')
        seen_paths.add(relative.as_posix())
        path = root / relative
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError(f'Unsafe source location: {path}')
        raw = path.read_bytes()
        if len(raw) != row['bytes'] or sha(raw) != row['sha256']:
            raise ValueError(f'Original bytes differ from manifest: {path}')
        expected[member] = {'bytes': row['bytes'], 'sha256': row['sha256']}
    known_derivatives = {row['path'] for row in manifest['excluded_derivatives']}
    unexpected = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()} - seen_paths - known_derivatives
    if unexpected:
        raise ValueError(f'Uninventoried files under originals root: {sorted(unexpected)}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, mode='x', compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        def put(name, raw):
            info = zipfile.ZipInfo(name, date_time=FIXED_MEMBER_TIME)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        put('README.md', readme_raw)
        put('source-originals.json', manifest_raw)
        for row in sorted(originals, key=lambda item: item['path']):
            put(row['archive_member'], (root / row['path']).read_bytes())
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError('ZIP member set differs from expected source-only contents')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC validation failed')
        total_uncompressed = 0
        for name, pin in expected.items():
            raw = archive.read(name)
            if len(raw) != pin['bytes'] or sha(raw) != pin['sha256']:
                raise ValueError(f'ZIP member differs from expected bytes: {name}')
            total_uncompressed += len(raw)
    archive_raw = output.read_bytes()
    receipt = {
        'status': 'PASS_SOURCE_CUSTODY_ONLY',
        'started_at_utc': started,
        'finished_at_utc': datetime.now(timezone.utc).isoformat(),
        'runtime': sys.version,
        'interpreter': sys.executable,
        'builder_sha256': sha(Path(__file__).read_bytes()),
        'archive_name': output.name,
        'archive_bytes': len(archive_raw),
        'archive_sha256': sha(archive_raw),
        'original_file_count': len(originals),
        'original_bytes': manifest['totals']['original_bytes'],
        'metadata_file_count': 2,
        'member_count': len(expected),
        'total_uncompressed_bytes': total_uncompressed,
        'metadata': {name: expected[name] for name in ('README.md', 'source-originals.json')},
        'validation': 'Exact member set, every member byte count and SHA-256, and ZIP CRCs passed. All originals matched the manifest before archive creation.',
        'numerical_research_outputs': 0,
        'new_market_observations': 0,
    }
    with receipt_path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'archive': str(output), 'receipt': str(receipt_path), **receipt}, indent=2))


if __name__ == '__main__':
    main()
