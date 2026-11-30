#!/usr/bin/env python3
"""Control Print finite-funding extension, Python 3.12.14 standard library.

Run from any directory. Frozen v1.2 is reproduced in a temporary directory.
All amounts INR crore except price/share counts. No scenario probabilities.
"""
from pathlib import Path
import copy
import csv
import hashlib
import importlib.util
import json
import math
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('frozen_v12', ROOT / 'inherited_v1_2/calculate.py')
OLD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OLD)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reproduce(a):
    """Exact byte equivalence before changes, not merely rounded headline checks."""
    expected = a['baseline']
    assert platform.python_version() == expected['expected_python_runtime']
    for filename, field in [('calculate.py', 'calculator_sha256'), ('assumptions.json', 'assumptions_sha256')]:
        assert digest((ROOT / 'inherited_v1_2' / filename).read_bytes()) == expected[field]
    with tempfile.TemporaryDirectory(prefix='cp_v12_reproduction_') as directory:
        p = Path(directory)
        for filename in ['calculate.py', 'assumptions.json']:
            shutil.copy2(ROOT / 'inherited_v1_2' / filename, p / filename)
        subprocess.run([sys.executable, str(p / 'calculate.py')], check=True, capture_output=True, text=True)
        hashes = {filename: digest((p / filename).read_bytes()) for filename in ['results.json', 'annual_paths.csv']}
        assert hashes['results.json'] == expected['results_sha256']
        assert hashes['annual_paths.csv'] == expected['annual_paths_sha256']
        prior = json.loads((p / 'results.json').read_text())
    return {'status': 'EXACT_FULL_JSON_AND_CSV_BYTE_EQUIVALENCE', 'generated_sha256': hashes,
            'prior_horizons': {k: v['horizons'] for k, v in prior['scenarios'].items()}}


def operating_plan(old_inputs, a, case, restructuring_override=None):
    """All unmodified operating cash lines come from v1.2, with funding removed."""
    b = copy.deepcopy(old_inputs)
    name = case['operating_path']
    s = b['scenarios'][name]
    restructure = [0.0] * 10
    blackout = 0
    if case.get('staged'):
        staged = a['staged_spend']
        for key in ['incremental_revenue', 'incremental_ebit', 'incremental_capex']:
            s[key] = list(staged[key])
        s['unresolved_future_loss_years_at_exit'] = staged['future_loss_reserve_years_at_exit']
        restructure = list(staged['restructuring_cash'])
        if restructuring_override is not None:
            restructure[1] = restructuring_override
        blackout = staged['dividend_blackout_years']
        assert min(s['incremental_capex']) >= staged['minimum_option_maintenance_capex']
        assert s['incremental_capex'][0] >= staged['known_contract_screen_in_year1_capex']
    return b, OLD.run_scenario(b, name)['annual'], restructure, blackout


def outcome_irr(cashflows):
    if not any(x > 0 for x in cashflows[1:]):
        return -1.0  # complete loss with zero receipts, explicit boundary rather than false root
    return OLD.irr(cashflows)


