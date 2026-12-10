"""Portable replay adapter for the immutable Pricol independent review.

Only the raw-source custody block and its reported count are adapted. All
financial calculations and assertions execute directly from pinned review.py.
This adapter does not overwrite or revise the original execution receipt.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PINNED_REVIEW_SHA256 = '710326a3ff1a3b39109522e142d88d06681c2e983874d89d7319b87a5aa7eee9'
OLD_CUSTODY = """    original_manifest = json.loads((AUTHOR / 'source-manifest.json').read_text())
    for source in original_manifest['sources']:
        path = ROOT / source['original_path']
        assert sha(path) == source['sha256'], source['id']
        assert path.stat().st_size == source['bytes']
"""
NEW_CUSTODY = """    original_manifest = json.loads((AUTHOR / 'source-manifest.json').read_text())
    original_sources_hash_checked = 0
    if CHECK_ORIGINALS:
        prefix = 'work/india-capacity-value/originals/'
        for source in original_manifest['sources']:
            assert source['original_path'].startswith(prefix), source['id']
            path = ORIGINALS_ROOT / source['original_path'][len(prefix):]
            assert sha(path) == source['sha256'], source['id']
            assert path.stat().st_size == source['bytes']
            original_sources_hash_checked += 1
"""
OLD_COUNT = "'original_sources_hash_checked': len(original_manifest['sources'])"
NEW_COUNT = "'original_sources_hash_checked': original_sources_hash_checked"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    custody = parser.add_mutually_exclusive_group()
    custody.add_argument('--skip-originals', action='store_true', help='Default: run numerical review without claiming raw-source custody.')
    custody.add_argument('--check-originals', action='store_true', help='Also rehash each source under --originals-root.')
    parser.add_argument('--originals-root', type=Path)
    parser.add_argument('--repo-root', type=Path, help='Repository or equivalent temporary root containing the pinned author files.')
    parser.add_argument('--output', type=Path, required=True, help='New temporary JSON output. Existing files are never overwritten.')
    args = parser.parse_args()
    if sys.version_info[:3] != (3, 12, 14):
        parser.error('CPython 3.12.14 is required')
    if args.check_originals and args.originals_root is None:
        parser.error('--check-originals requires --originals-root')
    if not args.check_originals and args.originals_root is not None:
        parser.error('--originals-root requires --check-originals')
    if args.output.exists():
        raise FileExistsError(args.output)
    here = Path(__file__).resolve().parent
    original = here / 'review.py'
    raw = original.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINNED_REVIEW_SHA256:
        raise ValueError('Frozen reviewer code hash changed')
    source = raw.decode('utf-8')
    if source.count(OLD_CUSTODY) != 1 or source.count(OLD_COUNT) != 1:
        raise ValueError('Expected exact custody adapter boundaries are absent')
    source = source.replace(OLD_CUSTODY, NEW_CUSTODY, 1).replace(OLD_COUNT, NEW_COUNT, 1)
    namespace = {'__name__': 'pricol_portable_replay', '__file__': str(original)}
    exec(compile(source, str(original), 'exec'), namespace)
    root = args.repo_root.resolve() if args.repo_root else here.parents[4]
    namespace['ROOT'] = root
    namespace['AUTHOR'] = root / 'research/integrated/india-capacity-and-value-2026-12-10/pricol'
    namespace['CHECK_ORIGINALS'] = args.check_originals
    namespace['ORIGINALS_ROOT'] = args.originals_root.resolve() if args.check_originals else None
    answer = namespace['check']()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(answer, indent=2) + '\n')
    print(json.dumps({'status': answer['status'], 'original_sources_hash_checked': answer['original_sources_hash_checked'], 'output': str(args.output)}, indent=2))


if __name__ == '__main__':
    main()
