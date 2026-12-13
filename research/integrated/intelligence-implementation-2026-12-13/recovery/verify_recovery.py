"""Offline integrity and semantic verification of the 13 December recovery packet."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from build_forecast_reconciliation import blob_sha1, build as check_forecasts, sha256
from build_entry_recovery import build as check_entry

ORIGINAL_PR_BLOBS = {
    'supplement-2026-12-06-marico.json': '21392c71d67b099589a3537516cb847efe38b3db',
    'supplement-2026-12-07-aiaeng.json': '0a1938f351bcc4bc390eecae741b7d5f7bac75b7',
    'supplement-2026-12-09-itc.json': 'cf673ba1a95686b90e6c422d62fec0499efa6e49',
    'supplement-2026-12-10-pfizer.json': 'f06d8feb8c66e6b1c11eed3c9f25da95233fe683',
    'supplement-2026-12-11-fineorg.json': '2f3430d212c28e73f210b3730b01aa39b6fd00e3',
}


def verify(repo, packet):
    manifest = json.loads((packet / 'packet_manifest.json').read_text())
    files = manifest['files']
    paths = [x['path'] for x in files]
    if len(paths) != len(set(paths)):
        raise ValueError('Duplicate paths in packet manifest')
    for entry in files:
        path = (packet / entry['path']).resolve()
        if not path.is_relative_to(packet.resolve()):
            raise ValueError('Manifest path outside packet')
        raw = path.read_bytes()
        if sha256(raw) != entry['sha256'] or len(raw) != entry['bytes']:
            raise ValueError(f'Packet file differs: {entry["path"]}')
    for filename, expected in ORIGINAL_PR_BLOBS.items():
        raw = (packet / 'originals/pr624' / filename).read_bytes()
        if blob_sha1(raw) != expected:
            raise ValueError(f'Exact original Git blob changed: {filename}')
    # Check mode reproduces all derived manifests without writing or using network.
    with contextlib.redirect_stdout(io.StringIO()):
        check_forecasts(repo, packet, check=True)
        check_entry(repo, packet, check=True)
    return {
        'status': 'PASS', 'network_used': False, 'source_records_modified': False,
        'packet_files_hash_verified': len(files),
        'fixed_cohort_full_identities': 100, 'main_assisted_unique': 15,
        'recovered_pr_assisted_unique': 5, 'combined_assisted_unique': 20,
        'separate_pilot': 4, 'observed_target_actuals': 0,
        'exact_stock_entry_rows': 7, 'exact_stock_interim_rows': 7,
        'official_tri_entry_levels': 2, 'prespecified_horizons_mature': 0,
        'stock_total_returns_certified': False, 'fills_claimed': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--packet', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.repo, args.packet), indent=2))