def simulate(old_inputs, a, case, restructuring_override=None):
    b, plan, restructure, blackout = operating_plan(old_inputs, a, case, restructuring_override)
    c, s, f = b['common'], b['scenarios'][case['operating_path']], a['funding']
    start = OLD.opening(b)
    cash, debt, shares = start['opening_spendable_cash'], 0.0, float(b['issued_shares'])
    eq_total = div_total = capex_total = gap_total = 0.0
    failure_year = reserve_breach_year = None
    rows = []
    for i, original in enumerate(plan):
        row = copy.deepcopy(original)
        row['scenario'] = case['name']
        row['status'] = 'OPERATING'
        opening_cash, opening_debt, opening_shares = cash, debt, shares
        if failure_year is not None:
            # No forecast operations, distributions or going-concern value after failure.
            for key, value in list(row.items()):
                if isinstance(value, (float, int)) and key != 'year':
                    row[key] = 0.0
            row['status'] = 'POST_FAILURE_NO_GOING_CONCERN'
            row['closing_cash'] = cash
            row['beginning_bank_debt'] = row['closing_bank_debt'] = debt
            row['closing_shares'] = shares
            row['nwc'] = rows[-1]['nwc']
            row['cumulative_new_equity_gross'] = eq_total
            row['cumulative_dividend_total'] = div_total
            row['cumulative_incremental_capex'] = capex_total
            extra = {'opening_cash': cash, 'opening_shares': shares,
                'operating_fcf_before_financing_interest': 0.0, 'restructuring_cash': 0.0,
                'effective_debt_ceiling': 0.0, 'mandatory_debt_repayment': 0.0,
                'new_draw_interest': 0.0, 'equity_issue_price': 0.0, 'equity_pre_money_value': 0.0,
                'planned_cash_after_available_funding': cash, 'unperformed_or_unpaid_plan_uses': 0.0,
                'cumulative_unfinanced_plan_uses': gap_total, 'cash_reserve_shortfall': 0.0,
                'cash_identity_error': 0.0, 'debt_identity_error': 0.0, 'share_identity_error': 0.0}
            row.update(extra)
            rows.append(row)
            continue

        # The planned v1.2 cash flow contains its own financing interest. Strip that out.
        operating_fcf = original['owner_fcf_before_funding'] + original['debt_interest'] - restructure[i]
        beginning_interest = debt * f['annual_interest_rate']
        cash += operating_fcf - beginning_interest
        reserve = original['operating_cash_reserve']
        debt_limit = min(case['debt_ceiling'], original['nwc'] * f['cash_credit_current_asset_advance_fraction'],
            max(0.0, original['core_economic_ebit']) / (f['core_ebit_interest_coverage_floor'] * f['annual_interest_rate']))
        mandatory = max(0.0, debt - debt_limit)
        cash -= mandatory
        debt -= mandatory
        borrowed = repaid = equity_gross = fees = new_shares = issue_price = pre_money = 0.0
        draw_interest = 0.0
        if cash < reserve:
            interest_per_new_rupee = f['annual_interest_rate'] * f['new_draw_interest_fraction']
            borrowed = min(max(0.0, debt_limit - debt), (reserve - cash) / (1 - interest_per_new_rupee))
            draw_interest = borrowed * interest_per_new_rupee
            debt += borrowed
            cash += borrowed - draw_interest
        opt_cash = original['incremental_cash_before_nci_and_wc'] - original['nci_cash_withheld']
        if cash + 1e-9 < reserve and eq_total + 1e-9 < case['equity_cap']:
            pre_money = max(0.0, max(0.0, original['core_economic_ebit']) * f['equity_price_core_ebit_multiple']
                + cash - reserve - debt - f['loss_cash_reserve_years_for_equity_price'] * max(0.0, -opt_cash))
            if pre_money > 0:
                pre_money_per_share = pre_money * 1e7 / shares
                issue_price = f['equity_price_fraction_of_lower_market_or_core_value'] * min(b['price'], pre_money_per_share)
                equity_gross = min(case['equity_cap'] - eq_total, (reserve - cash) / (1 - f['equity_fees_fraction']))
                fees = equity_gross * f['equity_fees_fraction']
                new_shares = equity_gross * 1e7 / issue_price
                shares += new_shares
                eq_total += equity_gross
                cash += equity_gross - fees
        raw_cash = cash
        gap = max(0.0, -cash)
        gap_total += gap
        if cash + 1e-9 < reserve and reserve_breach_year is None:
            reserve_breach_year = i + 1
        if gap > 1e-9:
            failure_year = i + 1
            row['status'] = 'CASH_EXHAUSTION_WITH_UNFINANCED_PLAN'
            cash = 0.0
        elif cash < 0:
            cash = 0.0
        if failure_year is None and cash > reserve and debt > 0:
            repaid = min(cash - reserve, debt)
            cash -= repaid
            debt -= repaid
        interest = beginning_interest + draw_interest
        fcf = operating_fcf - interest
        dividend = 0.0
        if failure_year is None and i + 1 > blackout:
            dividend = min(max(0.0, cash - reserve), max(0.0, fcf) * c['dividend_fraction_of_distributable_cash'])
            cash -= dividend
        div_total += dividend
        capex_total += original['incremental_capex']
        loss_reserve = s.get('unresolved_future_loss_years_at_exit', 0) * max(0.0, -opt_cash)
        core_ev = max(0.0, original['core_economic_ebit']) * s['core_exit_ebit_multiple']
        opt_ev = max(0.0, original['incremental_ebit']) * c['owner_capture_of_positive_incremental_earnings'] * s['incremental_exit_ebit_multiple']
        terminal_equity = max(0.0, core_ev + opt_ev + cash - reserve - debt - loss_reserve)
        constant_ev = (max(0.0, original['core_economic_ebit']) + max(0.0, original['incremental_ebit']) * c['owner_capture_of_positive_incremental_earnings']) * start['starting_core_multiple_with_zero_value_for_options']
        constant_equity = max(0.0, constant_ev + cash - reserve - debt - loss_reserve)
        if failure_year is not None:
            core_ev = opt_ev = terminal_equity = constant_equity = 0.0
        cash_error = cash - (opening_cash + fcf + borrowed + equity_gross - fees - mandatory - repaid - dividend + gap)
        debt_error = debt - (opening_debt + borrowed - mandatory - repaid)
        share_error = shares - (opening_shares + new_shares)
        row.update({'opening_cash': opening_cash, 'opening_shares': opening_shares,
            'operating_fcf_before_financing_interest': operating_fcf, 'restructuring_cash': restructure[i],
            'effective_debt_ceiling': debt_limit, 'mandatory_debt_repayment': mandatory,
            'beginning_bank_debt': opening_debt, 'debt_interest': interest, 'new_draw_interest': draw_interest,
            'owner_fcf_before_funding': fcf, 'new_bank_debt': borrowed, 'bank_debt_repaid': mandatory + repaid,
            'closing_bank_debt': debt, 'new_equity_gross': equity_gross, 'equity_issue_fees': fees,
            'cumulative_new_equity_gross': eq_total, 'equity_issue_price': issue_price, 'equity_pre_money_value': pre_money,
            'new_shares': new_shares, 'closing_shares': shares, 'dividend_total': dividend,
            'cumulative_dividend_total': div_total, 'dividend_per_share': dividend * 1e7 / shares,
            'closing_cash': cash, 'cumulative_incremental_capex': capex_total,
            'future_loss_reserve_at_exit': loss_reserve, 'core_exit_ev': core_ev, 'incremental_exit_ev': opt_ev,
            'terminal_equity_value': terminal_equity, 'terminal_price': terminal_equity * 1e7 / shares,
            'constant_starting_multiple_price': constant_equity * 1e7 / shares,
            'planned_cash_after_available_funding': raw_cash, 'unperformed_or_unpaid_plan_uses': gap,
            'cumulative_unfinanced_plan_uses': gap_total, 'cash_reserve_shortfall': max(0.0, reserve - cash),
            'cash_identity_error': cash_error, 'debt_identity_error': debt_error, 'share_identity_error': share_error})
        assert abs(cash_error) < 1e-8 and abs(debt_error) < 1e-8 and abs(share_error) < 1e-7
        assert debt <= debt_limit + 1e-8 and eq_total <= case['equity_cap'] + 1e-8
        assert all(not isinstance(v, (float, int)) or math.isfinite(v) for v in row.values())
        rows.append(row)

    horizons = {}
    for n in [5, 10]:
        selected, last = rows[:n], rows[n - 1]
        dividends = [r['dividend_per_share'] for r in selected]
        cf = [-b['price']] + dividends
        cf[-1] += last['terminal_price']
        const = [-b['price']] + dividends
        const[-1] += last['constant_starting_multiple_price']
        horizons[str(n)] = {'irr': outcome_irr(cf), 'constant_starting_multiple_irr': outcome_irr(const),
            'terminal_price': last['terminal_price'], 'dividends_per_share_total': sum(dividends),
            'entry_price_by_required_return': {str(r): sum(v / (1 + r) ** (j + 1) for j, v in enumerate(dividends)) + last['terminal_price'] / (1 + r) ** n for r in a['required_return_views']},
            'closing_bank_debt': last['closing_bank_debt'], 'cumulative_equity_gross': last['cumulative_new_equity_gross'],
            'share_count_increase_percent': (last['closing_shares'] / b['issued_shares'] - 1) * 100,
            'failure_by_horizon': failure_year is not None and failure_year <= n,
            'cumulative_core_replacement_capex_planned': sum(r['core_replacement_capex'] for r in selected),
            'cumulative_core_growth_capex_planned': sum(r['core_growth_capex'] for r in selected),
            'cumulative_incremental_capex_planned': sum(r['incremental_capex'] for r in selected),
            'cumulative_restructuring_cash_planned': sum(r['restructuring_cash'] for r in selected)}
    return {'definition': case, 'failure_year': failure_year, 'first_reserve_breach_year': reserve_breach_year,
        'min_closing_cash_before_failure': min(r['closing_cash'] for r in rows if r['status'] == 'OPERATING') if any(r['status'] == 'OPERATING' for r in rows) else 0.0,
        'peak_debt': max(r['closing_bank_debt'] for r in rows), 'horizons': horizons, 'annual': rows}


