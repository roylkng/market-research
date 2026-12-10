#!/usr/bin/env python3
"""Pricol capital pacing extension. Monetary values INR crore, shares crore.

The annual accounting function is adapted from the frozen 2 December model.
The only cash-engine change is an explicit prohibition on new debt draws for
one counterfactual. New pacing, cost and valuation conventions are below.
No financing cap, return or capital policy is a company commitment.
"""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]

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
        available_draw = max(0, p['gross_debt_ceiling'] - (debt - mandatory_repay)) if p.get('new_debt_draws', True) else 0.0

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
            'year': year, 'period_end': f'{2026 + year}-12-10',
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
            'cash_balance_below_zero': max(0.0, -cash_end),
            'new_debt_draws_permitted': p.get('new_debt_draws', True),
            'funding_plan_feasible': shortfall < 1e-6,
        })
        cash, debt, nwc = cash_end, debt_end, next_nwc
        previous_revenues = revenues
        tech_cohorts.append(tech_capex)
        if shortfall >= 1e-6:
            break  # No fictional continuation funded by negative cash.
    return rows


def interpolate(values: list[float], business_year: float) -> float:
    left = int(math.floor(business_year))
    if left >= len(values) - 1:
        return values[-1]
    fraction = business_year - left
    return values[left] + fraction * (values[left + 1] - values[left])


def case_for_scenario(data: dict, scenario: dict) -> dict:
    case = copy.deepcopy(data['base_case'])
    case['name'] = scenario['name']
    if scenario.get('operating_policy') == 'flat_revenue_preserve_retained_program':
        for entity in ('autotech', 'retained'):
            p = case[entity]
            p['revenue'] = [copy.deepcopy(p['opening_annual_revenue_proxy']) for _ in range(10)]
            p['ebitda_margin'] = [copy.deepcopy(p['ebitda_margin'][0]) for _ in range(10)]
            if not scenario['new_primary_equity']:
                p['gross_equity_cash_ceiling'] = 0
            p['new_debt_draws'] = True
            p['business_clock'] = [0.0] * 10
            if entity == 'autotech':
                p['additional_purchased_technology_cash'] = [.005 * sum(p['opening_annual_revenue_proxy'].values())] * 10
            # Retained450crprogram remains payable275/150/25. No cash is
            # recovered from already spent investment or assumed asset sales.
        return case
    for entity, original_years in (('autotech', 4), ('retained', 3)):
        p = case[entity]
        base = data['base_case'][entity]
        extended = scenario[entity + '_phase_years']
        clocks = [min(y, extended) * original_years / extended + max(0, y - extended) for y in range(1, 11)]
        segments = list(base['opening_annual_revenue_proxy'])
        p['revenue'] = [
            {segment: interpolate([base['opening_annual_revenue_proxy'][segment]] + [r[segment] for r in base['revenue']], t) for segment in segments}
            for t in clocks
        ]
        p['ebitda_margin'] = [
            {segment: interpolate([base['ebitda_margin'][0][segment]] + [r[segment] for r in base['ebitda_margin']], t) + scenario['margin_change'] for segment in segments}
            for t in clocks
        ]
        spending_key = 'additional_purchased_technology_cash' if entity == 'autotech' else 'announced_capacity_remaining_cash_assumption'
        initial = base[spending_key][:original_years]
        cumulative = [0.0]
        for amount in initial:
            cumulative.append(cumulative[-1] + amount)
        paced_spend = []
        initial_program_paid = []
        previous = 0.0
        for y in range(1, 11):
            progress = min(y, extended) * original_years / extended
            total = interpolate(cumulative, progress)
            amount = total - previous
            initial_program_paid.append(amount)
            # Delaying investment does not postpone recurring refresh. Keep the
            # original calendar-year5 start, even while initial spend continues.
            if entity == 'autotech' and y > 4:
                amount += sum(p['revenue'][y - 1].values()) * .005
            paced_spend.append(amount)
            previous = total
        p[spending_key] = paced_spend
        p['new_debt_draws'] = scenario['new_debt_draws']
        if not scenario['new_primary_equity']:
            p['gross_equity_cash_ceiling'] = 0
        p['business_clock'] = clocks
        # The initial envelopes are preserved, not removed to create returns.
        assert math.isclose(sum(initial_program_paid[:extended]), sum(initial), abs_tol=1e-9)
    return case


