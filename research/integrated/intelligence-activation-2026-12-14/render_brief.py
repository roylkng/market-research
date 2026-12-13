"""Render the investment activation receipt and dated evidence as an offline HTML brief.

Runtime health comes exclusively from --receipt. The older --status input is
used only for decision and forecast coverage. No network or repository writes.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
from collections import Counter
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from statistics import fmean
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo


def esc(value):
    return html.escape(str(value), quote=True)


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)


def embedded_json(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
            .replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
            .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029'))


def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f'Nonfinite JSON value: {value}')

    raw = path.read_bytes()
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid), {
        'filename': path.name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def close(actual, expected, label):
    if not finite(actual) or not finite(expected) or not math.isclose(actual, expected, abs_tol=1e-9, rel_tol=1e-11):
        raise ValueError(f'Arithmetic mismatch: {label}')


def pct(value):
    return f'{value:+.2f}%'


def pretty(value):
    return str(value).replace('_', ' ').strip().lower().capitalize()


def status_label(value, fallback='Not supplied'):
    if value is None:
        return fallback
    if isinstance(value, dict):
        return str(value.get('status') or value.get('conclusion') or 'See recorded detail')
    return str(value)


def tone(value):
    upper = str(value).upper()
    if any(word in upper for word in ('FAIL', 'ERROR', 'REJECT')):
        return 'bad'
    if any(word in upper for word in ('PARTIAL', 'PENDING', 'UNKNOWN', 'BLOCK', 'NOT_', 'NOT ', 'PREVIEW')):
        return 'warn'
    if upper in {'SUCCESS', 'PASS', 'PASSED', 'VERIFIED', 'MERGED', 'COMPLETED', 'DEPLOYED'}:
        return 'good'
    return 'neutral'


def badge(value, style=None):
    return f'<span class="badge {esc(style or tone(value))}">{esc(pretty(value))}</span>'


def safe_url(value):
    if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
        return None
    try:
        url = urlsplit(value)
        if url.scheme in {'https', 'http'} and url.hostname and not url.username and not url.password:
            return value
    except ValueError:
        pass
    return None


def link(label, url):
    checked = safe_url(url)
    if checked is None:
        return f'<span class="muted">{esc(label)} · link not available</span>'
    return f'<a href="{esc(checked)}" target="_blank" rel="noopener noreferrer">{esc(label)}<span aria-hidden="true"> ↗</span></a>'


def receipt_links(receipt):
    entries = []
    for field, label in (('pr_url', 'Implementation pull request'), ('run_url', 'Observed workflow run')):
        if receipt.get(field):
            entries.append((label, receipt[field]))
    for entry in receipt.get('links') or []:
        if isinstance(entry, dict):
            url = entry.get('url') or entry.get('href')
            entries.append((entry.get('label') or entry.get('title') or entry.get('name') or 'Receipt source', url))
        elif isinstance(entry, str):
            entries.append(('Receipt source', entry))
    deduped, seen = [], set()
    for label, url in entries:
        key = (str(label), str(url))
        if key not in seen:
            deduped.append(link(label, url))
            seen.add(key)
    return '<div class="links">' + ''.join(deduped) + '</div>' if deduped else '<p class="muted">No external receipt links were supplied.</p>'


def observed_time(value):
    if not value:
        return 'Observation time not supplied'
    try:
        parsed = datetime.fromisoformat(str(value))
        if parsed.tzinfo is None:
            return str(value) + ' · timezone not supplied'
        return parsed.astimezone(ZoneInfo('Asia/Kolkata')).strftime('%d %b %Y, %H:%M IST')
    except ValueError:
        return str(value)


def details(title, value, css=''):
    return f'<details class="detail {esc(css)}"><summary>{esc(title)}</summary><pre>{esc(json_text(value))}</pre></details>'


def source_refs(evidence):
    rows = []
    for entry in evidence:
        location = entry.get('json_pointer') or entry.get('section') or ''
        rows.append(f'<li><code>{esc(entry.get("path", "Source path unavailable"))}</code><span>{esc(location)}</span></li>')
    return '<ul class="source-refs">' + ''.join(rows) + '</ul>'


def runtime_card(title, value, caption):
    if not isinstance(value, dict) or not value:
        return (f'<article class="runtime"><div class="eyebrow">{esc(title)}</div>'
                f'{badge("Pending observation", "warn")}<p class="runtime-empty">Not observed in this receipt.</p>'
                f'<p class="small muted">{esc(caption)}</p></article>')
    scalars = [(k, v) for k, v in value.items() if not isinstance(v, (dict, list))]
    cells = []
    for key, val in scalars[:8]:
        display = 'Not recorded' if val is None else str(val)
        cells.append(f'<div><dt>{esc(pretty(key))}</dt><dd>{esc(display)}</dd></div>')
    state = status_label(value, 'Recorded observations')
    return (f'<article class="runtime"><div class="eyebrow">{esc(title)}</div>{badge(state)}'
            f'<dl class="runtime-values">{"".join(cells)}</dl><p class="small muted">{esc(caption)}</p>'
            f'{details("Exact observations", value)}</article>')


def validate_broader_audit(audit):
    if not isinstance(audit, dict) or audit.get('audit_kind') != 'BOUNDED_IMPORTED_SCORECARD_AUDIT':
        raise ValueError('Expected the bounded imported scorecard audit')
    records = audit['records']
    if len(records) != 128 or len({r['id'] for r in records}) != 128:
        raise ValueError('Broader audit must retain all 128 distinct episode IDs')
    if {r['endpoint'] for r in records} != {'2026-12-10'}:
        raise ValueError('Broader audit endpoint differs from the retained 10 December snapshot')
    if {r['csv_line_start'] for r in records} != set(range(2, 130)):
        raise ValueError('Broader audit CSV row references are incomplete')
    if any(r['csv_line_start'] != r['csv_line_end'] for r in records):
        raise ValueError('Unexpected multiline record in retained broader scorecard')
    firsts = [r for r in records if r['episode'] == 'first_assessment']
    positives = [r for r in records if r['episode'] == 'first_positive']
    revisions = [r for r in records if r['episode'] == 'later_revision']
    matched = [r for r in records if r['status'] == 'REFERENCE_PRICE_FOLLOWTHROUGH_AVAILABLE']
    unmatched = [r for r in records if r['status'] != 'REFERENCE_PRICE_FOLLOWTHROUGH_AVAILABLE']
    def recorded_date(row):
        return datetime.fromisoformat(row['first_recorded_utc']).astimezone(ZoneInfo('Asia/Kolkata')).date().isoformat()
    counts = {
        'unique_symbols': len({r['symbol'] for r in records}), 'episode_rows': len(records),
        'first_assessment_rows': len(firsts), 'first_assessment_unique_symbols': len({r['symbol'] for r in firsts}),
        'first_positive_rows': len(positives), 'later_revision_rows': len(revisions),
        'separate_development_rows': sum(r['episode'] == 'earlier_development' for r in records),
        'matched_reference_rows': len(matched), 'symbols_with_matched_reference': len({r['symbol'] for r in matched}),
        'unmatched_or_no_forward_session_rows': len(unmatched),
        'no_subsequent_completed_session_rows': sum(r['status'] == 'NO_SUBSEQUENT_COMPLETED_SESSION' for r in records),
        'other_unmatched_rows': sum(r['status'] != 'NO_SUBSEQUENT_COMPLETED_SESSION' for r in unmatched),
        'symbols_without_matched_reference': len({r['symbol'] for r in records} - {r['symbol'] for r in matched}),
        'reference_before_first_recorded_ist_date_rows': sum(bool(r['reference_date'] and r['reference_date'] < recorded_date(r)) for r in records),
        'first_positive_with_proxy_result_rows': sum(r['proxy_price_change_pct'] is not None for r in positives),
        'first_positive_active_at_proxy_rows': sum(r['positive_stance_active_at_proxy'] is True for r in positives),
        'first_positive_inactive_at_proxy_rows': sum(r['positive_stance_active_at_proxy'] is False for r in positives),
        'first_positive_no_proxy_result_rows': sum(r['proxy_price_change_pct'] is None for r in positives),
    }
    for key, value in counts.items():
        if audit['summary'].get(key) != value:
            raise ValueError(f'Broader audit denominator differs from records: {key}')
    if (counts['unique_symbols'], len(firsts), len(positives), len(revisions), len(matched)) != (92, 92, 11, 24, 111):
        raise ValueError('Broader audit composition differs from the reviewed snapshot')
    for r in records:
        if r['price_change_pct'] is not None:
            if not finite(r['reference_price']) or r['reference_price'] <= 0 or not finite(r['endpoint_price']):
                raise ValueError('Invalid broader audit price reference')
            change = (r['endpoint_price'] / r['reference_price'] - 1) * 100
            if abs(change - r['price_change_pct']) > 0.0000006:
                raise ValueError(f'Broader reference-price arithmetic mismatch: {r["id"]}')
    if audit['summary'].get('endpoint_date') != '2026-12-10':
        raise ValueError('Broader summary endpoint mismatch')
    if not re.fullmatch(r'[a-f0-9]{64}', audit['source']['sha256']):
        raise ValueError('Broader audit lacks an exact source hash')
    if audit.get('source_status') != 'IMPORTED_PRIOR_RESEARCH_NOT_FRESH_PRIMARY_VERIFICATION':
        raise ValueError('Broader audit source-verification scope changed')
    return {**counts, 'endpoint_date': '2026-12-10', 'source_sha256': audit['source']['sha256'],
            'matched_reference_session_range': [min(r['sessions'] for r in matched), max(r['sessions'] for r in matched)],
            'aggregation': 'NONE. Heterogeneous episode windows remain separate.'}


def validate_quotes(quotes, broader_audit):
    if not isinstance(quotes, dict) or quotes.get('artifact_kind') != 'DATED_OFFICIAL_QUOTE_OBSERVATIONS':
        raise ValueError('Expected dated official quote observations')
    if broader_audit is None:
        raise ValueError('The quote overlay requires the broader audit for original episode identity')
    if quotes.get('quote_date') != '2026-12-11' or quotes.get('quote_count') != 11:
        raise ValueError('Expected eleven retained 11 December quotes')
    source = quotes['source']
    expected_raw = '563078caadcc1ac311e12255c3f67e21085b52fa9ffc6c07c1ccf24722a188f4'
    expected_csv = '256fe67e6bcacef30f2c3c8742519591b7141f785c633ca4b818e87d73d15547'
    if (source.get('raw_sha256'), source.get('csv_sha256')) != (expected_raw, expected_csv):
        raise ValueError('Quote source hashes differ from the retained official bhavcopy')
    if not source.get('captured_at_utc'):
        raise ValueError('Quote source must retain its original capture clock')
    if quotes['prior_scorecard']['sha256'] != broader_audit['source']['sha256']:
        raise ValueError('Quote overlay links to a different prior scorecard')
    prior = {r['id']: r for r in broader_audit['records'] if r['episode'] == 'first_positive'}
    records = quotes['records']
    if len(records) != 11 or {r['prior_record_id'] for r in records} != set(prior):
        raise ValueError('Quote overlay must preserve all eleven first-positive IDs exactly once')
    if len({r['symbol'] for r in records}) != 11 or len({r['quote']['csv_row'] for r in records}) != 11:
        raise ValueError('Quote symbols and official CSV rows must be unique')
    if len({r['quote']['isin'] for r in records}) != 11:
        raise ValueError('Each retained EQ quote must have a distinct ISIN')
    for row in records:
        old, quote = prior[row['prior_record_id']], row['quote']
        if row['symbol'] != old['symbol'] or quote['symbol'] != old['symbol']:
            raise ValueError('Quote symbol does not match its original episode')
        if (quote['trade_date'], quote['business_date'], quote['exchange'], quote['segment'], quote['instrument_type'], quote['series']) != ('2026-12-11', '2026-12-11', 'NSE', 'CM', 'STK', 'EQ'):
            raise ValueError('Quote date or security series differs from retained NSE EQ observation')
        if not re.fullmatch(r'[A-Z0-9]{12}', quote['isin']) or not isinstance(quote['csv_row'], int) or quote['csv_row'] < 2:
            raise ValueError('Quote ISIN or CSV row is invalid')
        if (quote['raw_sha256'], quote['csv_sha256']) != (expected_raw, expected_csv):
            raise ValueError('Quote row source hash mismatch')
        fields = quote['source_row_fields']
        if (fields['TckrSymb'], fields['ISIN'], fields['SctySrs'], fields['TradDt']) != (quote['symbol'], quote['isin'], 'EQ', '2026-12-11'):
            raise ValueError('Quote identity differs from its preserved CSV fields')
        if not finite(quote['close_inr']) or quote['close_inr'] <= 0:
            raise ValueError('Invalid retained closing quote')
        close(quote['close_inr'], float(fields['ClsPric']), quote['symbol'] + ' retained quote')
        if (row['prior_scorecard_status_as_of_endpoint'], row['prior_scorecard_latest_research_status'], row['prior_scorecard_followthrough_status'], row['prior_positive_stance_active_at_proxy']) != ('2026-12-10', old['latest_research_status'], old['status'], old['positive_stance_active_at_proxy']):
            raise ValueError('Quote overlay changed a prior scorecard status')
        if row['prior_scorecard_reference_return_preserved'] != old['price_change_pct'] or row['historical_isin_chain_verified'] is not False:
            raise ValueError('Quote overlay changed a prior result or historical identity claim')
    for key in ('fresh_network_fetch_performed', 'backtested_returns_calculated', 'one_session_return_calculated', 'new_recommendations'):
        if quotes.get(key) is not False:
            raise ValueError('Quote overlay scope changed: ' + key)
    return {'rows': 11, 'quote_date': '2026-12-11', 'prior_status_endpoint': '2026-12-10', 'source_hashes_checked': True}


def validate_inputs(receipt, queue, prices, status, broader_audit=None, quotes=None):
    for name, obj in (('receipt', receipt), ('queue', queue), ('prices', prices), ('status', status)):
        if not isinstance(obj, dict):
            raise TypeError(f'{name} must be a JSON object')
    cms = receipt.get('cms_followthrough')
    if cms is not None:
        if not isinstance(cms, dict) or cms.get('status') != 'REVIEWED_NO_CHANGE':
            raise ValueError('The optional CMS card expects a completed no-change review')
        if (cms.get('reviewed_primary_documents'), cms.get('questions_resolved'), cms.get('decisions_promoted')) != (2, 0, 0):
            raise ValueError('CMS no-change review counts differ from the recorded closure')
        if not isinstance(cms.get('unchanged_gates'), list) or len(cms['unchanged_gates']) != 4:
            raise ValueError('The CMS review must retain all four unchanged gates')
        close(cms['h1_consolidated_cfo_crore'], 177.255, 'CMS retained H1 consolidated CFO')
        close(cms['h1_consolidated_asset_cash_payments_crore'], 149.442, 'CMS retained H1 consolidated asset payments')
        if cms.get('checked_core_figures_unchanged') is not True or cms.get('automated_runtime_unmodified') is not True:
            raise ValueError('CMS review scope changed')
        appended = (receipt.get('decision_and_forecast_coverage') or {}).get('later_append')
        if appended is not None:
            if (appended.get('parsed_new_records'), appended.get('old_snapshot_records'), appended.get('old_named_files'), appended.get('new_full_identity_forecast_links')) != (1, 78, 27, 0):
                raise ValueError('CMS decision append differs from the recorded one-record scope')
            if appended.get('combined_retained_plus_append') != 79 or appended.get('combined_named_files') != 28:
                raise ValueError('CMS append totals do not reconcile with the retained snapshot')
    rows = prices.get('rows', [])
    if len(rows) != 7 or len({r['symbol'] for r in rows}) != 7:
        raise ValueError('The dated comparison must contain exactly seven distinct symbols')
    if Counter(r['group'] for r in rows) != {'candidate': 4, 'other_reviewed': 3}:
        raise ValueError('The original four/three comparison groups changed')
    benchmark = next((r for r in prices['price_benchmarks'] if r['index_name'] == 'Nifty 500'), None)
    if not benchmark or benchmark.get('series_kind') != 'PRICE_INDEX':
        raise ValueError('Nifty 500 price-index comparison is required')
    close(benchmark['price_change_pct'], (benchmark['end_level'] / benchmark['entry_level'] - 1) * 100, 'index change')
    for row in rows:
        if not finite(row['entry_close_inr']) or row['entry_close_inr'] <= 0 or not finite(row['end_close_inr']):
            raise ValueError('Invalid price reference')
        close(row['raw_price_change_pct'], (row['end_close_inr'] / row['entry_close_inr'] - 1) * 100, row['symbol'])
        close(row['raw_price_difference_vs_nifty500_price_pp'], row['raw_price_change_pct'] - benchmark['price_change_pct'], row['symbol'] + ' relative')
    group_means = {}
    for group in prices['group_summaries']:
        members = rows if group['group'] == 'all_seven' else [r for r in rows if r['group'] == group['group']]
        if group['denominator'] != len(members) or group['observed'] != len(members):
            raise ValueError('Comparison group denominator changed')
        if set(group['members']) != {r['symbol'] for r in members}:
            raise ValueError('Comparison group members changed')
        mean = fmean(r['raw_price_change_pct'] for r in members)
        close(mean, group['equal_notional_mean_price_change_pct'], group['group'])
        close(mean - benchmark['price_change_pct'], group['difference_vs_nifty500_price_pp'], group['group'] + ' relative')
        group_means[group['group']] = mean
    if prices['elapsed_completed_regular_sessions_after_entry'] != len(prices['elapsed_session_dates']):
        raise ValueError('Session count does not match supplied session dates')
    if prices['elapsed_completed_regular_sessions_after_entry'] != 9 or prices['prespecified_horizon_mature'] is not False:
        raise ValueError('This brief expects the retained nine-session interim comparison, not mature outcomes')
    if any(prices.get(key) not in (False, None) for key in ('stock_dividends_included', 'stock_corporate_actions_exhaustively_resolved', 'assumed_or_executed_fills', 'strategy_or_alpha_claim', 'cost_adjusted_return', 'tri_relative_stock_return')):
        raise ValueError('Return scope changed. Revisit the brief before treating it as the retained raw-price diagnostic')
    counts, records = status['cases']['counts'], status['cases']['records']
    if counts['parsed_primary_records'] != len(records) or len({r['case_id'] for r in records}) != len(records):
        raise ValueError('Historical decision record count or identity mismatch')
    forecasts = status['forecasts']
    def identity(member):
        return (member.get('isin'), member.get('scope'), member.get('target'), member.get('target_period_end'))
    baseline = {identity(m) for m in forecasts['members'] if m['arm'] == 'FIXED_BASELINE'}
    issued = {identity(m) for m in forecasts['members'] if m.get('issued_numeric_assisted_record') and m.get('in_fixed_baseline')}
    pilot = [m for m in forecasts['members'] if m['arm'] == 'SEPARATE_PILOT']
    if len(baseline) != forecasts['fixed_baseline_count'] or len(issued) != forecasts['unique_issued_assisted_in_fixed_cohort']:
        raise ValueError('Forecast identity counts differ from the supplied summary')
    if not issued.issubset(baseline) or len(pilot) != forecasts['separate_pilot_count']:
        raise ValueError('Forecast cohort or separate-pilot denominator mismatch')
    if (len(records), len(baseline), len(issued), len(pilot)) != (78, 100, 20, 4):
        raise ValueError('Coverage differs from the retained 78-record, 20/100 plus four-pilot snapshot')
    for field in ('runtime_before', 'runtime_recovered', 'runtime_after'):
        if receipt.get(field) is not None and not isinstance(receipt[field], dict):
            raise ValueError(f'{field} must be a dictionary or null')
    deployment = status_label(receipt.get('deployment_status')).upper()
    if deployment in {'SUCCESS', 'DEPLOYED', 'VERIFIED', 'COMPLETED'} and not receipt.get('runtime_after'):
        raise ValueError('A success deployment label requires observed runtime_after data')
    if not queue.get('rows') or queue.get('revision', 1) < 2:
        raise ValueError('Use the queue revision incorporating the two later reports')
    excluded = [r for r in rows if r['group'] == 'candidate' and r['symbol'] != 'RSYSTEMS']
    metrics = {'group_means': group_means, 'benchmark': benchmark,
            'candidate_without_rsystems': fmean(r['raw_price_change_pct'] for r in excluded),
            'candidate_without_rsystems_all_negative': all(r['raw_price_change_pct'] < 0 for r in excluded),
            'baseline_count': len(baseline), 'assisted_count': len(issued), 'pilot_count': len(pilot),
            'decision_count': len(records), 'missing_cutoff': sum(r.get('source_cutoff') is None for r in records),
            'missing_price_date': sum(r.get('price_date') is None for r in records),
            'accepted_forecast_links': sum(r.get('forecast_link_status') == 'ACCEPTED_FULL_IDENTITY' for r in records),
            'issued_symbols': sorted({m['symbol'] for m in forecasts['members'] if m.get('issued_numeric_assisted_record') and m.get('in_fixed_baseline')})}
    if broader_audit is not None:
        metrics['broader_followthrough'] = validate_broader_audit(broader_audit)
    if quotes is not None:
        validate_quotes(quotes, broader_audit)
    return metrics


STYLE = r'''
:root{--ink:#102f39;--muted:#577078;--paper:#f3f5f2;--card:#fff;--line:#d9e2dd;--deep:#103b43;--teal:#087d78;--mint:#d5eee3;--amber:#90520e;--amberbg:#fff0d1;--red:#a9343c;--redbg:#ffeaeb;--blue:#e5eff2;--shadow:0 10px 35px #183b3210}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:#006b69;text-decoration-thickness:1px;text-underline-offset:3px}button,input,select{font:inherit}button,a,input,summary,select{outline-offset:4px}button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible,select:focus-visible{outline:3px solid #eb9d3c}.skip{position:absolute;left:10px;top:-100px;background:white;padding:10px;z-index:9}.skip:focus{top:10px}header{background:var(--deep);color:#f6faf6;padding:42px max(24px,calc((100vw - 1200px)/2)) 36px;position:relative;overflow:hidden}header:after{content:"";position:absolute;width:460px;height:460px;border:1px solid #ffffff18;border-radius:50%;right:-170px;top:-270px;pointer-events:none}.topline{display:flex;justify-content:space-between;gap:20px;align-items:center;flex-wrap:wrap}.folio,.eyebrow{font-size:11px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}.folio{color:#b6d8ca}.date{font-size:12px;color:#d7e5df}.hero-grid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(260px,.7fr);gap:50px;align-items:end;margin-top:22px}h1{font-size:clamp(31px,5vw,54px);letter-spacing:-.045em;line-height:1.07;margin:0;max-width:700px;font-weight:720}header p{color:#ccded6;max-width:640px;margin:17px 0 0}.hero-aside{border-left:2px solid #70c6a4;padding:2px 0 2px 20px;font-size:14px;color:#e2eee8}.hero-aside strong{display:block;color:#9de0bd;font-size:20px;margin-bottom:6px;letter-spacing:-.02em}.preview{padding:12px 24px;background:#ffdc91;color:#653b08;text-align:center;font-size:13px;font-weight:750}.shell{max-width:1248px;margin:0 auto;padding:0 24px 40px}.tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;background:#e4ece6;border:1px solid #d4e0d6;padding:5px;border-radius:14px;margin:25px 0 28px}.tabs button{border:0;background:transparent;color:#49626a;cursor:pointer;border-radius:9px;padding:13px 10px;font-size:13px;font-weight:750;transition:background .15s}.tabs button[aria-selected=true]{background:white;color:var(--ink);box-shadow:0 3px 10px #21443a12}.tabs button span{display:inline-block;margin-right:7px;font-size:10px;color:#698575}.panel[hidden]{display:none}.section-head{display:flex;align-items:end;justify-content:space-between;gap:24px;margin-bottom:22px}.section-head h2{font-size:26px;line-height:1.2;letter-spacing:-.035em;margin:3px 0 8px}.section-head p{max-width:760px;margin:0;color:var(--muted);font-size:14px}h3{font-size:17px;line-height:1.3;margin:0 0 12px}p{margin:0 0 13px}.muted{color:var(--muted)}.small{font-size:12px}.badge{display:inline-block;padding:5px 9px;border-radius:5px;font-size:10px;font-weight:800;letter-spacing:.025em;line-height:1.4;overflow-wrap:anywhere}.good{background:var(--mint);color:#14674b}.warn{background:var(--amberbg);color:var(--amber)}.bad{background:var(--redbg);color:var(--red)}.neutral{background:var(--blue);color:#38606c}.status-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:20px}.status-card,.card{background:var(--card);border:1px solid var(--line);border-radius:13px;padding:24px;box-shadow:var(--shadow)}.status-card .eyebrow{color:#55736b;margin-bottom:13px}.status-card p{font-size:12px;margin-top:12px;color:var(--muted);margin-bottom:0}.callout{display:grid;grid-template-columns:4px 1fr;gap:18px;background:#e5eee7;border:1px solid #ccddd0;padding:20px;border-radius:12px;margin:20px 0}.callout:before{content:"";background:#519275;border-radius:4px}.callout p:last-child{margin-bottom:0}.callout strong{display:block;font-size:14px;margin-bottom:6px}.callout p{font-size:13px;line-height:1.65}.runtime-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.runtime{padding:22px;background:white;border:1px solid var(--line);border-radius:12px;min-width:0}.runtime .eyebrow{color:#668178;margin-bottom:12px}.runtime-empty{font-size:20px;line-height:1.3;letter-spacing:-.02em;margin:22px 0 18px;max-width:240px}.runtime-values{margin:18px 0}.runtime-values div{padding:9px 0;border-bottom:1px solid #edf0eb}.runtime-values dt{font-size:10px;text-transform:uppercase;letter-spacing:.05em;color:#6a7d79}.runtime-values dd{margin:2px 0 0;font-size:13px;font-weight:600;overflow-wrap:anywhere}.two-col{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}.detail{border-top:1px solid var(--line);margin-top:18px;padding-top:14px}.detail summary{cursor:pointer;font-size:12px;font-weight:700}.detail pre{margin:13px 0 0;font-size:11px;padding:14px;background:#f3f5f3;border-radius:6px;max-height:380px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}code{font:11px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere}.commit{background:#eef3ee;border-radius:6px;padding:10px 12px;margin:10px 0;font-size:11px;overflow-wrap:anywhere}.links{display:flex;flex-wrap:wrap;gap:12px 22px;margin-top:16px;font-size:12px;font-weight:650}.workstream-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-bottom:22px}.workstream{background:#e5ece6;border:1px solid #d3ded4;border-radius:10px;padding:15px 16px}.workstream b{display:block;font-size:12px;margin-bottom:5px}.workstream p{font-size:11px;color:#557169;margin:0}.searchbar{display:flex;align-items:end;gap:12px;flex-wrap:wrap;margin:19px 0}.searchbar label{display:block;font-size:11px;font-weight:750;margin-bottom:6px}.searchbox{flex:1;min-width:220px}.searchbar input,.searchbar select{width:100%;background:white;border:1px solid #bfcec4;border-radius:8px;padding:11px 13px;font-size:13px;color:var(--ink)}.searchbar .count{font-size:11px;color:var(--muted);padding-bottom:11px;white-space:nowrap}.queue{display:grid;gap:10px}.queue-item{border:1px solid var(--line);border-radius:11px;background:white;overflow:hidden}.queue-item[hidden]{display:none}.queue-item>summary{list-style:none;display:grid;grid-template-columns:34px 160px 1fr 20px;gap:14px;align-items:center;padding:20px;cursor:pointer}.queue-item>summary::-webkit-details-marker{display:none}.queue-item>summary:after{content:"+";font-size:22px;font-weight:400;color:#6a8578}.queue-item[open]>summary:after{content:"−"}.queue-item[open]>summary{border-bottom:1px solid #e0e8df}.queue-number{font-size:11px;color:#7b9185;border:1px solid #d8e2d7;width:30px;height:30px;display:grid;place-items:center;border-radius:50%}.company b{display:block;font-size:14px;letter-spacing:-.02em}.company small{font-size:10px;color:#758d7d}.question{font-size:12px;color:#466268;line-height:1.6}.queue-body{padding:22px}.queue-body>p{font-size:13px}.split-label{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:#517569;font-weight:800;margin-bottom:8px}.uncertainties{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:18px 0}.uncertainties>div{padding:16px;border-radius:8px;background:#f0f5ef;font-size:12px}.uncertainties>div:nth-child(2){background:#f6f1e6}.decision-change{display:grid;grid-template-columns:1fr 1fr;gap:20px;font-size:12px;margin:18px 0}.source-refs{margin:12px 0 0;padding-left:17px;font-size:11px}.source-refs li{padding:5px 0}.source-refs span{display:block;color:#6b8079}.routes{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:18px}.route{padding:16px;background:#f1f5ef;border:1px solid #dce6d9;border-radius:8px}.route h4{margin:0 0 8px;font-size:12px}.route p{font-size:12px;margin:0}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:20px 0}.stat{background:white;border:1px solid var(--line);border-radius:10px;padding:18px}.stat .value{font-size:28px;font-weight:750;letter-spacing:-.05em;line-height:1.1;margin:6px 0}.stat .label{font-size:11px;color:#6b8078}.positive{color:var(--teal)}.negative{color:var(--red)}.chart{width:100%;height:auto;display:block}.chart-wrap{background:white;border:1px solid var(--line);border-radius:12px;padding:16px 18px 4px}.chart-note{padding:0 10px 12px;font-size:11px;color:var(--muted)}.table-scroll{overflow:auto;max-height:450px}table{width:100%;border-collapse:collapse;text-align:left;font-size:12px}caption{text-align:left;font-size:12px;font-weight:700;margin-bottom:13px}th{font-size:10px;letter-spacing:.04em;text-transform:uppercase;color:#627a70;background:#f0f4ee;position:sticky;top:0;z-index:1}td,th{padding:12px 10px;border-bottom:1px solid #e3e9e0;vertical-align:top}td.right,th.right{text-align:right;font-variant-numeric:tabular-nums}td small{display:block;color:#738578;font-size:10px}.fine{font-size:11px;color:var(--muted);margin:15px 0 0}.cohort{display:grid;grid-template-columns:repeat(20,1fr);gap:5px;margin:22px 0 12px}.cohort i{display:block;aspect-ratio:1;border-radius:3px;background:#e4e9e2}.cohort i.issued{background:#178e78}.coverage-value{font-size:46px;letter-spacing:-.05em;line-height:1;font-weight:750}.coverage-value span{color:#8c9d8e;font-size:23px;font-weight:450}.legend{font-size:11px;color:#5c7669}.limits-list{padding-left:18px;font-size:13px}.limits-list li{margin:10px 0}.history-row[hidden]{display:none}.history td{min-width:100px;max-width:350px;overflow-wrap:anywhere}.history td:last-child{max-width:420px}.input-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px}.input-file{font-size:11px;padding:14px;background:#f0f4ee;border-radius:8px;overflow-wrap:anywhere}.input-file b{display:block;margin-bottom:8px}.status-note{font-size:11px;color:#5c766b;margin-top:12px}.footer{border-top:1px solid #cad8c9;padding-top:18px;margin-top:30px;display:flex;justify-content:space-between;gap:25px;font-size:11px;color:#607566}.noresults{padding:20px;color:#7d6b41;border:1px dashed #ceb985;border-radius:8px;font-size:13px}
@media(max-width:850px){.hero-grid{grid-template-columns:1fr;gap:24px}.hero-aside{max-width:650px}.status-grid,.runtime-grid{grid-template-columns:1fr}.runtime-values{display:grid;grid-template-columns:1fr 1fr;column-gap:15px}.workstream-grid{grid-template-columns:1fr 1fr}.queue-item>summary{grid-template-columns:30px 135px 1fr 12px;gap:10px}.stats{grid-template-columns:1fr 1fr}.two-col{grid-template-columns:1fr}.tabs button{font-size:11px}.tabs button span{display:none}.input-grid{grid-template-columns:1fr}}
@media(max-width:560px){header{padding:28px 20px}.shell{padding:0 15px 25px}.hero-grid{gap:20px}.tabs{gap:2px;padding:3px;border-radius:10px;margin:18px 0}.tabs button{font-size:10px;padding:11px 4px}.section-head h2{font-size:23px}.section-head{display:block}.status-card,.card{padding:19px}.queue-item>summary{grid-template-columns:26px 1fr 15px;padding:16px}.queue-number{width:25px;height:25px}.question{grid-column:2 / 3;grid-row:2}.queue-item>summary:after{grid-column:3;grid-row:1 / 3}.company b{font-size:14px}.uncertainties,.decision-change,.routes{grid-template-columns:1fr}.queue-body{padding:18px}.workstream-grid{grid-template-columns:1fr 1fr;gap:7px}.workstream{padding:12px}.workstream p{font-size:10px}.chart-wrap{padding:12px 6px 3px}.cohort{grid-template-columns:repeat(10,1fr)}.footer{display:block}.footer p{margin-bottom:8px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
@media print{body{background:white}.shell{max-width:none;padding:0}header{padding:24px}.tabs,.searchbar,.preview{display:none}.panel[hidden]{display:block!important}.panel{break-before:page}.panel:first-of-type{break-before:auto}details>summary{display:block}details>summary:after{display:none}.detail:not([open]){display:none}.status-card,.card,.runtime,.queue-item,.stat{box-shadow:none;break-inside:avoid}a{color:inherit}.table-scroll{max-height:none;overflow:visible}.footer{margin-top:15px}}
'''

SCRIPT = r'''
"use strict";
const tabs = [...document.querySelectorAll('[role="tab"]')];
function selectTab(tab, focus = true) {
  for (const candidate of tabs) {
    const selected = candidate === tab;
    candidate.setAttribute('aria-selected', String(selected));
    candidate.tabIndex = selected ? 0 : -1;
    document.getElementById(candidate.getAttribute('aria-controls')).hidden = !selected;
  }
  if (focus) tab.focus();
}
for (const [index, tab] of tabs.entries()) {
  tab.addEventListener('click', () => selectTab(tab, false));
  tab.addEventListener('keydown', event => {
    let next = null;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = tabs.length - 1;
    if (next !== null) { event.preventDefault(); selectTab(tabs[next]); }
  });
}
function queueFilter() {
  const query = document.getElementById('queue-search').value.toLocaleLowerCase().trim();
  const stream = document.getElementById('stream-filter').value;
  let count = 0;
  for (const row of document.querySelectorAll('.queue-item')) {
    const match = (!query || row.dataset.search.includes(query)) && (!stream || row.dataset.streams.split(' ').includes(stream));
    row.hidden = !match;
    if (match) count += 1;
  }
  document.getElementById('queue-count').textContent = `${count} of 5 existing theses`;
  document.getElementById('queue-empty').hidden = count !== 0;
}
document.getElementById('queue-search').addEventListener('input', queueFilter);
document.getElementById('stream-filter').addEventListener('change', queueFilter);
document.getElementById('history-search').addEventListener('input', event => {
  const query = event.target.value.toLocaleLowerCase().trim();
  let count = 0;
  for (const row of document.querySelectorAll('.history-row')) {
    row.hidden = Boolean(query && !row.dataset.search.includes(query));
    if (!row.hidden) count += 1;
  }
  document.getElementById('history-count').textContent = `${count} historical records`;
});
'''


def chart(prices):
    rows = prices['rows']
    bound = math.ceil(max(abs(r['raw_price_change_pct']) for r in rows) / 5) * 5
    zero, scale = 485, 290 / bound
    height = 70 + len(rows) * 47
    parts = [f'<svg class="chart" viewBox="0 0 900 {height}" role="img" aria-labelledby="chart-title chart-desc">',
             '<title id="chart-title">Seven selected companies, dated raw closing-price changes</title>',
             '<desc id="chart-desc">R Systems has the largest increase. The other three original conditional candidates declined. Values are also in the price table below.</desc>']
    for tick in (-bound, -bound / 2, 0, bound / 2, bound):
        x = zero + tick * scale
        parts.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="25" y2="{height-35}" stroke="{"#a7bdb0" if tick == 0 else "#e5ece5"}" stroke-dasharray="{"0" if tick == 0 else "3 4"}"/>')
        parts.append(f'<text x="{x:.2f}" y="{height-12}" text-anchor="middle" font-size="10" fill="#6c8275">{tick:+g}%</text>')
    for i, row in enumerate(rows):
        y = 42 + i * 47
        value = row['raw_price_change_pct']
        width, end = abs(value) * scale, zero + value * scale
        left = min(zero, end)
        color = '#118576' if value >= 0 else '#bc5a61'
        parts.append(f'<text x="15" y="{y}" font-size="12" font-weight="700" fill="#173c40">{esc(row["symbol"])}</text>')
        parts.append(f'<text x="15" y="{y+14}" font-size="9" fill="#789184">{"Conditional candidate" if row["group"] == "candidate" else "Other reviewed"}</text>')
        parts.append(f'<rect x="{left:.3f}" y="{y-11}" width="{width:.3f}" height="23" rx="3" fill="{color}"/>')
        parts.append(f'<text x="850" y="{y+4}" text-anchor="end" font-size="13" font-weight="700" fill="{color}">{pct(value)}</text>')
    parts.append('</svg>')
    return ''.join(parts)


def broader_audit_view(audit, metrics):
    counts = metrics['broader_followthrough']
    records = audit['records']
    positives = [r for r in records if r['episode'] == 'first_positive']
    revisions = [r for r in records if r['episode'] == 'later_revision']
    unmatched = [r for r in records if r['status'] != 'REFERENCE_PRICE_FOLLOWTHROUGH_AVAILABLE']
    positive_rows = []
    for row in positives:
        active = 'Not observed' if row['positive_stance_active_at_proxy'] is None else ('Yes' if row['positive_stance_active_at_proxy'] else 'No: withdrawn')
        reference = 'Missing' if row['reference_price'] is None else f'₹{row["reference_price"]:,.2f}'
        change = 'No forward result' if row['price_change_pct'] is None else pct(row['price_change_pct'])
        proxy = 'No proxy result' if row['proxy_price_change_pct'] is None else pct(row['proxy_price_change_pct'])
        positive_rows.append(f'<tr data-positive-id="{esc(row["id"])}"><td><b>{esc(row["symbol"])}</b><small>CSV row {row["csv_line_start"]}</small></td><td>{esc(row["decision_date"])}</td><td>{esc(row["reference_date"])}<small>{esc(reference)} · {esc(change)}</small></td><td>{esc(row["proxy_date"] or "Not observed")}<small>{esc(proxy)}</small></td><td>{esc(active)}</td><td>{esc(row["latest_research_status"])}<small>Original: {esc(row["original_action"])}</small></td></tr>')
    revision_rows = ''.join(f'<tr data-revision-id="{esc(row["id"])}"><td><b>{esc(row["symbol"])}</b><small>CSV row {row["csv_line_start"]}</small></td><td>{esc(row["decision_date"])}</td><td>{esc(row["original_action"])}</td></tr>' for row in revisions)
    unmatched_rows = ''.join(f'<tr><td>{esc(row["symbol"])}<small>CSV row {row["csv_line_start"]}</small></td><td>{esc(pretty(row["episode"]))}</td><td>{esc(pretty(row["status"]))}</td></tr>' for row in unmatched)
    hdfc = next(r for r in positives if r['symbol'] == 'HDFCBANK')
    source = audit['source']
    return f'''
      <div class="section-head"><div><div class="eyebrow muted">03 / Dated followthrough</div><h2>Broader coverage, explicit denominators.</h2><p>Two retained records with different scopes and endpoints. The broader scorecard ends on <b>10 December 2026</b>. The seven-name comparison below ends on <b>11 December 2026</b>.</p></div>{badge('Imported historical evidence', 'neutral')}</div>
      <article class="card" id="broader-scorecard"><h3>{counts['unique_symbols']} symbols / {counts['episode_rows']} research episodes</h3><p class="small muted">Supported by the exact retrieved CSV. Watches, passes, conditional candidates, revisions and a separate development observation remain distinguishable.</p>
        <div class="stats"><div class="stat"><div class="label">Actual common endpoint</div><div class="value">10 Dec</div><div class="label">2026 · all 128 rows</div></div><div class="stat"><div class="label">Matched-reference episodes</div><div class="value">{counts['matched_reference_rows']}<span class="small"> / 128</span></div><div class="label">{counts['symbols_with_matched_reference']} of 92 symbols</div></div><div class="stat"><div class="label">Unmatched or no forward session</div><div class="value">{counts['unmatched_or_no_forward_session_rows']}</div><div class="label">{counts['other_unmatched_rows']} unmatched + {counts['no_subsequent_completed_session_rows']} with no subsequent session</div></div><div class="stat"><div class="label">First-positive episode flags</div><div class="value">{counts['first_positive_rows']}</div><div class="label">{counts['first_positive_active_at_proxy_rows']} active at proxy · 1 withdrawn · 1 without result</div></div></div>
        <p class="small">92 first-assessment rows cover <b>91 symbols</b>, with TD Power duplicated across history scopes. The separate Arvind development observation brings unique symbols to 92. Eleven first-positive events and 24 later revisions are additional research episodes, not additional independent companies.</p>
        <p class="small muted">The earlier 98-symbol description is unresolved. The 13 December reports do not identify its exact file or universe. This retrieved CSV supports 92, without establishing that every earlier 98-symbol claim was wrong.</p>
        <div class="callout"><div><strong>A valuation reference is not an execution record</strong><p>{counts['reference_before_first_recorded_ist_date_rows']} reference dates precede the IST recording date. Such anchors can be valid for valuation, while limiting post-publication trading-performance claims. Matched windows span {counts['matched_reference_session_range'][0]}–{counts['matched_reference_session_range'][1]} sessions. No returns are pooled across these episodes or with the seven-name comparison.</p><p>HDFC Bank, CSV row {hdfc['csv_line_start']}: decision {esc(hdfc['decision_date'])}, reference {esc(hdfc['reference_date'])}. To the same 10 December endpoint, its reference change is <b>{pct(hdfc['price_change_pct'])}</b>, while its later {esc(hdfc['proxy_date'])} proxy change is <b>{pct(hdfc['proxy_price_change_pct'])}</b>. The proxy entry price is absent, so that proxy result is imported rather than independently reproduced here.</p></div></div>
        <details class="detail"><summary>All 11 first-positive episodes, including withdrawal and missing result</summary><p class="fine">The source's first-positive label remains conditional. Nine active-at-proxy flags do not establish nine unconditional buys or continuous holding eligibility. CAMS later became PASS, HDFC became WATCH, CONTROLPR was withdrawn before the proxy, and Pricol has no forward session. Missing is never rendered as 0%.</p><div class="table-scroll"><table><caption>All first-positive episodes. Every price endpoint is 10 December 2026.</caption><thead><tr><th>Symbol / source row</th><th>Decision date</th><th>Reference / change to endpoint</th><th>Later proxy / imported change</th><th>Active at proxy</th><th>Imported status and original action</th></tr></thead><tbody>{''.join(positive_rows)}</tbody></table></div></details>
        <details class="detail"><summary>All 24 revised episodes, with their original actions</summary><p class="fine">Revisions cover 18 symbols. Retained conditions and price refreshes remain revisions. They do not create independent new selection trials.</p><div class="table-scroll"><table><thead><tr><th>Symbol / source row</th><th>Revision date</th><th>Original revised action</th></tr></thead><tbody>{revision_rows}</tbody></table></div></details>
        <details class="detail"><summary>All 17 unmatched or no-forward-session episodes</summary><div class="table-scroll"><table><thead><tr><th>Symbol / source row</th><th>Episode</th><th>Recorded limitation</th></tr></thead><tbody>{unmatched_rows}</tbody></table></div></details>
        <details class="detail"><summary>Exact scope, source and calculation limits</summary><p class="fine">111 reference changes and 120 raw quote changes reconcile internally, as do both 111-row benchmark differences. This verifies arithmetic on the stored data. It does not authenticate prices, benchmark identity, cash distributions, drawdowns, alternative close values or complete corporate actions. No weights, costs, fills or exit policy are supplied.</p><p class="fine">Source: <code>{esc(source['file_name'])}</code><br>SHA-256: <code>{esc(source['sha256'])}</code></p><pre>{esc(json_text({'episode_breakdown': [{k: r[k] for k in ('episode', 'rows', 'unique_symbols')} for r in audit['episode_breakdown']], 'scope_breakdown': [{k: r[k] for k in ('scope', 'rows', 'unique_symbols')} for r in audit['scope_breakdown']], 'earlier_98_reference': audit['earlier_98_reference_reconciliation'], 'arithmetic': audit['arithmetic_validation']}))}</pre></details>
      </article>
      <div style="height:32px" aria-hidden="true"></div>
    '''


def quote_observations_view(quotes):
    source = quotes['source']
    rows = ''.join(f'<tr data-quote-id="{esc(row["prior_record_id"])}"><td><b>{esc(row["symbol"])}</b><small>Prior decision {esc(row["prior_decision_date"])}</small></td><td class="right">₹{row["quote"]["close_inr"]:,.2f}</td><td><code>{esc(row["quote"]["isin"])}</code><small>{esc(row["quote"]["series"])} · official CSV row {esc(row["quote"]["csv_row"])}</small></td><td>{esc(row["prior_scorecard_latest_research_status"])}</td></tr>' for row in quotes['records'])
    return f'''<article class="card" id="dated-quote-overlay"><div class="eyebrow muted">Eleven later quote observations / 11 December 2026</div><h3>All eleven earlier conditional cases, with their prior status visible.</h3><p class="small">Official NSE EQ closes dated <b>11 December 2026</b>, extracted from retained source bytes. Original source capture: <b>{esc(source['captured_at_utc'])}</b>. No fresh acquisition occurred.</p><div class="table-scroll"><table><caption>Closing quotes only. Prior scorecard statuses remain dated 10 December.</caption><thead><tr><th>Symbol</th><th class="right">11 Dec close</th><th>Quote identity and source row</th><th>Prior scorecard status as of 10 Dec</th></tr></thead><tbody>{rows}</tbody></table></div><p class="fine"><b>Pricol:</b> its no-forward-session label applies to the original 10 December endpoint. The 11 December close is now one later observation. The original missing return remains unchanged. CONTROLPR remains withdrawn in the prior record. Prespecified 20/60/120-session outcomes remain immature.</p><p class="fine">The older scorecard lacks ISIN and exchange fields. These are exact-symbol matches to unique NSE EQ quotes, not certification of the historical security or corporate-action chain. No valuation, return, average or recommendation was updated.</p><details class="detail"><summary>Quote source fingerprints and scope</summary><p class="fine">Raw ZIP SHA-256: <code>{esc(source['raw_sha256'])}</code><br>CSV SHA-256: <code>{esc(source['csv_sha256'])}</code><br>CSV member: <code>{esc(source['csv_member'])}</code></p><pre>{esc(json_text({'identity_limits': quotes['identity_limits'], 'interpretation_limits': quotes['interpretation_limits']}))}</pre></details></article><div style="height:32px" aria-hidden="true"></div>'''


def cms_followthrough_card(receipt):
    cms = receipt.get('cms_followthrough')
    if cms is None:
        return ''
    prior = cms.get('prior_disposition')
    prior_label = prior.get('literal', 'Not recorded') if isinstance(prior, dict) else str(prior or 'Not recorded')
    gates = ''.join(f'<li>{esc(gate)}</li>' for gate in cms['unchanged_gates'])
    triage = receipt.get('initial_event_routing')
    triage_detail = details('Initial triage retained separately from this later review', triage) if triage is not None else ''
    if isinstance(triage, dict):
        triage_detail = (f'<p class="fine">Initial routing remains on record: {esc(triage.get("new_discovery_rows_matching_existing_watches", "Not recorded"))} matched cues, '
                         f'{esc(triage.get("potential_review_targets", "Not recorded"))} potential review targets and '
                         f'{esc(triage.get("accepted_economic_events_at_triage", "Not recorded"))} accepted economic events at that stage. '
                         'The CMS review is a separately dated follow-up.</p>') + triage_detail
    appended = (receipt.get('decision_and_forecast_coverage') or {}).get('later_append')
    if isinstance(appended, dict):
        triage_detail = (f'<p class="small"><b>{esc(appended["parsed_new_records"])} explicit no-change decision record added.</b> '
                         f'The retained {esc(appended["old_snapshot_records"])}-record snapshot plus this append totals '
                         f'{esc(appended["combined_retained_plus_append"])} records across {esc(appended["combined_named_files"])} named files. '
                         f'{esc(appended["new_full_identity_forecast_links"])} new full-identity forecast links. '
                         'The original coverage snapshot below remains dated and unchanged.</p>'
                         f'<p class="fine">Common decision record: <code>{esc(cms.get("common_decision_record"))}</code> · '
                         f'Reader adapter: <code>{esc(cms.get("reader_adapter"))}</code></p>') + triage_detail
    return f'''<article class="card" id="cms-event-review" style="margin-top:20px"><div class="eyebrow muted">Completed evidence review / CMS</div><h3>Two originals reviewed. No CMS gate changed.</h3>{badge(cms['status'], 'neutral')}<p class="small" style="margin-top:12px">{esc(cms['conclusion'])}</p><p class="small muted">Published {esc(cms['published_date_ist'])}. Acquired {esc(cms['acquired_at_ist'])}. The {esc(cms['reviewed_primary_documents'])} original documents retain standalone and consolidated scopes.</p><div class="two-col"><div><div class="split-label">H1 consolidated operating cash flow</div><b>₹{cms['h1_consolidated_cfo_crore']:.3f} crore</b><p class="small muted">Matches the retained case input.</p></div><div><div class="split-label">H1 consolidated asset cash payments</div><b>₹{cms['h1_consolidated_asset_cash_payments_crore']:.3f} crore</b><p class="small muted">Matches the retained case input.</p></div></div><p class="small"><b>{esc(cms['questions_resolved'])} questions resolved · {esc(cms['decisions_promoted'])} decisions promoted.</b> The completed review changes the evidence status, while the conditional decision stays unchanged.</p><details class="detail"><summary>Four unchanged questions and the revision limit</summary><ul class="limits-list">{gates}</ul><p class="small">{esc(cms['revision_limit'])}</p><p class="small muted">{esc(cms['scope_and_period_limit'])}</p><p class="small">Imported prior disposition: <b>{esc(pretty(prior_label))}</b>.</p><p class="fine">This review does not establish a permanent future replacement budget. No valuation or forecast was created, and automated runtime state was not modified.</p><pre>{esc(json_text(cms.get('evidence')))}</pre></details>{triage_detail}</article>'''


def render(receipt, queue, prices, status, metrics, inputs, broader_audit=None, quotes=None):
    publication = status_label(receipt.get('publication_status'))
    deployment = status_label(receipt.get('deployment_status'))
    ci = status_label(receipt.get('ci_status'))
    pending = bool(receipt.get('is_preview'))
    summary = receipt.get('summary') or 'Publication and current-code runtime observations have not been supplied.'
    if not isinstance(summary, str):
        summary = json_text(summary)
    preview = '<div class="preview">PENDING PREVIEW · Layout and retained evidence only. This preview does not establish deployment or a successful current run.</div>' if pending else ''
    subtitle = ('Current runtime results are still pending in this preview.' if pending else
                'Observed publication and runtime results are recorded below, including partial failures.')
    operation = f'''
      <div class="section-head"><div><div class="eyebrow muted">01 / Operating record</div><h2>Publication, recovery and runtime are separate results.</h2><p>{esc(summary)}</p></div></div>
      <div class="status-grid">
        <article class="status-card"><div class="eyebrow">Publication</div>{badge(publication)}<p>Code publication is recorded independently of the current data run.</p></article>
        <article class="status-card"><div class="eyebrow">Current operation</div>{badge(deployment)}<p>A missing run result remains unknown. Recovered evidence retains its historical clocks.</p></article>
        <article class="status-card"><div class="eyebrow">CI</div>{badge(ci)}<p>Software and source checks establish reliability. They do not establish investment skill.</p></article>
      </div>
      <div class="runtime-grid">
        {runtime_card('Before the repair', receipt.get('runtime_before'), 'Last saved state reported by the deployment receipt.')}
        {runtime_card('Recovered history', receipt.get('runtime_recovered'), 'Historical recovery. Its original observations are not new acquisitions.')}
        {runtime_card('After the current-code run', receipt.get('runtime_after'), 'Only this receipt can establish the observed current runtime result.')}
      </div>
      <div class="two-col"><article class="card"><h3>Source-access replay</h3><p class="small muted">A successful retained-document replay and a successful live intake are different observations.</p>{badge(status_label(receipt.get('source_host_replay')))}{details('Exact source-access result', receipt.get('source_host_replay'))}</article>
      <article class="card"><h3>Inspect the actual receipts</h3><div class="small muted">Merge commit</div><div class="commit">{esc(receipt.get('merge_commit') or 'Not recorded')}</div><div class="small muted">Source-state reference</div><div class="commit">{esc(receipt.get('source_ref') or 'Not recorded')}</div>{receipt_links(receipt)}</article></div>
      <div class="callout"><div><strong>What counts as progress</strong><p>Preserve evidence. Connect it to the decision it can change. Record the outcome on the original terms. A higher note count or a green job is not proof of better selection.</p></div></div>
      {details('Full deployment receipt', receipt)}
    '''
    stream_labels = {'CAPITAL_AVAILABLE_TO_SPECIFIC_USE': 'Available capital', 'WORKING_CAPITAL_TO_OWNER_CASH': 'Collected owner cash',
                     'CUSTOMER_PROGRAM_TO_CASH': 'Customer delivery', 'PER_SHARE_CLAIMS': 'Claims per share',
                     'CAPACITY_FROM_CURRENT_RUN_RATE': 'Remaining capacity', 'COMMON_PARENT_EVENT': 'Shared event risk'}
    streams = ''.join(f'<div class="workstream"><b>{esc(stream_labels.get(w["id"], pretty(w["id"])))}</b><p>{esc(w["question"])}</p></div>' for w in queue['shared_workstreams'])
    options = '<option value="">All shared questions</option>' + ''.join(f'<option value="{esc(w["id"])}">{esc(stream_labels.get(w["id"], pretty(w["id"])))}</option>' for w in queue['shared_workstreams'] if any(w['id'] in row['shared_mechanisms'] for row in queue['rows']))
    queue_rows = []
    for number, row in enumerate(queue['rows'], 1):
        prior = row['prior_decision']
        unknowns = ''.join(f'<div><div class="split-label">{"Factual gap" if u["type"] == "RECOVERABLE_FACTUAL_GAP" else "Future uncertainty"}</div>{esc(u["description"])}</div>' for u in row['unknowns'])
        lookup = json.dumps(row, ensure_ascii=False).lower()
        queue_rows.append(f'''<details class="queue-item" data-search="{esc(lookup)}" data-streams="{esc(' '.join(row['shared_mechanisms']))}"><summary><span class="queue-number">{number:02d}</span><span class="company"><b>{esc(row['company'])}</b><small>{esc(row['symbol'])}</small></span><span class="question">{esc(row['material_economic_unknown'])}</span></summary><div class="queue-body"><p class="small">Imported {esc(prior['decision_date_ist'])} disposition: <b>{esc(pretty(prior['disposition_literal']))}</b></p><div class="split-label">Next observable evidence</div><p>{esc(row['next_observable_event']['event'])}</p><div class="uncertainties">{unknowns}</div><div class="decision-change"><div><div class="split-label">If supportive</div>{esc(row['decision_change']['if_supportive'])}</div><div><div class="split-label">If adverse</div>{esc(row['decision_change']['if_adverse'])}</div></div><p class="small muted">{esc(row['decision_boundary'])}</p><details class="detail"><summary>Prior decision and evidence locations</summary>{source_refs(row['evidence'])}<p class="fine">Imported prior research. Reading the report now does not independently revalidate its original issuer evidence.</p></details></div></details>''')
    route_names = {'GULF-CASH-RECOVERY': 'Gulf Oil · cash recovery', 'TEGA-CLAIMS-AND-OPERATING-DELEVERAGING': 'Tega · claims and deleveraging', 'SWARAJ-CAPACITY-FROM-CURRENT-VOLUME': 'Swaraj · remaining capacity', 'RHI-VESUVIUS-SHARED-EVENT': 'Vesuvius and Foseco · one shared event', 'IFGL-INDUSTRY-COMPARATOR': 'IFGL · industry context'}
    routes = ''.join(f'<article class="route"><h4>{esc(route_names.get(r["route_id"], pretty(r["route_id"])))}</h4><p>{esc(r["next_observable_evidence"])}</p><details class="detail"><summary>Prior status and boundary</summary><p class="small">{esc(r["prior_disposition"])}</p><p class="small">{esc(r["decision_boundary"])}</p>{source_refs(r["evidence"])}</details></article>' for r in queue.get('related_watch_routes', []))
    queue_view = f'''
      <div class="section-head"><div><div class="eyebrow muted">02 / Shared evidence queue</div><h2>Five theses. Reusable questions.</h2><p>Resolve finite facts across companies, then use scenarios for future demand and execution. This is research prioritization, with no fresh stock recommendation.</p></div></div>
      <div class="workstream-grid">{streams}</div>
      <div class="searchbar"><div class="searchbox"><label for="queue-search">Find a company, economic question or evidence</label><input id="queue-search" type="search" placeholder="Try treasury, financing, collections…" autocomplete="off"></div><div><label for="stream-filter">Shared question</label><select id="stream-filter">{options}</select></div><span class="count" id="queue-count" aria-live="polite">5 of 5 existing theses</span></div>
      <div class="queue">{''.join(queue_rows)}</div><p id="queue-empty" class="noresults" hidden>No existing thesis matches this search.</p>
      <div class="callout"><div><strong>Later reports are incorporated</strong><p>The 13 December reports retain Sharda, RateGain, Pricol and CMS under their existing conditions. Neither supplies a newer Vintage judgment. The five dated decisions remain unchanged.</p><p>RateGain’s prior financing-execution gate stays cleared. Pricol does not need the exact hypothetical facility from an earlier model. Future growth need not become certain before a dated judgment.</p></div></div>
      {cms_followthrough_card(receipt)}
      <details class="detail"><summary>Route the 13 December additions through the same method</summary><div class="routes">{routes}</div></details>
      {details('Queue version, supersession and source boundaries', {'revision': queue.get('revision'), 'scope': queue.get('scope'), 'supersession_history': queue.get('supersession_history')})}
    '''
    means = metrics['group_means']
    stats = [('Four conditional candidates', means['candidate']), ('Other three reviewed', means['other_reviewed']), ('All seven selected', means['all_seven']), ('Nifty 500 price index', metrics['benchmark']['price_change_pct'])]
    stat_html = ''.join(f'<div class="stat"><div class="label">{esc(label)}</div><div class="value {"positive" if value >= 0 else "negative"}">{pct(value)}</div><div class="label">Dated raw-price change</div></div>' for label, value in stats)
    table_rows = ''.join(f'<tr><td><b>{esc(r["symbol"])}</b><small>{"Conditional candidate" if r["group"] == "candidate" else "Other reviewed"}</small></td><td class="right">₹{r["entry_close_inr"]:,.2f}</td><td class="right">₹{r["end_close_inr"]:,.2f}</td><td class="right {"positive" if r["raw_price_change_pct"] >= 0 else "negative"}">{pct(r["raw_price_change_pct"])}</td></tr>' for r in prices['rows'])
    price_view = f'''
      <div class="section-head"><div><div class="eyebrow muted">03 / Dated followthrough</div><h2>A positive average needs a concentration check.</h2><p>{esc(prices['entry_session'])} to {esc(prices['end_session'])}. Nine completed regular sessions after the entry reference. This is an interim raw-price diagnostic for a small selected set.</p></div>{badge('All outcome horizons immature', 'warn')}</div>
      <div class="stats">{stat_html}</div>
      <div class="chart-wrap">{chart(prices)}<p class="chart-note">Final closing-price references, in percent. Original comparison groups retained. No executed positions are implied.</p></div>
      <div class="callout"><div><strong>R Systems drives the candidate mean</strong><p>The four-candidate mean is {pct(means['candidate'])}. Excluding R Systems, the other three average <b>{pct(metrics['candidate_without_rsystems'])}</b>, and each declined. Sector exposure and market sensitivity are not controlled.</p></div></div>
      <article class="card"><div class="table-scroll"><table><caption>Exact dated price references</caption><thead><tr><th>Company and original group</th><th class="right">{esc(prices['entry_session'])}</th><th class="right">{esc(prices['end_session'])}</th><th class="right">Raw change</th></tr></thead><tbody>{table_rows}</tbody></table></div><p class="fine">These marks exclude dividends, complete corporate-action certification, costs and fills. A price-index comparison is not a stock total-return comparison. The recovery observation is dated {esc(prices['observed_at_utc'])}.</p></article>
      {details('Original comparison limitations and source hashes', {'classification': prices['classification'], 'limitations': prices['limitations'], 'entry_stock_source': prices['entry_stock_source'], 'end_stock_source': prices['end_stock_source'], 'prespecified_horizon_outcomes': prices['prespecified_horizon_outcomes']})}
    '''
    if broader_audit is not None:
        quote_view = quote_observations_view(quotes) if quotes is not None else ''
        price_view = broader_audit_view(broader_audit, metrics) + quote_view + price_view.replace('03 / Dated followthrough', 'Seven-name comparison / Separate fixed window', 1)
    dots = ''.join('<i class="issued"></i>' if i < metrics['assisted_count'] else '<i></i>' for i in range(metrics['baseline_count']))
    history = []
    for record in status['cases']['records']:
        source = record['path'] + '#' + record['source_record_pointer']
        text = ' '.join(str(record.get(k) or '') for k in ('symbol', 'decision_date', 'disposition', 'next_evidence', 'path')).lower()
        history.append(f'<tr class="history-row" data-search="{esc(text)}"><td><b>{esc(record.get("symbol") or "Unmapped")}</b><small>{esc(record.get("decision_date") or "Date not mapped")}</small></td><td>{esc(pretty(record.get("disposition") or "Disposition not mapped"))}</td><td>{esc(record.get("next_evidence") or "Not mapped in this record")}</td><td><code>{esc(source)}</code></td></tr>')
    source_cards = ''.join(f'<div class="input-file"><b>{esc(name.title())}: {esc(meta["filename"])}</b>{meta["bytes"]:,} bytes<br><code>{esc(meta["sha256"])}</code></div>' for name, meta in inputs.items())
    evidence_view = f'''
      <div class="section-head"><div><div class="eyebrow muted">04 / Evidence and limits</div><h2>Coverage is measurable. Selection skill is unproven.</h2><p>Coverage below comes from the retained {esc(status['as_of_date_ist'])} status snapshot. It is not a live source-health reading or a list of current buy recommendations.</p></div></div>
      <div class="two-col" style="margin-top:0"><article class="card"><div class="eyebrow muted">Distinct assisted forecasts</div><div class="coverage-value">{metrics['assisted_count']}<span> / {metrics['baseline_count']}</span></div><div class="cohort" role="img" aria-label="20 of 100 fixed-cohort identities have an issued assisted forecast">{dots}</div><div class="legend">20 issued assisted identities. 80 without one. Four pilot records stay separate.</div><p class="status-note">The December-quarter target had not ended at the snapshot date. Later supplements have later cutoffs. Their coverage does not establish forecast accuracy.</p><details class="detail"><summary>Twenty assisted symbols</summary><p class="small" style="margin-top:12px">{esc(', '.join(metrics['issued_symbols']))}</p></details></article>
      <article class="card"><div class="eyebrow muted">Dated primary decision records</div><div class="coverage-value">{metrics['decision_count']}<span> / 27 files</span></div><p class="status-note">Historical revisions remain separate. These are 78 retained records, not 78 current companies or buy calls.</p><ul class="limits-list"><li><b>{metrics['missing_cutoff']}</b> lack an explicit mapped source-cutoff field.</li><li><b>{metrics['missing_price_date']}</b> lack a mapped price date.</li><li><b>{metrics['accepted_forecast_links']}</b> accepted full-identity decision-to-forecast links.</li></ul><p class="small muted">These are structured-field gaps, not proof that all underlying notes lack dated evidence. Symbol-only matches remain provisional.</p></article></div>
      <div class="two-col"><article class="card"><h3>What the checks establish</h3><ul class="limits-list"><li>CI outcome is taken from the deployment receipt, including failures and pending runs.</li><li>Input hashes identify the exact supplied research files.</li><li>Arithmetic reproduces the retained price changes, group means and forecast denominators.</li><li>Restored records retain their historical observation clocks.</li></ul>{badge(ci)}{details('Exact supplied CI record', receipt.get('ci_status'))}</article><article class="card"><h3>What remains unproven</h3><ul class="limits-list"><li>Complete market coverage and independently reviewed source facts.</li><li>Calibrated forecasts or after-cost investment outperformance.</li><li>Corporate-action-complete returns or executable historical fills.</li><li>Automatic conversion of an evidence cue into a purchase or portfolio allocation.</li></ul></article></div>
      <details class="detail"><summary>Search all 78 historical decision records</summary><div class="searchbar"><div class="searchbox"><label for="history-search">Company, date, disposition or evidence question</label><input id="history-search" type="search" autocomplete="off" placeholder="Search the retained record history"></div><span id="history-count" class="count" aria-live="polite">78 historical records</span></div><div class="table-scroll"><table class="history"><thead><tr><th>Company and date</th><th>Dated disposition</th><th>Next evidence in that record</th><th>Source location</th></tr></thead><tbody>{''.join(history)}</tbody></table></div></details>
      <details class="detail"><summary>Exact input fingerprints</summary><div class="input-grid">{source_cards}</div><p class="fine">The status snapshot contributes only decision and forecast coverage. All source-runtime values on this page come exclusively from the supplied deployment receipt.</p></details>
    '''
    panels = [('operation', 'System status', operation), ('queue', 'Evidence queue', queue_view), ('prices', 'Dated outcomes', price_view), ('evidence', 'Checks and limits', evidence_view)]
    tabs = ''.join(f'<button id="tab-{name}" type="button" role="tab" aria-controls="panel-{name}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}"><span>{i+1:02d}</span>{label}</button>' for i, (name, label, _) in enumerate(panels))
    body = ''.join(f'<section id="panel-{name}" class="panel" role="tabpanel" aria-labelledby="tab-{name}" tabindex="0" {"hidden" if i else ""}>{content}</section>' for i, (name, _, content) in enumerate(panels))
    # Exclude the status source-health plane from the embedded data as well.
    embedded = {'receipt': receipt, 'queue_revision': queue.get('revision'), 'input_hashes': inputs,
                'coverage_as_of': status['as_of_date_ist'], 'coverage': metrics,
                'price_entry_session': prices['entry_session'], 'price_end_session': prices['end_session']}
    price_endpoints = f'Seven-name prices through {prices["end_session"]}'
    if broader_audit is not None:
        price_endpoints = f'Broader scorecard through 2026-12-10 · Seven-name prices through {prices["end_session"]}'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{'PENDING PREVIEW | ' if pending else ''}Investment intelligence | {esc(queue['assessment_date_ist'])}</title><style>{STYLE}</style></head><body><a class="skip" href="#main">Skip to the brief</a>{preview}<header><div class="topline"><div class="folio">Investment / intelligence operations</div><div class="date">{esc(observed_time(receipt.get('observed_at_utc')))}</div></div><div class="hero-grid"><div><h1>Evidence that changes<br>a decision.</h1><p>Source continuity, shared research questions and dated outcomes in one review.</p></div><div class="hero-aside"><strong>Operating progress ≠ selection skill</strong>{esc(subtitle)}</div></div></header><main class="shell" id="main"><nav class="tabs" role="tablist" aria-label="Brief views">{tabs}</nav>{body}<footer class="footer"><p>Assessment {esc(queue['assessment_date_ist'])} · {esc(price_endpoints)}</p><p>Research only. No new recommendation, allocation or executed trade.</p></footer></main><script type="application/json" id="brief-data">{embedded_json(embedded)}</script><script>{SCRIPT}</script><noscript><style>.panel[hidden]{{display:block!important}}.tabs,.searchbar{{display:none}}</style><p class="shell">JavaScript is disabled. All four views are shown. Details remain expandable.</p></noscript></body></html>'''


class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.roles, self.links = [], Counter(), []
        self.inline_handlers = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        self.roles[attrs.get('role')] += 1
        if tag == 'a':
            self.links.append(attrs.get('href'))
        self.inline_handlers += [k for k in attrs if k.lower().startswith('on')]


def validate_html(page):
    parsed = Structure()
    parsed.feed(page)
    if len(parsed.ids) != len(set(parsed.ids)):
        raise ValueError('Duplicate HTML IDs')
    if parsed.roles['tab'] != 4 or parsed.roles['tabpanel'] != 4:
        raise ValueError('Expected four accessible tabs and panels')
    if parsed.inline_handlers:
        raise ValueError('Inline event handler present')
    for url in parsed.links:
        if url != '#main' and not safe_url(url):
            raise ValueError('Unsafe link in generated page')
    data = re.search(r'<script type="application/json" id="brief-data">(.*?)</script>', page, re.DOTALL)
    if not data:
        raise ValueError('Embedded input record is missing')
    decoded = json.loads(data.group(1))
    if 'cc001' in decoded or 'source_health' in decoded:
        raise ValueError('Old status health leaked into current runtime display')
    return {'four_accessible_tabs': True, 'unique_html_ids': len(parsed.ids),
            'external_links_checked': len(parsed.links) - 1, 'embedded_json_parses': True,
            'inline_event_handlers': False, 'pixel_render_checked': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('receipt', 'queue', 'prices', 'status', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--broader-audit', type=Path, help='Optional bounded audit of the retained broader scorecard')
    parser.add_argument('--quotes', type=Path, help='Optional eleven-name retained quote overlay, requires --broader-audit')
    args = parser.parse_args()
    data, fingerprints = {}, {}
    for name in ('receipt', 'queue', 'prices', 'status'):
        data[name], fingerprints[name] = read_json(getattr(args, name))
    if args.broader_audit is not None:
        data['broader_audit'], fingerprints['broader_audit'] = read_json(args.broader_audit)
    if args.quotes is not None:
        data['quotes'], fingerprints['quotes'] = read_json(args.quotes)
    metrics = validate_inputs(**data)
    page = render(**data, metrics=metrics, inputs=fingerprints)
    checks = validate_html(page)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page, encoding='utf-8')
    validation = {'status': 'PASS', 'checks': checks, 'price_arithmetic': 'REPRODUCED',
                  'forecast_and_record_denominators': 'REPRODUCED', 'metrics': metrics,
                  'input_fingerprints': fingerprints,
                  'output': {'filename': args.output.name, 'bytes': args.output.stat().st_size,
                             'sha256': hashlib.sha256(args.output.read_bytes()).hexdigest()},
                  'runtime_health_source': 'SUPPLIED_RECEIPT_ONLY',
                  'old_status_usage': 'DECISION_AND_FORECAST_COVERAGE_ONLY',
                  'broader_audit': 'INCLUDED_WITH_SEPARATE_10_DECEMBER_ENDPOINT' if args.broader_audit is not None else 'NOT_SUPPLIED',
                  'quotes': 'ELEVEN_RETAINED_11_DECEMBER_QUOTES_WITH_10_DECEMBER_PRIOR_STATUSES' if args.quotes is not None else 'NOT_SUPPLIED',
                  'visual_claim_limit': 'Static structure checked. Browser pixel rendering not claimed.'}
    args.output.with_suffix('.validation.json').write_text(json_text(validation) + '\n')
    print(json_text({'output': str(args.output), 'validation': str(args.output.with_suffix('.validation.json')),
                     'bytes': args.output.stat().st_size, 'status': 'PASS'}))


if __name__ == '__main__':
    main()