def main():
    raw = (ROOT / 'assumptions.json').read_bytes()
    a = json.loads(raw)
    old_inputs = json.loads((ROOT / 'inherited_v1_2/assumptions.json').read_text())
    assert a['price'] == old_inputs['price'] == 623.8
    reproduction = reproduce(a)
    cases = {c['name']: simulate(old_inputs, a, c) for c in a['scenarios']}
    # Financial equivalence on paths needing no debt/equity verifies stripping/refunding.
    equivalent = {}
    for case_name, old_name in [('working_no_external_finance', 'working'), ('bounded_failure_no_external_finance', 'failure')]:
        new, prior = cases[case_name], OLD.run_scenario(old_inputs, old_name)
        error = max(abs(n[field] - o[field]) for n, o in zip(new['annual'], prior['annual']) for field in ['owner_fcf_before_funding', 'closing_cash', 'dividend_per_share', 'terminal_price', 'closing_shares'])
        assert error < 1e-9
        equivalent[case_name] = {'maximum_absolute_annual_cash_price_share_error': error, 'old_path': old_name}
    sensitivity = []
    for case in a['scenarios']:
        if case.get('staged'):
            for cost in [20.0, 40.0]:
                r = simulate(old_inputs, a, case, restructuring_override=cost)
                sensitivity.append({'scenario': case['name'], 'restructuring_cash_in_year2': cost,
                    'failure_year': r['failure_year'], 'first_reserve_breach_year': r['first_reserve_breach_year'],
                    'peak_debt': r['peak_debt'], 'horizons': r['horizons']})
    # Maintenance/consumable economics test uses an existing v1.2 sensitivity, now without external funding.
    for field, value in [('core_replacement_capex_fraction', .045), ('treasury_price_haircut', .40)]:
        altered = copy.deepcopy(old_inputs)
        altered['common'][field] = value
        case = a['scenarios'][0]
        r = simulate(altered, a, case)
        sensitivity.append({'scenario': case['name'], 'field': field, 'value': value,
            'failure_year': r['failure_year'], 'first_reserve_breach_year': r['first_reserve_breach_year'], 'horizons': r['horizons']})
    output = {'classification': 'FINITE_ACCESS_UNWEIGHTED_SCENARIOS_NOT_FORECASTS', 'as_of': a['as_of'],
        'python_runtime': platform.python_version(), 'model_version': a['model_version'], 'price': a['price'],
        'assumptions_sha256': digest(raw), 'baseline_reproduction': reproduction,
        'funding_free_path_equivalence': equivalent, 'opening_bridge': OLD.opening(old_inputs),
        'scenarios': cases, 'sensitivities': sensitivity,
        'failure_accounting': 'Failure-year values are planned annual uses up to the point the plan becomes unfinanceable, not actual realised company cash flows. Unperformed/unpaid plan uses reconcile cash to zero and are never treated as funding. Future operating paths and terminal going-concern value are stopped. Zero equity recovery is an explicit assumption.'}
    (ROOT / 'results.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n')
    rows = [r for case in cases.values() for r in case['annual']]
    with (ROOT / 'annual_paths.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summaries = []
    for name, value in cases.items():
        summaries.append({'scenario': name, 'reserve_breach_year': value['first_reserve_breach_year'],
            'cash_exhaustion_year': value['failure_year'], 'peak_debt': value['peak_debt'],
            'gross_equity_raised': value['annual'][-1]['cumulative_new_equity_gross'],
            'year10_share_increase_percent': value['horizons']['10']['share_count_increase_percent'],
            'irr5': value['horizons']['5']['irr'], 'irr10': value['horizons']['10']['irr'],
            'entry_price_10y_8pct': value['horizons']['10']['entry_price_by_required_return']['0.08'],
            'entry_price_10y_10pct': value['horizons']['10']['entry_price_by_required_return']['0.1'],
            'entry_price_10y_12pct': value['horizons']['10']['entry_price_by_required_return']['0.12']})
    with (ROOT / 'scenario_summary.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    print(json.dumps({'baseline': reproduction['status'], 'equivalence': equivalent, 'scenario_summary': summaries}, indent=2))


if __name__ == '__main__':
    main()
