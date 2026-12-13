"""Build or check a retrospective evidence companion without changing the old plan.

All inputs are retained bytes. This script never uses the network and never
substitutes a last-trade, settlement or opening price for the official close.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from build_forecast_reconciliation import MAIN_HEAD, put, sha256

COMPARISON = 'research/integrated/convergence-audit-2026-11-27.json'
COMPARISON_SHA = 'c30ab8587962b5756e6605f21367d4632f8828d7af192b6bd2f475675ea693ea'
CALENDAR = 'research/prospective/calendars/FY27-Q2-2026-09-06/NSE-CM-FY27Q2-v1.json'
CALENDAR_SHA = '3a03ab60a4f53acf43d9b582ac3700a30a963f275c3b8660661ae99c7a303ae8'
ENTRY = '2026-11-30'
END = '2026-12-11'
IDENTITIES = {
    'HDFCBANK': 'INE040A01034', 'ICICIBANK': 'INE090A01021',
    'CMSINFO': 'INE925R01014', 'RSYSTEMS': 'INE411H01032',
    'INFY': 'INE009A01021', 'TCS': 'INE467B01029',
    'POWERGRID': 'INE752E01010',
}
STOCK_HASHES = {
    ENTRY: '5f841ea34bd352e8d0f3f8efd58f6c62552de193740e2593cd8cd6a909f07e2c',
    END: '563078caadcc1ac311e12255c3f67e21085b52fa9ffc6c07c1ccf24722a188f4',
}
INDEX_HASHES = {
    ENTRY: 'e3dec2ab67e8a749cdf252d544d9038fb7845f0c88d3c605199b305766d4058a',
    END: '530d2fa97fcc55033382688d1c50aef73bbdb23085c441cadf01d517d95d92b4',
}
INDEX_NAMES = ['Nifty 500', 'Nifty500 Multifactor MQVLv 50']


def load(path):
    return json.loads(path.read_text())


def positive(value):
    answer = float(value)
    if not math.isfinite(answer) or answer <= 0:
        raise ValueError('Nonpositive or nonfinite price/index level')
    return answer


def copy_repo(repo, packet, path, local, expected_sha=None, check=False):
    raw = (repo / path).read_bytes()
    digest = sha256(raw)
    if expected_sha and digest != expected_sha:
        raise ValueError(f'Original source bytes changed: {path}')
    put(packet / local, raw, check)
    return raw, {'path': local, 'sha256': digest,
                 'source_original_path': path, 'repository_head': MAIN_HEAD}


def source_packet(repo, packet, date, check):
    receipt_path = f'research/prospective/h021/daily-prices/{date}-v1.json'
    raw_receipt, retained_receipt = copy_repo(
        repo, packet, receipt_path, f'originals/repository/h021-daily-{date}.json', check=check)
    receipt = json.loads(raw_receipt)
    sources = {}
    for kind, extension, expected in [
        ('stock', 'zip', STOCK_HASHES[date]), ('index', 'csv', INDEX_HASHES[date])
    ]:
        original = receipt[f'{kind}_source']
        if original['sha256'] != expected or original['status'] != 'OK':
            raise ValueError('Unexpected retained source receipt')
        repo_path = f'research/prospective/h021/daily-prices/raw/sha256/{expected}.{extension}'
        local_path = f'originals/market/{date}-{kind}-{expected}.{extension}'
        raw, source = copy_repo(repo, packet, repo_path, local_path, expected, check)
        if len(raw) != original['byte_count']:
            raise ValueError('Retained source byte count mismatch')
        source.update(original_url=original['url'],
                      retained_captured_at_utc=original['captured_at_utc'],
                      retained_capture_receipt=retained_receipt,
                      capture_clock_basis='RETAINED_ORIGINAL_RECEIPT_METADATA',
                      bytes=len(raw))
        sources[kind] = (raw, source)
    return sources


def stock_rows(raw, date):
    z = zipfile.ZipFile(io.BytesIO(raw))
    expected = f'BhavCopy_NSE_CM_0_0_0_{date.replace("-", "")}_F_0000.csv'
    if z.namelist() != [expected]:
        raise ValueError('Unexpected archive member')
    rows = list(csv.DictReader(io.StringIO(z.read(expected).decode('utf-8-sig'))))
    result = {}
    for symbol, isin in IDENTITIES.items():
        matches = [r for r in rows if r['TckrSymb'] == symbol and r['SctySrs'] == 'EQ']
        if len(matches) != 1:
            raise ValueError('Missing or duplicate exact symbol/series row')
        r = matches[0]
        if r['ISIN'] != isin or r['TradDt'] != date or r['BizDt'] != date:
            raise ValueError('Identity or session mismatch')
        if r['Src'] != 'NSE' or r['Sgmt'] != 'CM' or r['FinInstrmTp'] != 'STK':
            raise ValueError('Unexpected security scope')
        positive(r['ClsPric'])
        result[symbol] = r
    return result, expected, len(rows)


def index_rows(raw, date):
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    result = {}
    for name in INDEX_NAMES:
        matches = [r for r in rows if r['Index Name'].strip() == name]
        if len(matches) != 1 or matches[0]['Index Date'] != datetime.fromisoformat(date).strftime('%d-%m-%Y'):
            raise ValueError('Index identity or session mismatch')
        positive(matches[0]['Closing Index Value'])
        result[name] = matches[0]
    return result


def fresh_source(packet, receipt_name):
    receipt_path = f'receipts/{receipt_name}.json'
    receipt = load(packet / receipt_path)
    raw = (packet / receipt['local_path']).read_bytes()
    if sha256(raw) != receipt['sha256'] or len(raw) != receipt['bytes']:
        raise ValueError('Fresh source receipt mismatch')
    if receipt['status'] != 200 or not receipt['captured_at_utc'].startswith('2026-12-13T'):
        raise ValueError('Fresh recovery clock/status mismatch')
    return json.loads(raw), {
        'path': receipt['local_path'], 'sha256': receipt['sha256'],
        'source_url': receipt['source_url'], 'receipt': receipt_path,
        'requested_at_utc': receipt['requested_at_utc'],
        'captured_at_utc': receipt['captured_at_utc'],
        'capture_clock_basis': 'ACTUAL_RETRIEVAL_ON_RECOVERY_DATE',
    }


def build(repo, packet, check=False):
    companion_path = packet / 'seven_name_entry_recovery.json'
    recovered_at = (load(companion_path)['recovered_at_utc'] if companion_path.exists()
                    else datetime.now(timezone.utc).isoformat())
    original_raw, original_source = copy_repo(
        repo, packet, COMPARISON, 'originals/repository/convergence-audit-2026-11-27.json', COMPARISON_SHA, check)
    original = json.loads(original_raw)
    plan = original['future_comparison']
    candidates = plan['candidate_names']
    other = plan['other_reviewed_names']
    if len(candidates) != 4 or len(other) != 3 or set(candidates + other) != set(IDENTITIES):
        raise ValueError('Frozen seven-name denominator changed')
    if plan['entry_marks'] is not None or plan['outcomes'] is not None:
        raise ValueError('Original plan must remain unchanged, including historical nulls')
    cal_raw, calendar_source = copy_repo(
        repo, packet, CALENDAR, 'originals/repository/NSE-CM-FY27Q2-v1.json', CALENDAR_SHA, check)
    calendar = json.loads(cal_raw)
    sessions = [r['session_date'] for r in calendar['sessions'] if r['session_date'] > original['research_date']]
    if min(sessions) != ENTRY:
        raise ValueError('Entry is not the next retained regular session')
    elapsed_sessions = [s for s in sessions if ENTRY < s <= END]
    if len(elapsed_sessions) != 9:
        raise ValueError('Unexpected interim session count')
    market = {date: source_packet(repo, packet, date, check) for date in [ENTRY, END]}
    stocks = {}
    indices = {}
    for date, sources in market.items():
        stocks[date], member, count = stock_rows(sources['stock'][0], date)
        sources['stock'][1].update(zip_member=member, total_archive_rows=count)
        indices[date] = index_rows(sources['index'][0], date)
    rows = []
    for symbol in candidates + other:
        r = stocks[ENTRY][symbol]
        rows.append({'symbol': symbol, 'isin': IDENTITIES[symbol], 'series': 'EQ',
                     'security_scope': 'NSE_CM_EQ_SECURITY', 'currency': 'INR',
                     'price_field': 'ClsPric', 'close_inr': positive(r['ClsPric']),
                     'raw_row': r, 'group': 'candidate' if symbol in candidates else 'other_reviewed'})
    tri = []
    for name, receipt_name in zip(INDEX_NAMES, ['nifty500_tri', 'multifactor_tri']):
        records, source = fresh_source(packet, receipt_name)
        if len(records) != 1 or records[0]['Index Name'] != name or records[0]['Date'] != '30 Nov 2026':
            raise ValueError('TRI identity/date mismatch')
        tri.append({'index_name': name, 'series_kind': 'TOTAL_RETURN_INDEX',
                    'session_date': ENTRY, 'level_field': 'TotalReturnsIndex',
                    'level': positive(records[0]['TotalReturnsIndex']),
                    'raw_row': records[0], 'source': source,
                    'status': 'ENTRY_TRI_LEVEL_RECOVERED_RETROSPECTIVELY'})
    action_records, action_source = fresh_source(packet, 'nse_actions_verified')
    action_matches = [r for r in action_records if r.get('symbol') in IDENTITIES or r.get('isin') in IDENTITIES.values()]
    if len(action_records) != 10 or action_matches:
        raise ValueError('Action response changed, review before recovery import')
    action_check = {
        'status': 'BOUNDED_QUERY_NO_MATCHING_ROWS_RETURNED',
        'query_date_from': ENTRY, 'query_date_to': '2026-12-13',
        'source': action_source, 'returned_rows_all_issuers': len(action_records),
        'matching_symbols_or_isins': 0, 'matching_rows': [],
        'exhaustive_action_clearance': False,
        'interpretation': 'No matching symbol or ISIN rows were returned in this historical NSE query. This does not certify the absence of all corporate actions or establish what was known on the entry date.',
    }
    companion = {
        'schema_version': 'seven-name-entry-evidence-recovery-v1',
        'classification': 'RETROSPECTIVE_SOURCE_JOIN_FOR_FROZEN_SELECTED_COMPARISON',
        'status': 'ENTRY_EVIDENCE_RECOVERED_RETROSPECTIVELY',
        'recovered_at_utc': recovered_at,
        'original_comparison': {'repo_path': COMPARISON, 'sha256': COMPARISON_SHA,
                                'path': original_source['path'], 'entry_rule': plan['entry'],
                                'original_entry_marks': None, 'original_outcomes': None},
        'entry_session': ENTRY, 'price_field': 'ClsPric', 'currency': 'INR',
        'calendar': {'source': calendar_source, 'next_regular_session_after': original['research_date'],
                     'verified_next_regular_session': ENTRY,
                     'unresolved_special_dates': calendar['unresolved_special_dates'],
                     'unresolved_dates_affect_this_entry': False},
        'source': market[ENTRY]['stock'][1], 'rows': rows,
        'source_gap_resolution': 'The exact NSE archive was already retained by H021 on 30 November. The seven-name comparison had not joined that source. This recovery records the later join without backdating its observation.',
        'benchmark_tri_entry_status': 'TWO_REQUIRED_TRI_ENTRY_LEVELS_RECOVERED_RETROSPECTIVELY',
        'benchmark_tri_entries': tri,
        'bounded_corporate_action_query': action_check,
        'stock_close_entry_ready': True, 'total_return_certified': False,
        'prespecified_horizons': [{'sessions': h, 'status': 'NOT_MATURE', 'outcome': None} for h in plan['horizons_sessions']],
        'elapsed_completed_regular_sessions_after_entry_through_20261211': len(elapsed_sessions),
        'interim_price_followthrough': 'seven_name_price_followthrough_2026-12-11.json',
        'assumed_or_executed_fills': False, 'original_plan_modified': False,
        'frozen_experiments_modified': False, 'live_capital_allowed': False,
        'limitations': [
            'Recovery is observed on 13 December, distinct from original retained source capture and historical session dates.',
            'Official final closes are research measurement marks. They do not establish executable fills.',
            'TRI starting levels do not turn stock price-only changes into dividend-inclusive returns.',
            'Comprehensive split, bonus, demerger, dividend, delisting and settlement handling remains required before the original economic-return comparison can be certified.',
            'The seven names are a small selected set. Group differences are descriptive and cannot establish selection skill or alpha.',
        ],
    }
    price_benchmarks = []
    for name in INDEX_NAMES:
        entry_row, end_row = indices[ENTRY][name], indices[END][name]
        start, end = positive(entry_row['Closing Index Value']), positive(end_row['Closing Index Value'])
        price_benchmarks.append({'index_name': name, 'series_kind': 'PRICE_INDEX',
                                 'entry_level': start, 'end_level': end,
                                 'price_change_pct': (end / start - 1) * 100,
                                 'entry_raw_row': entry_row, 'end_raw_row': end_row})
    nifty_change = price_benchmarks[0]['price_change_pct']
    price_rows = []
    for row in rows:
        symbol = row['symbol']
        end_row = stocks[END][symbol]
        end_close = positive(end_row['ClsPric'])
        change = (end_close / row['close_inr'] - 1) * 100
        price_rows.append({'symbol': symbol, 'isin': row['isin'], 'series': 'EQ',
                           'group': row['group'], 'entry_close_inr': row['close_inr'],
                           'end_close_inr': end_close, 'raw_price_change_pct': change,
                           'raw_price_difference_vs_nifty500_price_pp': change - nifty_change,
                           'end_raw_row': end_row, 'economic_return': None,
                           'execution_return': None})
    group_rows = []
    for label, members in [('candidate', candidates), ('other_reviewed', other), ('all_seven', candidates + other)]:
        selected = [r for r in price_rows if r['symbol'] in members]
        mean_change = sum(r['raw_price_change_pct'] for r in selected) / len(selected)
        group_rows.append({'group': label, 'denominator': len(members), 'observed': len(selected),
                           'members': members, 'equal_notional_mean_price_change_pct': mean_change,
                           'difference_vs_nifty500_price_pp': mean_change - nifty_change})
    followthrough = {
        'schema_version': 'selected-seven-price-followthrough-v1',
        'classification': 'RETROSPECTIVELY_ASSEMBLED_INTERIM_RAW_PRICE_DIAGNOSTIC',
        'observed_at_utc': recovered_at, 'entry_session': ENTRY, 'end_session': END,
        'entry_companion': 'seven_name_entry_recovery.json',
        'entry_companion_original_comparison_sha256': COMPARISON_SHA,
        'price_field': 'ClsPric', 'currency': 'INR',
        'return_units': 'PERCENT', 'relative_difference_units': 'PERCENTAGE_POINTS',
        'entry_stock_source': market[ENTRY]['stock'][1], 'end_stock_source': market[END]['stock'][1],
        'entry_price_index_source': market[ENTRY]['index'][1], 'end_price_index_source': market[END]['index'][1],
        'rows': price_rows, 'group_summaries': group_rows, 'price_benchmarks': price_benchmarks,
        'elapsed_completed_regular_sessions_after_entry': len(elapsed_sessions),
        'elapsed_session_dates': elapsed_sessions, 'sessions_including_entry': 1 + len(elapsed_sessions),
        'prespecified_horizon_mature': False, 'prespecified_horizon_outcomes': None,
        'corporate_action_query': action_check, 'stock_dividends_included': False,
        'stock_corporate_actions_exhaustively_resolved': False,
        'benchmark_comparison_kind': 'RAW_STOCK_PRICE_CHANGE_MINUS_PRICE_INDEX_CHANGE',
        'tri_relative_stock_return': None, 'cost_adjusted_return': None,
        'assumed_or_executed_fills': False, 'strategy_or_alpha_claim': False,
        'limitations': companion['limitations'] + [
            'The descriptive interim date is not an additional frozen test horizon.',
            'The four-candidate mean can be dominated by one company. Sector mix and common market exposure are not controlled.',
        ],
    }
    for filename, document in [('seven_name_entry_recovery.json', companion),
                               ('seven_name_price_followthrough_2026-12-11.json', followthrough)]:
        put(packet / filename, (json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode(), check)
    print(json.dumps({'stock_entry_rows': len(rows), 'required_tri_entry_levels': len(tri),
                      'elapsed_sessions_after_entry': len(elapsed_sessions),
                      'price_rows': len(price_rows), 'group_summaries': group_rows}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--packet', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(args.repo, args.packet, args.check)
