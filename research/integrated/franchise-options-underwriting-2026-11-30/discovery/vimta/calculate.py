#!/usr/bin/env python3
"""Deterministic Vimta owner-cash funding scenarios. Python standard library only.

Cash amounts and share counts are in crore. Published historical accounts are
inputs, not reconstructed by this forward model. No probabilities or trades.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import math
import pathlib
import platform


HERE = pathlib.Path(__file__).resolve().parent


def irr(flows: list[float]) -> float | None:
    if all(x == 0 for x in flows[1:]):
        return -1.0
    if not (flows[0] < 0 and any(x > 0 for x in flows[1:])):
        return None
    lo, hi = -0.999, 10.0
    def npv(rate: float) -> float:
        return sum(value / (1 + rate) ** year for year, value in enumerate(flows))
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(150):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def terminal_cash(row: dict, scenario: dict, common: dict) -> dict:
    """Fund the steady terminal growth, rather than adding a free option."""
    growth = scenario['terminal_growth']
    revenue = row['revenue'] * (1 + growth)
    ebitda = revenue * row['cash_margin_before_equity_comp'] - row['commercial_cost'] * (1 + growth)
    depreciation = revenue * common['depreciation_revenue_fraction']
    cash_tax = max(0, ebitda - depreciation) * common['tax_rate']
    maintenance = max(
        row['maintenance_capex'] * (1 + scenario['maintenance_escalation']),
        revenue * scenario['maintenance_revenue_floor'],
    )
    growth_capex = row['revenue'] * growth * common['terminal_growth_capex_per_incremental_revenue']
    working_capital = row['revenue'] * growth * (
        row['trade_nwc_ratio'] + common['other_wc_increment_fraction']
    )
    operating_cash_buffer_funding = row['revenue'] * growth * common['cash_buffer_revenue_fraction']
    owner_cash = ebitda - cash_tax - maintenance - growth_capex - working_capital - operating_cash_buffer_funding
    return {
        'next_revenue': revenue,
        'cash_ebitda': ebitda,
        'depreciation_tax_proxy': depreciation,
        'cash_tax': cash_tax,
        'maintenance_capex': maintenance,
        'growth_capex': growth_capex,
        'working_capital_funding': working_capital,
        'operating_cash_buffer_funding': operating_cash_buffer_funding,
        'sustainable_owner_fcff': owner_cash,
    }


def simulate(spec: dict, scenario: dict, name: str = '') -> dict:
    start, common = spec['starting'], spec['common']
    revenue = start['service_revenue']
    cash = start['available_cash']
    reserve = start['project_cash_reserve']
    debt = start['debt']
    shares = start['shares']
    nwc = start['trade_nwc']
    fixed_assets = start['net_operating_fixed_assets']
    rows: list[dict] = []
    floor_breach = None
    hard_failure = None
    for year in range(1, 11):
        i = year - 1
        if hard_failure is not None:
            rows.append({
                'scenario': name, 'year': year, 'date': f'{2026 + year}-11-30',
                'status': 'NOT_SIMULATED_AFTER_CASH_FAILURE', 'dividend_per_share': 0.0,
            })
            continue
        prior_revenue, opening_cash, opening_debt, opening_shares = revenue, cash, debt, shares
        revenue *= 1 + scenario['growth'][i]
        delta_revenue = revenue - prior_revenue
        maintenance = max(
            scenario['maintenance_start'] * (1 + scenario['maintenance_escalation']) ** i,
            scenario['maintenance_revenue_floor'] * revenue,
        )
        growth_capex = max(
            scenario['growth_capex_min'][i],
            scenario['growth_capex_coeff'][i] * max(0, delta_revenue),
        ) + scenario['building_capex'][i]
        reserve_used = min(reserve, growth_capex)
        reserve -= reserve_used
        new_nwc = revenue * scenario['trade_nwc_ratio'][i]
        delta_nwc = new_nwc - nwc
        other_wc = common['other_wc_increment_fraction'] * delta_revenue
        nwc = new_nwc
        ebitda = revenue * scenario['cash_margin'][i] - scenario['commercial_cost'][i]
        depreciation = revenue * common['depreciation_revenue_fraction']
        fixed_assets += maintenance + growth_capex - depreciation
        if fixed_assets < -1e-9:
            raise ValueError(f'Negative net fixed-asset pool: {name} year {year}')
        interest = opening_debt * common['debt_interest_rate']
        operating_buffer = common['cash_buffer_revenue_fraction'] * revenue
        treasury_income = max(0, opening_cash - operating_buffer) * common['cash_yield']
        ebit = ebitda - depreciation
        taxable_income = ebit - interest + treasury_income
        cash_tax = max(0, taxable_income) * common['tax_rate']
        extra_cash_cost = scenario.get('extra_cash_cost', [0] * 10)[i]
        cash_after_all_investment = (
            ebitda - interest + treasury_income - cash_tax - maintenance - growth_capex
            - delta_nwc - other_wc - extra_cash_cost
        )
        scheduled_repayment = min(debt, common['scheduled_legacy_debt_repayment'][i])
        debt -= scheduled_repayment
        known_option_shares = common['known_option_exercise_schedule_shares'][i] / 1e7
        incentive_shares = 0.0
        if year >= common['new_incentive_dilution_starts_year']:
            incentive_shares = opening_shares * common['new_incentive_dilution_rate']
        issued = known_option_shares + incentive_shares
        shares += issued
        exercise_proceeds = issued * start['option_exercise_price']
        pre_funding_cash = (
            opening_cash + cash_after_all_investment + reserve_used
            + exercise_proceeds - scheduled_repayment
        )
        draw = min(max(0, operating_buffer - pre_funding_cash), max(0, common['debt_cap'] - debt))
        debt += draw
        before_dividend = pre_funding_cash + draw
        earnings_proxy = max(0, taxable_income - cash_tax)
        dividend_target = scenario['dividend_payout'] * earnings_proxy
        dividend = min(dividend_target, max(0, before_dividend - operating_buffer))
        cash = before_dividend - dividend
        if cash < operating_buffer - 1e-8 and floor_breach is None:
            floor_breach = year
        if cash < -1e-8:
            hard_failure = year
        row = {
            'scenario': name, 'year': year, 'date': f'{2026 + year}-11-30',
            'status': 'CASH_FAILURE' if hard_failure else ('BUFFER_BREACH' if cash < operating_buffer - 1e-8 else 'FUNDED'),
            'growth': scenario['growth'][i], 'revenue': revenue,
            'cash_margin_before_equity_comp': scenario['cash_margin'][i],
            'commercial_cost': scenario['commercial_cost'][i], 'cash_ebitda': ebitda,
            'depreciation_tax_proxy': depreciation, 'cash_ebit': ebit,
            'cash_interest': interest, 'treasury_income': treasury_income, 'cash_tax': cash_tax,
            'maintenance_capex': maintenance, 'growth_capex': growth_capex,
            'building_capex_in_growth': scenario['building_capex'][i],
            'trade_nwc_ratio': scenario['trade_nwc_ratio'][i], 'trade_nwc': nwc,
            'delta_trade_nwc': delta_nwc, 'other_wc_cash_change': other_wc,
            'extra_cash_cost': extra_cash_cost, 'cash_after_all_investment': cash_after_all_investment,
            'opening_cash': opening_cash, 'restricted_project_cash_used': reserve_used,
            'restricted_project_cash_remaining': reserve, 'debt_repayment': scheduled_repayment,
            'new_debt': draw, 'closing_debt': debt,
            'known_option_shares_issued': known_option_shares, 'future_incentive_shares_issued': incentive_shares,
            'exercise_cash_proceeds': exercise_proceeds, 'closing_shares': shares,
            'earnings_cash_proxy_before_equity_comp_cost': earnings_proxy,
            'cash_dividend': dividend, 'dividend_per_share': dividend / shares,
            'closing_cash': cash, 'operating_cash_buffer': operating_buffer,
            'cash_balance_interpretation': 'UNMET_PLANNED_USES_NOT_NEGATIVE_BANK_BALANCE' if hard_failure else 'HYPOTHETICAL_FUNDED_CASH',
            'cash_buffer_headroom': cash - operating_buffer, 'net_fixed_asset_pool': fixed_assets,
            'unfunded_cash_shortfall': max(0, -cash),
        }
        identity = opening_cash + cash_after_all_investment + reserve_used + exercise_proceeds - scheduled_repayment + draw - dividend
        assert abs(cash - identity) < 1e-8
        assert debt <= common['debt_cap'] + 1e-8
        assert dividend >= 0 and shares >= opening_shares
        rows.append(row)
    purchase = start['price'] * (1 + common['transaction_cost_fraction'])
    horizons = {}
    for horizon in (5, 10):
        last = rows[horizon - 1]
        terminal = None
        exit_per_share = 0.0
        if hard_failure is None or hard_failure > horizon:
            terminal = terminal_cash(last, scenario, common)
            excess_cash = max(0, last['closing_cash'] - last['operating_cash_buffer'])
            pre_comp_equity = max(0, terminal['sustainable_owner_fcff']) * scenario['terminal_multiple'] + excess_cash - last['closing_debt']
            equity_value = max(0, pre_comp_equity) / (
                1 + scenario['terminal_multiple'] * common['new_incentive_dilution_rate']
            )
            ongoing_compensation = equity_value * common['new_incentive_dilution_rate']
            owner_cash_after_comp = terminal['sustainable_owner_fcff'] - ongoing_compensation
            operating_value = max(0, owner_cash_after_comp) * scenario['terminal_multiple']
            exit_per_share = equity_value / last['closing_shares']
            terminal.update(operating_value=operating_value, excess_cash=excess_cash,
                            debt=last['closing_debt'], equity_value=equity_value,
                            ongoing_compensation_cash_equivalent=ongoing_compensation,
                            sustainable_owner_fcff_after_ongoing_compensation=owner_cash_after_comp,
                            diluted_shares=last['closing_shares'])
        dividends = [row['dividend_per_share'] for row in rows[:horizon]]
        net_exit = exit_per_share * (1 - common['transaction_cost_fraction'])
        flows = [-purchase] + dividends
        flows[-1] += net_exit
        prices = {}
        for rate in spec['discount_rates_for_price_and_reverse_diagnostics']:
            pv = sum(value / (1 + rate) ** year for year, value in enumerate(flows[1:], 1))
            prices[f'{rate:.0%}'] = pv / (1 + common['transaction_cost_fraction'])
        horizons[str(horizon)] = {
            'horizon_years': horizon, 'return_status': 'CAPITAL_LOSS_STRESS_NOT_VIABLE_PLAN' if hard_failure and hard_failure <= horizon else ('BUFFER_BREACH_NOT_CLEARED' if floor_breach and floor_breach <= horizon else 'FUNDED_ASSUMPTION_PATH'),
            'irr_after_assumed_transaction_costs_before_personal_tax': irr(flows),
            'cumulative_dividends_per_original_share': sum(dividends),
            'exit_price_per_share_before_sale_cost': exit_per_share,
            'net_exit_per_share': net_exit, 'terminal': terminal,
            'entry_price_at_diagnostic_discount_rates': prices,
            'cashflows_per_original_share': flows,
        }
    return {'rows': rows, 'horizons': horizons, 'first_cash_buffer_breach_year': floor_breach,
            'cash_failure_year': hard_failure, 'terminal_multiple': scenario['terminal_multiple']}


def reverse_growth(spec: dict, target: float, horizon: int) -> dict:
    working = spec['scenarios']['working']
    previous = None
    for point in range(81):
        growth = point / 200
        variant = copy.deepcopy(working)
        variant['growth'] = [growth] * 10
        run = simulate(spec, variant)
        value = run['horizons'][str(horizon)]['irr_after_assumed_transaction_costs_before_personal_tax']
        feasible = (run['first_cash_buffer_breach_year'] is None or run['first_cash_buffer_breach_year'] > horizon)
        if feasible and value is not None and value >= target and previous:
            lo, hi = previous[0], growth
            for _ in range(75):
                mid = (lo + hi) / 2
                variant['growth'] = [mid] * 10
                trial = simulate(spec, variant)
                result = trial['horizons'][str(horizon)]['irr_after_assumed_transaction_costs_before_personal_tax']
                if result is not None and result >= target:
                    hi = mid
                else:
                    lo = mid
            required_growth = (lo + hi) / 2
            variant['growth'] = [required_growth] * 10
            final = simulate(spec, variant)
            row = final['rows'][horizon - 1]
            breach = final['first_cash_buffer_breach_year']
            funded_to_horizon = breach is None or breach > horizon
            return {'target_irr': target, 'years': horizon, 'constant_revenue_cagr': required_growth,
                    'status': 'FUNDED_THROUGH_HORIZON' if funded_to_horizon else 'UNFUNDED_OPERATING_BUFFER',
                    'terminal_revenue': row['revenue'], 'terminal_cash_ebitda': row['cash_ebitda'],
                    'cumulative_capex': sum(x.get('maintenance_capex', 0) + x.get('growth_capex', 0) for x in final['rows'][:horizon]),
                    'cash_buffer_breach': final['first_cash_buffer_breach_year'],
                    'assumption_scope': 'Working margin, cash/tax/capex/NWC/dilution path held, constant sales growth solved. Not a management forecast.'}
        if feasible and value is not None:
            previous = (growth, value)
    return {'target_irr': target, 'years': horizon, 'constant_revenue_cagr': None,
            'status': 'NO_FUNDED_SOLUTION_IN_0_TO_40_PERCENT_SEARCH'}


def calculate(spec: dict) -> tuple[dict, list[dict]]:
    cases = {name: simulate(spec, scenario, name) for name, scenario in spec['scenarios'].items()}
    all_rows = [row for case in cases.values() for row in case['rows']]
    working = spec['scenarios']['working']
    starting_row = {
        'revenue': spec['starting']['service_revenue'],
        'cash_margin_before_equity_comp': spec['starting']['cash_margin_before_equity_comp'],
        'commercial_cost': 0, 'maintenance_capex': 50,
        'trade_nwc_ratio': spec['starting']['trade_nwc'] / spec['starting']['service_revenue'],
    }
    initial_cash = terminal_cash(starting_row, working, spec['common'])
    free_surplus = max(0, spec['starting']['available_cash'] - .10 * spec['starting']['service_revenue'])
    start_ev = spec['starting']['price'] * spec['starting']['shares'] - free_surplus + spec['starting']['debt']
    equity_value_now = spec['starting']['price'] * spec['starting']['shares']
    initial_compensation = equity_value_now * spec['common']['new_incentive_dilution_rate']
    entry_multiple = start_ev / (initial_cash['sustainable_owner_fcff'] - initial_compensation)
    sensitivities = []
    def add_variant(label: str, variant: dict, inputs: dict = spec) -> None:
        run = simulate(inputs, variant)
        sensitivities.append({'variant': label, 'five_year_irr': run['horizons']['5']['irr_after_assumed_transaction_costs_before_personal_tax'],
                              'ten_year_irr': run['horizons']['10']['irr_after_assumed_transaction_costs_before_personal_tax'],
                              'first_cash_buffer_breach_year': run['first_cash_buffer_breach_year'],
                              'cash_failure_year': run['cash_failure_year']})
    for multiple in spec['sensitivity_exit_multiples']:
        variant = copy.deepcopy(working)
        variant['terminal_multiple'] = multiple
        add_variant(f'working_exit_{multiple}x', variant)
    variant = copy.deepcopy(working)
    variant['terminal_multiple'] = entry_multiple
    add_variant('working_constant_starting_owner_cash_multiple', variant)
    variant = copy.deepcopy(spec['scenarios']['successful_scope_expansion'])
    variant['terminal_multiple'] = working['terminal_multiple']
    add_variant('successful_operations_at_working_22x_exit', variant)
    variant = copy.deepcopy(working)
    variant['maintenance_start'] *= 1.2
    variant['maintenance_revenue_floor'] *= 1.2
    add_variant('working_maintenance_20_percent_higher', variant)
    variant = copy.deepcopy(working)
    variant['trade_nwc_ratio'] = [x + .05 for x in variant['trade_nwc_ratio']]
    add_variant('working_trade_nwc_5_percentage_points_higher', variant)
    variant = copy.deepcopy(working)
    variant['cash_margin'] = [x - .03 for x in variant['cash_margin']]
    add_variant('working_cash_margin_3_percentage_points_lower', variant)
    altered = copy.deepcopy(spec)
    altered['starting']['project_cash_reserve'] = 14.503
    add_variant('working_conditional_release_of_unresolved_project_funds', copy.deepcopy(working), altered)
    altered = copy.deepcopy(spec)
    altered['common']['new_incentive_dilution_rate'] = .005
    add_variant('working_future_incentive_dilution_0_5_percent', copy.deepcopy(working), altered)
    output = {
        'model_version': spec['model_version'], 'classification': spec['classification'],
        'as_of': spec['valuation_date'], 'actual_python_runtime': platform.python_version(),
        'probabilities': None, 'portfolio_weight': None,
        'entry_price': spec['starting']['price'],
        'starting_owner_cash_diagnostic': {'initial_enterprise_value_after_buffer_and_commitment': start_ev,
                                          'terminal_basis': initial_cash,
                                          'ongoing_compensation_cash_equivalent': initial_compensation,
                                          'implied_owner_cash_multiple': entry_multiple,
                                          'scope': 'Analytical like-for-like sustainable owner-cash basis, not a quoted market multiple.'},
        'scenarios': {name: {key: value for key, value in case.items() if key != 'rows'} for name, case in cases.items()},
        'sensitivities': sensitivities,
        'reverse_operating_requirements': [reverse_growth(spec, rate, horizon) for horizon in (5, 10) for rate in spec['discount_rates_for_price_and_reverse_diagnostics']],
        'verification': {'annual_rows': len(all_rows), 'funding_cash_identity_checked': True,
                         'nonnegative_fixed_assets_checked': True, 'debt_caps_checked': True,
                         'assumption_validation_claimed': False, 'independent_validation_evidence_added': 0},
    }
    return output, all_rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', type=pathlib.Path, default=HERE / 'assumptions.json')
    parser.add_argument('--output-dir', type=pathlib.Path, default=HERE)
    args = parser.parse_args()
    raw = args.inputs.read_bytes()
    spec = json.loads(raw)
    output, rows = calculate(spec)
    output['assumptions_sha256'] = hashlib.sha256(raw).hexdigest()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / 'results.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n')
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with (args.output_dir / 'annual_paths.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({name: {h: round(data['irr_after_assumed_transaction_costs_before_personal_tax'] * 100, 3) if data['irr_after_assumed_transaction_costs_before_personal_tax'] is not None else None for h, data in case['horizons'].items()} for name, case in output['scenarios'].items()}, indent=2))


if __name__ == '__main__':
    main()
