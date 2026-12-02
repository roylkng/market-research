#!/usr/bin/env python3
"""Conditional Pricol split economics. Python standard library only.

All money is INR crore, all shares are crore, prices are INR per share.
This is a financing-feasibility and ownership model, not a statement of signed
borrowing facilities, company guidance, fair value or scenario probabilities.
Run from any directory. Inputs and deterministic outputs sit beside this file.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def irr(cashflows: list[float]) -> float:
    """Unique annual IRR for one initial negative and later nonnegative flows."""
    assert cashflows[0] < 0 and all(x >= 0 for x in cashflows[1:])
    if not any(cashflows[1:]):
        return -1.0
    def npv(r: float) -> float:
        return sum(v / (1 + r) ** t for t, v in enumerate(cashflows))
    lo, hi = -0.999999, 1.0
    while npv(hi) > 0:
        hi *= 2
    for _ in range(160):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    result = (lo + hi) / 2
    assert abs(npv(result)) < 1e-6
    return result


def project_entity(data: dict, case: dict, name: str, allocation: dict) -> list[dict]:
    g = data['model']
    p = case[name]
    opening = data['observed']['balance_2026_09_30']
    frac_d = allocation['autotech_debt_fraction'] if name == 'autotech' else 1 - allocation['autotech_debt_fraction']
    frac_c = allocation['autotech_cash_fraction'] if name == 'autotech' else 1 - allocation['autotech_cash_fraction']
    frac_w = allocation['autotech_nwc_fraction'] if name == 'autotech' else 1 - allocation['autotech_nwc_fraction']
    debt = opening['borrowings'] * frac_d
    cash = opening['cash_and_equivalents'] * frac_c
    nwc = opening['inventory_plus_receivables_less_trade_payables'] * frac_w
    shares = data['observed']['issued_shares_crore']
    initial_shares = shares
    previous_revenues = p['opening_annual_revenue_proxy']
    equity_used = 0.0
    tech_cohorts: list[float] = []
    rows = []
    for i in range(g['years']):
        year = i + 1
        revenues = p['revenue'][i]
        margins = p['ebitda_margin'][i]
        revenue = sum(revenues.values())
        ebitda_before_new_overhead = sum(revenues[s] * margins[s] for s in revenues)
        new_overhead = p['additional_standalone_overhead_year1'] * (1 + g['overhead_growth_rate']) ** i
        ebitda = ebitda_before_new_overhead - new_overhead
        separation_cash = p['separation_one_time_cash'][i]
        cash_lease = revenue * p['cash_lease_fraction']
        after_lease = ebitda - cash_lease
        next_nwc = sum(revenues[s] * p['nwc_fraction'][s] for s in revenues)
        delta_nwc = next_nwc - nwc
        maintenance_capex = revenue * p['maintenance_capex_fraction']
        if name == 'autotech':
            capacity_capex = max(0, revenue - sum(previous_revenues.values())) / p['incremental_asset_turnover']
        else:
            capacity_capex = p['announced_capacity_remaining_cash_assumption'][i]
            for s in revenues:
                capacity_capex += max(0, revenues[s] - max(previous_revenues[s], p['installed_capacity_revenue_proxy'][s])) / p['incremental_asset_turnover']
        tech_capex = p['additional_purchased_technology_cash'][i]
        capex = maintenance_capex + capacity_capex + tech_capex
        # Operating D&A proxy excludes this model's new purchased technology.
        # Technology cohorts amortize over five years, half-year in first/last.
        tech_amort = tech_capex / 10
        for age, spent in enumerate(reversed(tech_cohorts), start=1):
            if age <= 4:
                tech_amort += spent / 5
            elif age == 5:
                tech_amort += spent / 10
        da = revenue * p['operating_depreciation_fraction'] + tech_amort * g['technology_tax_deduction_fraction']
        minimum_cash = revenue * g['minimum_cash_fraction']
        mandatory_repay = debt * g['scheduled_amortization_fraction']
        available_draw = max(0, p['gross_debt_ceiling'] - (debt - mandatory_repay))

        def financing(draw: float) -> tuple[float, float, float]:
            # All opening debt and the full new draw bear a full year's interest.
            # No assumed credit from repayment timing or interest on idle cash.
            interest = (debt + draw) * p['interest_rate']
            tax = max(0, after_lease - separation_cash - da - interest) * g['tax_rate']
            end_cash = cash + after_lease - separation_cash - tax - interest - delta_nwc - capex - mandatory_repay + draw
            return end_cash, interest, tax

        if financing(0)[0] >= minimum_cash:
            draw = 0.0
        elif financing(available_draw)[0] < minimum_cash:
            draw = available_draw
        else:
            lo, hi = 0.0, available_draw
            for _ in range(100):
                mid = (lo + hi) / 2
                if financing(mid)[0] < minimum_cash:
                    lo = mid
                else:
                    hi = mid
            draw = hi
        before_equity, interest, tax = financing(draw)
        equity_net_needed = max(0, minimum_cash - before_equity)
        gross_equity = min(max(0, p['gross_equity_cash_ceiling'] - equity_used), equity_net_needed / (1 - g['issuance_fee_fraction']))
        equity_fees = gross_equity * g['issuance_fee_fraction']
        equity_net = gross_equity - equity_fees
        new_shares = gross_equity / p['hypothetical_issue_price']
        shares += new_shares
        equity_used += gross_equity
        pre_sweep_cash = before_equity + equity_net
        debt_after_scheduled = debt - mandatory_repay + draw
        sweep = min(debt_after_scheduled, max(0, pre_sweep_cash - minimum_cash))
        debt_end = debt_after_scheduled - sweep
        cash_after_sweep = pre_sweep_cash - sweep
        dividend = max(0, cash_after_sweep - minimum_cash) * g['surplus_dividend_fraction'] if year >= g['first_dividend_year'] else 0.0
        cash_end = cash_after_sweep - dividend
        shortfall = max(0, minimum_cash - cash_end)
        cash_reconciled = cash + after_lease - separation_cash - tax - interest - delta_nwc - capex - mandatory_repay + draw + equity_net - sweep - dividend
        assert abs(cash_end - cash_reconciled) < 1e-7
        assert abs(debt_end - (debt + draw - mandatory_repay - sweep)) < 1e-7
        assert debt_end <= p['gross_debt_ceiling'] + 1e-7
        assert equity_used <= p['gross_equity_cash_ceiling'] + 1e-7
        assert shares >= initial_shares and all(math.isfinite(x) for x in [cash_end, debt_end, shares])
        rows.append({
            'case': case['name'], 'allocation': allocation['name'], 'entity': name,
            'year': year, 'period_end': f'{2026 + year}-12-01',
            'revenue_autotech': revenues.get('dicvs', 0),
            'revenue_acfms': revenues.get('acfms', 0), 'revenue_polymer': revenues.get('polymer', 0),
            'revenue': revenue, 'ebitda_before_new_overhead': ebitda_before_new_overhead,
            'additional_standalone_overhead': new_overhead, 'separation_one_time_cash': separation_cash,
            'ebitda': ebitda, 'cash_lease': cash_lease,
            'ebitda_after_cash_lease': after_lease, 'depreciation_tax_proxy': da,
            'opening_cash': cash, 'opening_debt': debt, 'opening_nwc': nwc,
            'closing_nwc': next_nwc, 'incremental_nwc': delta_nwc,
            'cash_tax': tax, 'cash_interest': interest,
            'maintenance_capex': maintenance_capex, 'capacity_capex': capacity_capex,
            'additional_technology_capex': tech_capex, 'total_capex': capex,
            'cash_before_financing': after_lease - separation_cash - tax - interest - delta_nwc - capex,
            'scheduled_debt_repayment': mandatory_repay, 'debt_draw': draw,
            'additional_debt_repayment': sweep, 'closing_debt': debt_end,
            'gross_equity_raised': gross_equity, 'equity_fees': equity_fees,
            'net_equity_raised': equity_net, 'equity_raised_cumulative': equity_used,
            'hypothetical_issue_price': p['hypothetical_issue_price'],
            'new_shares_crore': new_shares, 'shares_crore': shares,
            'legacy_ownership_fraction': initial_shares / shares,
            'dividend_cash': dividend, 'dividend_per_original_share': dividend / shares,
            'closing_cash': cash_end, 'minimum_cash': minimum_cash,
            'funding_policy_shortfall': shortfall,
            'funding_plan_feasible': shortfall < 1e-6,
        })
        cash, debt, nwc = cash_end, debt_end, next_nwc
        previous_revenues = revenues
        tech_cohorts.append(tech_capex)
        if shortfall >= 1e-6:
            break  # No fictional continuation funded by negative cash.
    return rows


def valuation(data: dict, entities: dict, years: int, multiples: dict) -> dict:
    if any(len(rows) < years or not rows[years - 1]['funding_plan_feasible'] for rows in entities.values()):
        return {'years': years, 'multiples': multiples, 'status': 'FUNDING_PLAN_EXHAUSTED', 'annual_irr': None, 'terminal_per_original_share': None}
    terminals = {}
    cashflows = [-data['observed']['price_inr']] + [0.0] * years
    for entity, rows in entities.items():
        end = rows[years - 1]
        enterprise_value = multiples[entity] * end['ebitda_after_cash_lease']
        equity_value = max(0, enterprise_value - end['closing_debt'] + end['closing_cash'])
        per_original_share = equity_value / end['shares_crore']
        # One original Pricol share receives one share in each entity, then is
        # diluted without following its rights. Dividends use each year's count.
        for y in range(years):
            cashflows[y + 1] += rows[y]['dividend_per_original_share']
        cashflows[-1] += per_original_share
        terminals[entity] = {
            'enterprise_value': enterprise_value, 'equity_value': equity_value,
            'per_original_share': per_original_share,
            'fully_diluted_shares_crore': end['shares_crore'],
            'legacy_ownership_fraction': end['legacy_ownership_fraction'],
            'gross_equity_raised_cumulative': end['equity_raised_cumulative'],
            'closing_net_debt': end['closing_debt'] - end['closing_cash'],
            'revenue': end['revenue'], 'ebitda_after_cash_lease': end['ebitda_after_cash_lease'],
        }
    terminal = sum(x['per_original_share'] for x in terminals.values())
    dividends = sum(cashflows[1:]) - terminal
    return {
        'years': years, 'status': 'CONDITIONALLY_FEASIBLE', 'multiples': multiples,
        'terminal_per_original_share': terminal, 'cumulative_dividends_per_original_share': dividends,
        'annual_irr': irr(cashflows), 'cashflows': cashflows, 'entities': terminals,
        'terminal_share_of_undiscounted_receipts': terminal / sum(cashflows[1:]),
    }


def main() -> None:
    raw = (ROOT / 'inputs.json').read_bytes()
    data = json.loads(raw)
    obs = data['observed']
    b = obs['balance_2026_09_30']
    market_cap = obs['issued_shares_crore'] * obs['price_inr']
    net_debt = b['borrowings'] - b['cash_and_equivalents']
    ev = market_cap + net_debt
    group_lease_proxy = obs['h1_2027']['revenue'] * 2 * data['model']['blended_current_cash_lease_fraction']
    annualized_h1_ebitda = 2 * (obs['h1_2027']['pbt'] + obs['h1_2027']['finance'] + obs['h1_2027']['da'] - obs['h1_2027']['other_income'])
    fy26_operating_ebitda = obs['fy2026']['pbt'] + obs['fy2026']['finance'] + obs['fy2026']['da'] - obs['fy2026']['other_income']
    fy26_lease_proxy = obs['fy2026']['revenue'] * data['model']['blended_current_cash_lease_fraction']
    current_mult_h1 = ev / (annualized_h1_ebitda - group_lease_proxy)
    current_mult_fy26 = ev / (fy26_operating_ebitda - fy26_lease_proxy)
    transaction_price = obs['secondary_transaction']['maximum_consideration_cr'] / obs['secondary_transaction']['shares_sold_crore']
    residual_price = obs['price_inr'] - transaction_price
    result = {
        'model_version': 1, 'input_sha256': hashlib.sha256(raw).hexdigest(),
        'status': 'AUTHOR_CALCULATION_NOT_INDEPENDENT_VALIDATION',
        'currency': 'INR crore, except share prices and per-share receipts in INR',
        'observed_bridge': {
            'market_cap': market_cap, 'borrowings_less_cash_before_leases': net_debt,
            'cash_rent_basis_enterprise_value': ev,
            'secondary_maximum_per_share_proxy': transaction_price,
            'retained_residual_per_share_proxy': residual_price,
            'retained_residual_equity_value_proxy': residual_price * obs['issued_shares_crore'],
            'company_primary_cash_from_secondary_sale': 0,
            'fy26_operating_ebitda_excluding_other_income': fy26_operating_ebitda,
            'annualized_h1_operating_ebitda_excluding_other_income': annualized_h1_ebitda,
            'current_multiple_on_h1_annualized_after_cash_lease_proxy': current_mult_h1,
            'current_multiple_on_fy26_after_cash_lease_proxy': current_mult_fy26,
            'h1_cfo_less_cash_capex_lease_principal_and_finance_cost': obs['h1_2027']['cfo'] - obs['h1_2027']['cash_ppe'] - obs['h1_2027']['cash_capital_adjustment'] - obs['h1_2027']['lease_principal'] - obs['h1_2027']['finance_cash'],
        }, 'cases': {}, 'sensitivities': [],
    }
    all_rows = []
    default_allocation = data['allocations'][0]
    for case in data['cases']:
        entities = {n: project_entity(data, case, n, default_allocation) for n in ('autotech', 'retained')}
        all_rows.extend(row for rows in entities.values() for row in rows)
        case_result = {'funding': {}, 'horizons': {}}
        for entity, rows in entities.items():
            case_result['funding'][entity] = {
                'last_model_year': rows[-1]['year'],
                'funding_plan_feasible': rows[-1]['funding_plan_feasible'],
                'peak_closing_debt': max(r['closing_debt'] for r in rows),
                'gross_equity_raised': sum(r['gross_equity_raised'] for r in rows),
                'additional_technology_cash': sum(r['additional_technology_capex'] for r in rows),
                'total_capex': sum(r['total_capex'] for r in rows),
                'funding_policy_shortfall': rows[-1]['funding_policy_shortfall'],
            }
        for years in (5, 10):
            grid = []
            for am in data['terminal_multiple_grid']['autotech']:
                for rm in data['terminal_multiple_grid']['retained']:
                    grid.append(valuation(data, entities, years, {'autotech': am, 'retained': rm}))
            case_result['horizons'][str(years)] = {
                'central_illustration': valuation(data, entities, years, data['terminal_central_illustration']),
                'grid': grid,
                'current_h1_multiple_retained': valuation(data, entities, years, {'autotech': current_mult_h1, 'retained': current_mult_h1}),
                'current_fy26_multiple_retained': valuation(data, entities, years, {'autotech': current_mult_fy26, 'retained': current_mult_fy26}),
            }
        result['cases'][case['name']] = case_result
    working = next(c for c in data['cases'] if c['name'] == 'working')
    # Each sensitivity changes one stated axis, except the explicitly labelled
    # paired allocation tests. None is a probability-weighted investment call.
    sensitivity_cases = []
    for allocation in data['allocations'][1:]:
        sensitivity_cases.append((f"allocation_{allocation['name']}", copy.deepcopy(working), allocation))
    for scale in data['sensitivity']['technology_cash_scales']:
        case = copy.deepcopy(working)
        case['autotech']['additional_purchased_technology_cash'] = [v * scale for v in case['autotech']['additional_purchased_technology_cash']]
        sensitivity_cases.append((f'technology_cash_{scale:g}x', case, default_allocation))
    for scale in data['sensitivity']['issue_price_scales']:
        case = copy.deepcopy(working)
        for name in ('autotech', 'retained'):
            case[name]['hypothetical_issue_price'] *= scale
        sensitivity_cases.append((f'issue_price_{scale:g}x', case, default_allocation))
    case = copy.deepcopy(working)
    for name in ('autotech', 'retained'):
        for segment in case[name]['nwc_fraction']:
            case[name]['nwc_fraction'][segment] += .05
    sensitivity_cases.append(('working_capital_plus_5_percentage_points', case, default_allocation))
    case = copy.deepcopy(working)
    for name in ('autotech', 'retained'):
        for year in case[name]['ebitda_margin']:
            for segment in year:
                year[segment] -= .02
    sensitivity_cases.append(('operating_margin_minus_2_percentage_points', case, default_allocation))
    case = copy.deepcopy(working)
    for name in ('autotech', 'retained'):
        case[name]['gross_equity_cash_ceiling'] = 0
    sensitivity_cases.append(('no_new_primary_equity', case, default_allocation))
    for label, case, allocation in sensitivity_cases:
        case['name'] = label
        entities = {n: project_entity(data, case, n, allocation) for n in ('autotech', 'retained')}
        all_rows.extend(row for rows in entities.values() for row in rows)
        result['sensitivities'].append({
            'name': label,
            'funding_policy_shortfall': {n: rows[-1]['funding_policy_shortfall'] for n, rows in entities.items()},
            'five_year': valuation(data, entities, 5, data['terminal_central_illustration']),
            'ten_year': valuation(data, entities, 10, data['terminal_central_illustration']),
        })
    # No universal hurdle. These are investor-selectable receipt discount rates.
    working_cf = result['cases']['working']['horizons']['10']['central_illustration'].get('cashflows')
    result['price_sensitivity_working'] = []
    if working_cf:
        for rate in data['sensitivity']['illustrative_required_returns']:
            pv = sum(v / (1 + rate) ** t for t, v in enumerate(working_cf) if t)
            result['price_sensitivity_working'].append({'illustrative_return': rate, 'receipt_present_value_per_original_share': pv})
        w = result['cases']['working']['horizons']['10']['central_illustration']
        a, r = w['entities']['autotech'], w['entities']['retained']
        result['reverse_working_terminal_autotech_multiple'] = []
        for rate in data['sensitivity']['illustrative_required_returns']:
            dividends = working_cf[1:].copy()
            dividends[-1] -= w['terminal_per_original_share']
            future_dividends = sum(v * (1 + rate) ** (10 - t) for t, v in enumerate(dividends, start=1))
            target_terminal = obs['price_inr'] * (1 + rate) ** 10 - future_dividends
            required_a_equity = (target_terminal - r['per_original_share']) * a['fully_diluted_shares_crore']
            required_a_multiple = (required_a_equity + a['closing_net_debt']) / a['ebitda_after_cash_lease']
            result['reverse_working_terminal_autotech_multiple'].append({'illustrative_return': rate, 'retained_multiple_held_at': data['terminal_central_illustration']['retained'], 'required_autotech_multiple': required_a_multiple})
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    with (ROOT / 'annual_ledger.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    grid_rows = []
    for name, case in result['cases'].items():
        for horizon, h in case['horizons'].items():
            for v in h['grid']:
                multiples = v.get('multiples', {})
                grid_rows.append({'case': name, 'years': int(horizon),
                                  'autotech_multiple': multiples.get('autotech'),
                                  'retained_multiple': multiples.get('retained'),
                                  'status': v['status'], 'annual_irr': v['annual_irr'],
                                  'terminal_per_original_share': v['terminal_per_original_share'],
                                  'dividends_per_original_share': v.get('cumulative_dividends_per_original_share')})
    with (ROOT / 'valuation_grid.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(grid_rows[0]))
        writer.writeheader()
        writer.writerows(grid_rows)
    print(json.dumps({'rows': len(all_rows), 'input_sha256': result['input_sha256'], 'observed_bridge': result['observed_bridge'], 'cases': {k: {'funding': v['funding'], 'irr_5y': v['horizons']['5']['central_illustration']['annual_irr'], 'irr_10y': v['horizons']['10']['central_illustration']['annual_irr']} for k, v in result['cases'].items()}}, indent=2))


if __name__ == '__main__':
    main()