def value(data: dict, entities: dict, horizon: int, multiples: dict, surplus_only: bool = True) -> dict:
    if any(len(rows) < horizon or not rows[horizon - 1]['funding_plan_feasible'] for rows in entities.values()):
        return {'status': 'FUNDING_POLICY_EXHAUSTED', 'annual_irr': None, 'horizon_years': horizon,
                'interpretation': 'This operating and financing policy stops. Not an assertion of default, liquidation loss or an observed lender refusal.'}
    cost = data['model']
    cf = [-data['observed']['price_inr'] * (1 + cost['entry_cost_fraction'])] + [0.0] * horizon
    terminal = 0.0
    detail = {}
    for entity, rows in entities.items():
        end = rows[horizon - 1]
        for i in range(horizon):
            cf[i + 1] += rows[i]['dividend_per_original_share']
        added_cash = max(0.0, end['closing_cash'] - end['minimum_cash']) if surplus_only else end['closing_cash']
        equity = max(0.0, multiples[entity] * end['ebitda_after_cash_lease'] - end['closing_debt'] + added_cash)
        receipt = equity / end['shares_crore'] * (1 - cost['exit_cost_fraction'])
        terminal += receipt
        detail[entity] = {'terminal_equity_before_exit_cost': equity, 'terminal_added_cash': added_cash,
                          'terminal_per_original_share_after_exit_cost': receipt, 'closing_debt': end['closing_debt'],
                          'fully_diluted_shares_crore': end['shares_crore'], 'legacy_ownership_fraction': end['legacy_ownership_fraction'],
                          'revenue': end['revenue'], 'ebitda_after_cash_lease': end['ebitda_after_cash_lease']}
    cf[-1] += terminal
    return {'status': 'CONDITIONALLY_FEASIBLE', 'horizon_years': horizon, 'multiples': multiples,
            'surplus_only_terminal_cash': surplus_only, 'annual_irr': irr(cf), 'cashflows': cf,
            'terminal_per_original_share_after_exit_cost': terminal,
            'dividends_per_original_share': sum(cf[1:]) - terminal,
            'terminal_share_of_undiscounted_receipts': terminal / sum(cf[1:]), 'entities': detail,
            'illustrative_receipt_values': {
                str(rate): sum(v / (1 + rate) ** y for y, v in enumerate(cf) if y) / (1 + cost['entry_cost_fraction'])
                for rate in (.08, .10, .12, .15)}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, default=ROOT)
    args = parser.parse_args()
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    raw = (ROOT / 'inputs.json').read_bytes()
    data = json.loads(raw)
    for source in ('input', 'calculator'):
        path = REPO / data['prior_' + source + '_path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == data['prior_' + source + '_sha256'], path
    obs = data['observed']
    opening = obs['balance_2026_09_30']
    market_cap = obs['price_inr'] * obs['issued_shares_crore']
    ev = market_cap + opening['borrowings'] - opening['cash_and_equivalents']
    annualized_h1_op_ebitda = 2 * (obs['h1_2027']['pbt'] + obs['h1_2027']['finance'] + obs['h1_2027']['da'] - obs['h1_2027']['other_income'])
    h1_multiple = ev / (annualized_h1_op_ebitda - 2 * obs['h1_2027']['revenue'] * data['model']['blended_current_cash_lease_fraction'])
    fy_ebitda = obs['fy2026']['pbt'] + obs['fy2026']['finance'] + obs['fy2026']['da'] - obs['fy2026']['other_income']
    fy_multiple = ev / (fy_ebitda - obs['fy2026']['revenue'] * data['model']['blended_current_cash_lease_fraction'])
    conventions = dict(data['terminal_conventions'])
    conventions['retain_current_h1_blended'] = {'autotech': h1_multiple, 'retained': h1_multiple}
    conventions['retain_current_fy26_blended'] = {'autotech': fy_multiple, 'retained': fy_multiple}
    answer = {'version': 4, 'input_sha256': hashlib.sha256(raw).hexdigest(),
              'calculation_kind': 'DEPENDENT_CAPITAL_POLICY_SCENARIOS_NO_NEW_INDEPENDENT_MARKET_TEST',
              'price_reference': obs['price_session'], 'price_inr': obs['price_inr'],
              'entry_and_exit_costs': {'entry': data['model']['entry_cost_fraction'], 'exit': data['model']['exit_cost_fraction']},
              'market_cap': market_cap, 'current_h1_blended_multiple': h1_multiple,
              'current_fy26_blended_multiple': fy_multiple, 'cases': {}}
    all_rows = []
    for spec in data['scenarios']:
        case = case_for_scenario(data, spec)
        entities = {entity: project_entity(data, case, entity, data['allocation']) for entity in ('autotech', 'retained')}
        for entity, rows in entities.items():
            for row in rows:
                row['business_clock'] = case[entity]['business_clock'][row['year'] - 1]
                if not spec['new_debt_draws']:
                    assert row['debt_draw'] == 0
                if not spec['new_primary_equity']:
                    assert row['gross_equity_raised'] == 0
            all_rows.extend(rows)
        result = {'description': spec['description'], 'funding': {}, 'horizons': {}}
        for entity, rows in entities.items():
            end = rows[-1]
            result['funding'][entity] = {
                'last_model_year': end['year'], 'feasible_through_last_year': end['funding_plan_feasible'],
                'policy_shortfall': end['funding_policy_shortfall'], 'cash_balance_below_zero': end['cash_balance_below_zero'],
                'peak_closing_debt': max(r['closing_debt'] for r in rows), 'gross_debt_draws': sum(r['debt_draw'] for r in rows),
                'gross_primary_equity': sum(r['gross_equity_raised'] for r in rows),
                'final_legacy_ownership_fraction': end['legacy_ownership_fraction'], 'final_cash': end['closing_cash'],
                'initial_program_schedule': case[entity]['additional_purchased_technology_cash'] if entity == 'autotech' else case[entity]['announced_capacity_remaining_cash_assumption'],
                'total_capex': sum(r['total_capex'] for r in rows), 'total_technology_cash': sum(r['additional_technology_capex'] for r in rows),
                'total_cash_tax': sum(r['cash_tax'] for r in rows), 'total_interest': sum(r['cash_interest'] for r in rows),
                'total_incremental_nwc': sum(r['incremental_nwc'] for r in rows)}
        for horizon in (5, 10):
            result['horizons'][str(horizon)] = {label: value(data, entities, horizon, multiples) for label, multiples in conventions.items()}
            result['horizons'][str(horizon)]['central_all_cash_diagnostic'] = value(data, entities, horizon, conventions['central_illustration'], surplus_only=False)
        answer['cases'][spec['name']] = result
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / 'results.json').write_text(json.dumps(answer, indent=2, allow_nan=False) + '\n')
    with (args.output_dir / 'annual-ledger.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    print(json.dumps({'cases': {name: {'funding': value['funding'],
                                      'central_5y': value['horizons']['5']['central_illustration']['annual_irr'],
                                      'central_10y': value['horizons']['10']['central_illustration']['annual_irr']}
                               for name, value in answer['cases'].items()}, 'annual_rows': len(all_rows)}, indent=2))


if __name__ == '__main__':
    main()

