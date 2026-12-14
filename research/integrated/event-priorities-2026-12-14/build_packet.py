"""Rebuild source-bound manifests without changing original review clocks."""
import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path

from marketlab.intelligence_review_coverage import build_review_coverage

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
BASELINE = REPO / 'research/integrated/market-transitions-2026-12-14/watchlist/announcements-2026-12-14.json'


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def reference(path):
    return {'path': str(path.relative_to(REPO)),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def manifest(path, feed, records, recorded):
    feed_ref = reference(feed)
    feed_ref['receipt'] = reference(feed.with_name(feed.name + '.acquisition.json'))
    proposals = []
    for folder, row in records:
        original = reference(folder / row['original_path'])
        assert original['sha256'] == row['original_sha256']
        original.update(captured_at_utc=row['captured_at_utc'],
                        receipt=reference(folder / row['original_receipt_path']))
        review = reference(folder / row['report_path'])
        review['recorded_at_utc'] = row['reviewed_at_utc']
        proposals.append({'seq_id': row['seq_id'], 'symbol': row['symbol'],
            'isin': row['feed_isin'], 'url': row['original_url'],
            'row_sha256': row['raw_row_sha256'], 'status': 'ASSISTED_ORIGINAL_REVIEW',
            'reviewer': row.get('reviewer', folder.name + '_original_document_review'),
            'original': original, 'review': review,
            'research_effect': row['change'],
            'next_observation': ' '.join(row['next_observables']),
            'identity_note': row['identity_note']})
    write(path, {'schema': 'assisted-announcement-review-manifest-v1',
        'recorded_at_utc': recorded, 'feed': feed_ref, 'reviews': proposals})


def main():
    clock = ROOT / 'packet-finalized-clock.json'
    if not clock.exists():
        write(clock, {'recorded_at_utc': datetime.now(UTC).isoformat()})
    recorded = json.loads(clock.read_text())['recorded_at_utc']
    groups, combined = {}, []
    for name in ('growth_events', 'risk_capital_events', 'late_events'):
        folder = ROOT / name
        document = json.loads((folder / 'reviews.json').read_text())
        groups[name] = [(folder, row) for row in document['records']]
        for row in document['records']:
            combined.append({**row, 'packet_group': name,
                'review_reference': reference(folder / row['report_path']),
                'original_reference': reference(folder / row['original_path'])})
    assert len(combined) == 33
    assert len({r['seq_id'] for r in combined}) == 33
    manifest(ROOT / 'event_review_manifest.json', BASELINE,
             groups['growth_events'] + groups['risk_capital_events'], recorded)
    manifest(ROOT / 'late_events/event_review_manifest.json',
             ROOT / 'fresh_snapshot/announcements-2026-12-14-late.json',
             groups['late_events'], recorded)
    write(ROOT / 'event_register.json', {
        'schema': 'assisted-event-research-register-v1', 'recorded_at_utc': recorded,
        'new_original_reviews': len(combined), 'records': combined,
        'selection': 'Purposeful growth, capital, risk and later-response review. Not random or full-market selection.',
        'rows_are_not_independent_economic_events': True,
        'independent_return_trials_added': 0, 'validated_predictive_edge': False})
    coverage = build_review_coverage(REPO, date(2026, 12, 14))
    write(ROOT / 'coverage_snapshot.json', coverage)
    for row in coverage['manifests']:
        if row['status'] != 'LOADED':
            raise ValueError(row)
    assert coverage['latest_response_lineage']['counts']['received_rows'] == 348
    assert coverage['latest_response_lineage']['counts']['rows_with_source_bound_review'] == 52
    assert coverage['latest_response_lineage']['counts']['unreviewed_original_url_present'] == 237
    assert coverage['latest_response_lineage']['counts']['original_url_missing'] == 59
    print(json.dumps({'manifests': coverage['manifest_count'],
        'snapshots': coverage['snapshot_count'],
        'latest_counts': coverage['latest_response_lineage']['counts']}))


if __name__ == '__main__':
    main()
