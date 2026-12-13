"""Audit the retained scorecard only. No network, prices, or repository writes."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'India_Company_Performance_Scorecard_2026-12-11.csv'
MATCHED = 'REFERENCE_PRICE_FOLLOWTHROUGH_AVAILABLE'
NUMERIC = {
    'reference_price', 'endpoint_price', 'price_change_pct',
    'benchmark_price_change_pct', 'excess_pp', 'raw_quote_change_pct',
    'cash_held_change_pct', 'benchmark_tri_pct', 'cash_held_minus_tri_pp',
    'drawdown_pct', 'official_close_alternative_pct',
    'official_close_alternative_excess_pp', 'proxy_price_change_pct', 'proxy_excess_pp',
}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def shown(value):
    return 'Missing' if value is None else str(value).replace('|', '\\|').replace('\n', ' ')


def percent(value):
    return 'Missing' if value is None else f'{value:+.2f}%'


def main():
    raw_bytes = SOURCE.read_bytes()
    receipt = json.loads((ROOT / 'materialization-receipt.json').read_text())
    digest = hashlib.sha256(raw_bytes).hexdigest()
    assert digest == receipt['sha256']
    with SOURCE.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        originals, records = [], []
        last_line = 1
        for raw in reader:
            originals.append(raw)
            row = dict(raw)
            for name in NUMERIC:
                row[name] = float(raw[name]) if raw[name] else None
            row['sessions'] = int(raw['sessions']) if raw['sessions'] else None
            row['positive_stance_active_at_proxy'] = {'True': True, 'False': False, '': None}[raw['positive_stance_active_at_proxy']]
            row['csv_line_start'] = last_line + 1
            row['csv_line_end'] = reader.line_num
            row['source_locator'] = {'path': str(SOURCE), 'csv_row': last_line + 1, 'id': row['id']}
            last_line = reader.line_num
            records.append(row)
    assert len(records) == len({r['id'] for r in records}) == 128
    symbols = {r['symbol'] for r in records}
    matched = [r for r in records if r['status'] == MATCHED]
    unmatched = [r for r in records if r['status'] != MATCHED]
    positives = [r for r in records if r['episode'] == 'first_positive']
    revisions = [r for r in records if r['episode'] == 'later_revision']
    firsts = [r for r in records if r['episode'] == 'first_assessment']
    checks = Counter()
    for raw in originals:
        if raw['reference_price'] and raw['endpoint_price']:
            change = (Decimal(raw['endpoint_price']) / Decimal(raw['reference_price']) - 1) * 100
            for name in ('price_change_pct', 'raw_quote_change_pct'):
                if raw[name]:
                    assert abs(Decimal(raw[name]) - change) <= Decimal('0.0000006'), (raw['id'], name)
                    checks[name] += 1
        for a, b, c in [('price_change_pct', 'benchmark_price_change_pct', 'excess_pp'),
                         ('cash_held_change_pct', 'benchmark_tri_pct', 'cash_held_minus_tri_pp')]:
            if raw[a] and raw[b] and raw[c]:
                assert abs(Decimal(raw[a]) - Decimal(raw[b]) - Decimal(raw[c])) <= Decimal('0.0000011'), (raw['id'], c)
                checks[c] += 1
    episode_breakdown = []
    for episode in ('first_assessment', 'first_positive', 'later_revision', 'earlier_development'):
        selected = [r for r in records if r['episode'] == episode]
        episode_breakdown.append({'episode': episode, 'rows': len(selected), 'unique_symbols': len({r['symbol'] for r in selected}), 'record_ids': [r['id'] for r in selected]})
    scope_breakdown = []
    for scope in sorted({r['scope'] for r in records}):
        selected = [r for r in records if r['scope'] == scope]
        scope_breakdown.append({'scope': scope, 'rows': len(selected), 'unique_symbols': len({r['symbol'] for r in selected}), 'episodes': dict(Counter(r['episode'] for r in selected)), 'record_ids': [r['id'] for r in selected]})
    scopes_by_symbol = defaultdict(set)
    for row in records:
        scopes_by_symbol[row['symbol']].add(row['scope'])
    before_decision = [r for r in records if r['reference_date'] and r['reference_date'] < r['decision_date']]
    before_recorded = [r for r in records if r['reference_date'] and r['reference_date'] < datetime.fromisoformat(r['first_recorded_utc']).astimezone(ZoneInfo('Asia/Kolkata')).date().isoformat()]
    proxy_after_recorded = [r for r in records if r['proxy_date'] and r['proxy_date'] > datetime.fromisoformat(r['first_recorded_utc']).astimezone(ZoneInfo('Asia/Kolkata')).date().isoformat()]
    status_counts = dict(Counter(r['status'] for r in records))
    columns_nonempty = {name: sum(raw[name] != '' for raw in originals) for name in columns}
    report_handoffs = []
    for filename, line_number in [('Investment_Research_2026-12-13_Capacity_and_Cash.md', 43),
                                  ('Investment_Research_2026-12-13_Consumables_and_Special_Situations.md', 91)]:
        report_path = ROOT.parent / 'earlier_reports' / filename
        report_bytes = report_path.read_bytes()
        report_handoffs.append({'path': str(report_path), 'sha256': hashlib.sha256(report_bytes).hexdigest(),
                                'section': 'Handoff' if line_number == 43 else 'Evidence limits / handoff',
                                'line': line_number, 'exact_line': report_bytes.decode().splitlines()[line_number - 1],
                                'names_exact_scorecard_file_or_id': False})
    result = {
        'schema_version': 1,
        'audit_date_ist': '2026-12-14',
        'audit_kind': 'BOUNDED_IMPORTED_SCORECARD_AUDIT',
        'source': {**receipt, 'original_bytes_unchanged': True, 'encoding': 'UTF-8 with BOM', 'csv_header_row': 1, 'physical_record_rows': [2, last_line]},
        'source_status': 'IMPORTED_PRIOR_RESEARCH_NOT_FRESH_PRIMARY_VERIFICATION',
        'scope': {
            'read': 'The identified retained CSV, its materialization receipt and the handoff sections in the two already retained 13 December reports.',
            'not_performed': ['Fresh price acquisition', 'Original issuer or exchange source retrieval', 'Independent historical recommendation eligibility adjudication', 'Portfolio reconstruction', 'New company recommendations'],
            'verdict': 'Useful for accountability and timing discipline. This exact file supports 92 unique symbols and 128 episodes, not a validated investment track record. A different earlier 98-symbol universe remains unreconciled.',
        },
        'summary': {
            'unique_symbols': len(symbols), 'episode_rows': len(records),
            'first_assessment_rows': len(firsts), 'first_assessment_unique_symbols': len({r['symbol'] for r in firsts}),
            'first_positive_rows': len(positives), 'later_revision_rows': len(revisions), 'separate_development_rows': 1,
            'endpoint_date': '2026-12-10', 'endpoint_rows': len(records), 'filename_date': '2026-12-11',
            'matched_reference_rows': len(matched), 'symbols_with_matched_reference': len({r['symbol'] for r in matched}),
            'unmatched_or_no_forward_session_rows': len(unmatched),
            'no_subsequent_completed_session_rows': status_counts['NO_SUBSEQUENT_COMPLETED_SESSION'],
            'other_unmatched_rows': len(unmatched) - status_counts['NO_SUBSEQUENT_COMPLETED_SESSION'],
            'symbols_without_matched_reference': len(symbols - {r['symbol'] for r in matched}),
            'raw_quote_change_rows': columns_nonempty['raw_quote_change_pct'],
            'matched_reference_session_range': [min(r['sessions'] for r in matched), max(r['sessions'] for r in matched)],
            'reference_before_decision_date_rows': len(before_decision),
            'reference_before_first_recorded_ist_date_rows': len(before_recorded),
            'first_positive_with_proxy_result_rows': sum(r['proxy_price_change_pct'] is not None for r in positives),
            'first_positive_active_at_proxy_rows': sum(r['positive_stance_active_at_proxy'] is True for r in positives),
            'first_positive_inactive_at_proxy_rows': sum(r['positive_stance_active_at_proxy'] is False for r in positives),
            'first_positive_no_proxy_result_rows': sum(r['proxy_price_change_pct'] is None for r in positives),
        },
        'columns': columns,
        'earlier_98_reference_reconciliation': {
            'status': 'UNRESOLVED_UNIVERSE_IDENTITY',
            'evidence': report_handoffs,
            'finding': 'Capacity and Cash line 43 says to preserve a prior 98-symbol scorecard, but supplies no filename, ID or link identifying it. Consumables and Special Situations line 91 says the historical scorecard remains unchanged, without a 98-symbol claim or an exact file reference. Neither establishes whether the intended universe is this retrieved CSV or another universe. The 92-symbol count applies only to the retrieved bytes.',
            'not_established': 'This audit does not prove every earlier 98-symbol claim was wrong or that six securities were dropped from one consistent universe.',
        },
        'nonempty_by_column': columns_nonempty,
        'episode_breakdown': episode_breakdown,
        'scope_breakdown': scope_breakdown,
        'action_groups_all_rows': dict(Counter(r['action_group'] for r in records)),
        'action_groups_first_assessments': dict(Counter(r['action_group'] for r in firsts)),
        'status_counts': status_counts,
        'reference_quality_counts': dict(Counter(r['reference_quality'] for r in records)),
        'cross_scope_symbols': {s: sorted(v) for s, v in scopes_by_symbol.items() if len(v) > 1},
        'symbols_without_matched_reference': sorted(symbols - {r['symbol'] for r in matched}),
        'timing': {
            'reference_date_range': [min(r['reference_date'] for r in records if r['reference_date']), max(r['reference_date'] for r in records if r['reference_date'])],
            'first_assessment_reference_date_range': [min(r['reference_date'] for r in firsts if r['reference_date']), max(r['reference_date'] for r in firsts if r['reference_date'])],
            'all_endpoints': dict(Counter(r['endpoint'] for r in records)),
            'reference_before_decision_record_ids': [r['id'] for r in before_decision],
            'reference_before_first_recorded_ist_record_ids': [r['id'] for r in before_recorded],
            'proxy_dates_after_first_recorded_ist_date_rows': len(proxy_after_recorded),
            'proxy_date_nonempty_rows': columns_nonempty['proxy_date'],
            'interpretation': 'Reference prices are dated research anchors and may be valid for valuation. Dates before recording limit trading-performance interpretation but are not automatically research errors. They cannot represent post-recording executed fills. All recorded proxy dates are later IST calendar dates, but the CSV omits proxy entry prices and an independently verifiable execution rule.',
            'example_record_id': 'POSITIVE-HDFCBANK-2026-11-25',
        },
        'first_positive': {
            'interpretation': 'This is the CSV episode label, not an independent assertion that purchase conditions were satisfied. Nine imported active-at-proxy flags do not establish nine unconditional buys or continuous holding eligibility.',
            'record_ids': [r['id'] for r in positives],
            'active_at_proxy_record_ids': [r['id'] for r in positives if r['positive_stance_active_at_proxy'] is True],
            'inactive_at_proxy_record_ids': [r['id'] for r in positives if r['positive_stance_active_at_proxy'] is False],
            'no_proxy_result_record_ids': [r['id'] for r in positives if r['proxy_price_change_pct'] is None],
            'notable_revision_links': [
                {'symbol': 'CAMS', 'first_positive_id': 'POSITIVE-CAMS-2026-11-21', 'revision_id': 'LATER_REVISION-CAMS-2026-11-29-19', 'effect': 'Later PASS. An active flag at the first proxy does not specify an exit rule or continued eligibility.'},
                {'symbol': 'HDFCBANK', 'first_positive_id': 'POSITIVE-HDFCBANK-2026-11-25', 'revision_id': 'LATER_REVISION-HDFCBANK-2026-11-29-17', 'effect': 'Later WATCH. The imported endpoint change is not a dynamically managed portfolio outcome.'},
                {'symbol': 'CONTROLPR', 'first_positive_id': 'POSITIVE-CONTROLPR-2026-11-30', 'revision_id': 'LATER_REVISION-CONTROLPR-2026-11-30-24', 'effect': 'Conditional status withdrawn before next regular session. Exclude from an active-at-proxy denominator.'},
            ],
        },
        'revisions': {'rows': len(revisions), 'unique_symbols': len({r['symbol'] for r in revisions}), 'record_ids': [r['id'] for r in revisions], 'interpretation': 'Keep these 24 episodes as revisions to research, not 24 additional independent companies or purchases. Some are price refreshes or conditional-status retention.'},
        'excluded_or_immature_record_ids': [r['id'] for r in unmatched],
        'arithmetic_validation': {'status': 'PASS', 'checks': dict(checks), 'price_tolerance_percentage_points': 0.0000006, 'difference_tolerance_percentage_points': 0.0000011, 'interpretation': 'Internal numerical consistency only. This does not independently authenticate source prices, benchmark identity, cash distributions or corporate actions.', 'not_reproducible_from_csv_alone': ['Proxy returns: missing proxy entry price', 'Official-close alternatives: missing corresponding alternative entry price', 'Drawdowns: missing full path', 'Cash-held return certification: missing distribution and corporate-action ledger', 'Benchmark provenance: no explicit index identity or benchmark source series in this CSV']},
        'measurement_gaps': [
            {'gap': 'Scope and denominator', 'observed': 'Mixed main history, open-PR supplement, separate development, repeated symbols and revisions.', 'repair': 'Retain scope and episode IDs. Show unique securities separately from repeated decision events. Freeze an eligible-call denominator before observing subsequent outcomes.'},
            {'gap': 'Timing and conditional eligibility', 'observed': '83 reference anchors predate recording in IST. Eleven first-positive labels include watches, later changes and one pre-proxy withdrawal.', 'repair': 'Preserve original timestamps and conditions. Predeclare the next observable entry convention and resolve conditions using only information available then. Preserve revisions without overwriting the original call.'},
            {'gap': 'Missing and immature outcomes', 'observed': '17 episodes have no matched result, including 7 with no subsequent completed session. Matched windows range from 1 to 21 sessions.', 'repair': 'Keep missing outcomes explicit. Compare predefined common horizons only as they mature. Do not substitute 0% or pool varying windows.'},
            {'gap': 'Price and total-return provenance', 'observed': 'CSV source URLs and labels exist, but original source hashes, security identifiers, full paths and cash-distribution evidence are absent.', 'repair': 'Retain source bytes and hashes, explicit security/exchange identity, benchmark series, corporate actions and cash distributions alongside reproducible prices.'},
            {'gap': 'Portfolio and causal attribution', 'observed': 'No weights, costs, actual fills, exit rules, risk adjustment or counterfactual design. Multiple episodes overlap the same security.', 'repair': 'Keep descriptive followthrough separate from an executable strategy. If evaluating selection skill, freeze policy, comparison universe and horizons prospectively.'},
        ],
        'integration_decision': {'include_in_brief': True, 'placement': 'Existing dated-outcomes view, separately from the seven-name 11 December endpoint comparison.', 'headline': '92 symbols / 128 episodes. All broad-scorecard endpoints are 10 December 2026.', 'do_not': ['Combine returns across the broad and seven-name windows', 'Treat all covered companies as buys', 'Treat first-positive flags as unconditional executed orders', 'Display missing returns as zero', 'Use 98 as the denominator for this exact CSV', 'Select only winners', 'Claim fresh prices or established investment skill']},
        'records': records,
    }
    assert set(result['timing']['all_endpoints']) == {'2026-12-10'}
    assert result['summary']['unique_symbols'] == 92
    assert result['summary']['reference_before_first_recorded_ist_date_rows'] == 83
    record_ids = {r['id'] for r in records}
    for pair in result['first_positive']['notable_revision_links']:
        assert pair['first_positive_id'] in record_ids and pair['revision_id'] in record_ids
    write_json(ROOT / 'broader-followthrough-audit.json', result)
    out = [
        '# Broader followthrough audit | 14 December 2026',
        '',
        '**The exact retrieved scorecard contains 92 unique symbols and 128 research episodes. Every endpoint is 10 December 2026. The 11 December filename is not a price endpoint. A separate earlier 98-symbol universe remains unreconciled.**',
        '',
        'This audit uses the imported scorecard and the two retained 13 December report handoffs. Prices, original research eligibility and linked source documents were not freshly verified. It belongs in the visual brief as a dated accountability record, kept separate from the seven-name comparison ending 11 December.',
        '',
        '## Exact source',
        '',
        f'- File: `{SOURCE.name}`, physical data rows 2–129, 34 columns.',
        f'- SHA-256: `{digest}`.',
        f'- Size: {len(raw_bytes):,} bytes. Version: {receipt["current_version_number"]}. Exact CSV remains unchanged.',
        f'- Library ID: `{receipt["library_file_id"]}`. Resolved file ID: `{receipt["file_id"]}`.',
        '- All row references below are physical CSV lines, including the header as row 1. There are no multiline data records.',
        '',
        '## Reconcile the earlier 98-symbol description',
        '',
        'Capacity and Cash, Handoff line 43, refers to a prior 98-symbol scorecard but provides no exact filename, ID or link. Consumables and Special Situations, Evidence limits / handoff line 91, says the historical scorecard remains unchanged, without naming a 98-symbol universe or an exact file. Neither identifies whether it means this retrieved CSV or a different universe. The 92-symbol count is specific to these retrieved bytes. It does not prove every earlier 98-symbol description was wrong or that six securities disappeared from one unchanged universe.',
        '',
        '## Denominators and research scope',
        '',
        '| Episode | Rows | Unique symbols within episode |',
        '|---|---:|---:|',
    ]
    out.extend(f'| {r["episode"]} | {r["rows"]} | {r["unique_symbols"]} |' for r in episode_breakdown)
    out += ['', 'The 92 first-assessment rows cover 91 symbols. TDPOWERSYS has one main-history and one supplement assessment. ARVIND is the separate development symbol. Revisions and first-positive events are additional episodes for already covered names.', '', '| Scope | Rows | Unique symbols within scope |', '|---|---:|---:|']
    out.extend(f'| {r["scope"]} | {r["rows"]} | {r["unique_symbols"]} |' for r in scope_breakdown)
    out += ['', 'TDPOWERSYS and JASH occur in both main history and the supplement. Scope-level symbol counts therefore cannot be summed. The 24 revisions cover 18 symbols. Repeated episodes are correlated observations, not independent trials.', '', 'The first-assessment action groups are 59 WATCH_WAIT, 14 PASS, 5 ACTIVE_UNDERWRITING, 5 CONDITIONAL_POLICY_CANDIDATE, 4 SPECIAL_SITUATION_PASS, 2 CONDITIONAL_RESEARCH_CANDIDATE, 2 PRICE_CONDITION_WATCH and 1 ECONOMICS_ONLY_CONDITION. These are 92 assessment rows, not 92 purchases.', '', '## Coverage and timing', '', '| Measure | Exact count |', '|---|---:|', '| Matched-reference followthrough | 111 / 128 episodes |', '| Symbols with at least one matched result | 79 / 92 |', '| Unmatched or no-forward-session episodes | 17 / 128 |', '| Of these, no subsequent completed session | 7 |', '| Other unmatched episodes | 10 |', '| Raw quote changes, including nonmatched references | 120 |', '| Reference dates before declared decision date | 78 |', '| Reference dates before first-recorded IST calendar date | 83 |', '| First-positive events with proxy results | 10 / 11 |', '| First-positive flags active at proxy | 9 / 11 |', '', 'Matched-reference windows span 1–21 completed sessions. All 128 rows end on 2026-12-10. First-assessment reference dates span 2026-11-09 to 2026-12-10. The separate development row has an earlier September anchor. The audit does not average these heterogeneous windows.', '', 'Earlier reference prices can be valid research valuation anchors. The 83 observations are limitations for a post-recording trading-performance claim, not automatically errors in the research.', '', '**Timing example:** HDFCBANK row 79 has decision date 25 November and reference price ₹817.80 dated 23 November. Its reference-to-endpoint change is +4.43%. The imported 26 November proxy change is −0.93%. Both values are dated CSV outputs. The difference shows why an earlier reference-price gain cannot be presented as a post-publication trading result. The CSV does not contain the proxy entry price needed to independently reproduce the proxy calculation.', '', 'All 113 nonempty proxy dates are later than the IST calendar date of first recording. That is a useful timing check, not evidence of an actual fill or a complete execution convention.', '', '## All first-positive episodes', '', '“First positive” is the source episode label. These remain conditional research or watch dispositions. All returns below end on 10 December. The proxy returns are imported, not independently reproduced from a proxy entry price.', '', '| CSV row | Symbol | Decision | Reference date / ₹ | Reference change | Proxy date / change | Active at proxy | Imported latest research status |', '|---:|---|---|---|---:|---|---|---|']
    for row in positives:
        active = 'Missing' if row['positive_stance_active_at_proxy'] is None else ('Yes' if row['positive_stance_active_at_proxy'] else 'No')
        ref = f'{row["reference_date"]} / {row["reference_price"]:,.2f}' if row['reference_price'] is not None else 'Missing'
        proxy = f'{row["proxy_date"] or "Missing"} / {percent(row["proxy_price_change_pct"])}'
        out.append(f'| {row["csv_line_start"]} | {row["symbol"]} | {row["decision_date"]} | {ref} | {percent(row["price_change_pct"])} | {proxy} | {active} | {shown(row["latest_research_status"])} |')
    out += ['', 'CONTROLPR row 82 was withdrawn before the next regular session and has `positive_stance_active_at_proxy=False`. The revision is row 102. It does not belong in an active-at-proxy denominator. Pricol row 88 has no subsequent session, so its result remains missing. CAMS later changed to PASS at row 97 and HDFCBANK to WATCH at row 95. An active flag at the first proxy does not establish continued holding eligibility.', '', 'CMS and R Systems retain explicit watch conditions in their original action labels. None of the nine active-at-proxy flags establishes an unconditional order. There is no combined first-positive return or winner-only sample in this audit.', '', '## All revision episodes', '', '| CSV row | Symbol | Decision date | Original revision action |', '|---:|---|---|---|']
    out.extend(f'| {r["csv_line_start"]} | {r["symbol"]} | {r["decision_date"]} | {shown(r["original_action"])} |' for r in revisions)
    out += ['', 'Exact original actions, current-at-scorecard labels, source URLs, dated references and IDs are retained in the JSON for every episode. Some revisions refresh prices or retain a conditional status. They are not new independent company selections.', '', '## Unmatched and immature episodes', '', '| CSV row | Episode ID | Recorded reason |', '|---:|---|---|']
    out.extend(f'| {r["csv_line_start"]} | {r["id"]} | {r["status"]} |' for r in unmatched)
    out += ['', 'The 13 symbols without any matched result are ' + ', '.join(result['symbols_without_matched_reference']) + '. Missing outcomes are not 0% outcomes.', '', '## What was checked', '', 'Internal arithmetic passes for all 111 reference-price changes, 120 raw quote changes, 111 price-benchmark differences and 111 cash-held-versus-TRI differences, within displayed rounding. These checks reproduce relationships between the numbers already in the CSV. They do not authenticate the underlying data.', '', 'The CSV contains 34 columns covering identity labels, research scope/episode/action, decision and reference dates, reference quality, recording timestamp, endpoint/session counts, several return variants, drawdown, proxy timing/status and three source URL fields. It does not identify the benchmark index by name, carry ISIN/exchange columns, or preserve original source bytes and hashes.', '', 'Cash-held change differs from price change in row 113 (TDPOWERSYS). The CSV has no distribution ledger, adjustment ledger or reinvestment policy, so this does not establish corporate-action-complete total returns. Alternative official-close returns, drawdowns and proxy returns cannot be independently reproduced without the missing alternative prices, full paths and proxy entry prices.', '', '## Incremental improvement this supports', '', '1. Freeze the scope, episode identity and eligibility denominator before subsequent outcomes arrive. Keep watches, conditional candidates, passes, supplements and development observations distinguishable.', '2. Preserve the original action and later revisions. Compare a declared post-recording entry convention only when the original conditions were satisfied. Do not demand certainty about future outcomes.', '3. Keep missing outcomes explicit and evaluate common predeclared horizons as they mature. Do not combine this broad 10 December endpoint with the seven-name 11 December comparison.', '4. Retain source bytes, security identity, benchmark identity and corporate-action evidence with the return inputs. A portfolio claim additionally needs weights, costs, fills and exit rules.', '', '**Brief inclusion:** show 92 symbols / 128 episodes, 111 matched-reference episodes, 17 unmatched or without a forward session, the 10 December endpoint, and all 11 first-positive rows with the withdrawal and revisions visible. This improves accountability without making a fresh-price or selection-skill claim.', '']
    (ROOT / 'broader-followthrough-audit.md').write_text('\n'.join(out), encoding='utf-8')
    print(json.dumps({'audit_json': str(ROOT / 'broader-followthrough-audit.json'), 'audit_markdown': str(ROOT / 'broader-followthrough-audit.md'), 'summary': result['summary'], 'arithmetic_checks': dict(checks)}, indent=2))


if __name__ == '__main__':
    main()
