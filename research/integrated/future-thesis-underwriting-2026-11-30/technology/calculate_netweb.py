#!/usr/bin/env python3
"""Deterministic, funded discretionary scenarios. All amounts are INR crore.

Run from any directory. This program uses only the Python standard library.
It does not fit historical returns, attach probabilities, or claim validation.
"""
import copy
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / 'netweb_assumptions.json').read_text())
R, C = A['reference'], A['common']


def simulate(spec):
    ordinary = R['normalized_ordinary_revenue_base_assumption']
    cash = R['available_cash']
    debt = R['initial_debt_including_leases']
    nwc = R['initial_operating_nwc']
    restricted = R['initial_restricted_cash']
    shares = R['diluted_shares_crore']
    rows = []
    for index, growth in enumerate(spec['ordinary_growth']):
        year = index + 1
        ordinary *= 1 + growth
        revenue = ordinary + spec['residual_old_project_revenue'][index]
        ebitda = revenue * spec['ebitda_margin'][index]
        da = revenue * spec['da_fraction_revenue']
        ebit = ebitda - da
        nopat = ebit * (1 - C['tax_rate'])
        # Existing debt is conservatively charged for a whole annual period.
        # Any new borrowings occur at period end and earn no free initial interest.
        interest = debt * C['interest_rate']
        cash_tax = max(0.0, ebit - interest) * C['tax_rate']
        levered_profit = ebit - interest - cash_tax
        new_nwc = revenue * spec['operating_nwc_days'][index] / 365 + spec['additional_delayed_project_nwc'][index]
        new_restricted = max(spec['restricted_cash_floor'][index], revenue * spec['restricted_cash_fraction_revenue'])
        delta_nwc = new_nwc - nwc
        delta_restricted = new_restricted - restricted
        capex = revenue * spec['capex_fraction_revenue']
        cash_generated = levered_profit + da - capex - delta_nwc - delta_restricted
        cash_before_finance = cash + cash_generated
        minimum_cash = revenue * C['minimum_cash_fraction_revenue']
        capacity = max(C['debt_capacity_floor'], ebitda * C['debt_capacity_ebitda_multiple'])
        debt_draw = min(max(0.0, minimum_cash - cash_before_finance), max(0.0, capacity - debt))
        cash_after_debt = cash_before_finance + debt_draw
        debt += debt_draw
        net_equity_needed = max(0.0, minimum_cash - cash_after_debt)
        gross_equity_raise = net_equity_needed / (1 - C['new_equity_issue_cost_fraction'])
        issue_price = R['price'] * spec['new_equity_issue_price_fraction_reference']
        new_shares = gross_equity_raise / issue_price
        shares += new_shares
        cash_after_equity = cash_after_debt + net_equity_needed
        debt_repaid = min(debt, max(0.0, cash_after_equity - minimum_cash))
        debt -= debt_repaid
        cash = cash_after_equity - debt_repaid
        # No dividend is modeled. Retained cash is valued only at the exit.
        nwc, restricted = new_nwc, new_restricted
        balance_check = cash - (rows[-1]['cash'] if rows else R['available_cash']) - cash_generated - debt_draw - net_equity_needed + debt_repaid
        if abs(balance_check) > 1e-7 or cash < minimum_cash - 1e-7 or debt < -1e-7:
            raise ArithmeticError('Funding waterfall does not reconcile')
        rows.append(dict(year=year, ordinary_revenue=ordinary, old_project_revenue=spec['residual_old_project_revenue'][index], revenue=revenue,
                         ebitda=ebitda, da=da, ebit=ebit, nopat=nopat, interest=interest, cash_tax=cash_tax, levered_profit=levered_profit,
                         capex=capex, operating_nwc=nwc, change_operating_nwc=delta_nwc, restricted_cash=restricted,
                         change_restricted_cash=delta_restricted, cash_generated=cash_generated, cash_before_finance=cash_before_finance,
                         debt_capacity=capacity, debt_draw=debt_draw, gross_equity_raise=gross_equity_raise,
                         equity_issue_fees=gross_equity_raise-net_equity_needed, new_shares_crore=new_shares, debt_repaid=debt_repaid,
                         cash=cash, debt=debt, shares_crore=shares, minimum_cash=minimum_cash,
                         cumulative_dilution=shares/R['diluted_shares_crore']-1))
    return rows


def valuation(row, multiple, reference_price=None):
    enterprise = row['nopat'] * multiple
    surplus_cash = max(0.0, row['cash'] - row['minimum_cash'])
    equity = max(0.0, enterprise + surplus_cash - row['debt'])
    price = equity / row['shares_crore']
    reference_price = R['price'] if reference_price is None else reference_price
    annual_return = (price/reference_price)**(1/row['year']) - 1
    return dict(year=row['year'], operating_earnings_multiple=multiple, terminal_enterprise_value=enterprise, terminal_surplus_cash=surplus_cash,
                terminal_equity_value=equity, terminal_share_price=price, annualized_shareholder_return=annual_return,
                entry_values_by_chosen_return={str(rate):price/(1+rate)**row['year'] for rate in C['valuation_rates_for_sensitivity_only']})


reference_market_cap = R['price'] * R['diluted_shares_crore']
reference_operating_cash_reserve = C['minimum_cash_fraction_revenue'] * R['fy27_total_revenue_management_target']
reference_ev = reference_market_cap + R['initial_debt_including_leases'] - max(0.0,R['available_cash']-reference_operating_cash_reserve)
reference_nopat = R['fy27_total_revenue_management_target'] * (R['entry_reference_ebitda_margin_assumption']-R['entry_reference_da_margin_assumption']) * (1-C['tax_rate'])
entry_multiple = reference_ev/reference_nopat


def solve_growth(horizon, required_return, multiple):
    """Solve first-five-year ordinary CAGR, then hold years 6-10 at 15%.

    Uses the working funding assumptions and working margins. Values are neither
    consensus forecasts nor probabilities. 100% first-five-year growth is the
    upper search bound and is not an assumed attainable operating outcome.
    """
    lo, hi = -0.20, 1.0
    def at_rate(rate):
        spec = copy.deepcopy(A['scenarios']['working'])
        spec['ordinary_growth'][:5] = [rate]*5
        rows = simulate(spec)
        return rows, valuation(rows[horizon-1], multiple)['annualized_shareholder_return']
    low_rows, low_achieved = at_rate(lo)
    high_rows, high_achieved = at_rate(hi)
    if not low_achieved <= required_return <= high_achieved:
        return dict(status='out_of_bounds',horizon=horizon,selected_annual_return=required_return,exit_multiple=multiple,
                    tested_growth_bounds=[lo,hi],achieved_return_bounds=[low_achieved,high_achieved],
                    required_first_five_year_ordinary_cagr=None)
    for _ in range(100):
        mid = (lo+hi)/2
        _, achieved = at_rate(mid)
        if achieved < required_return:
            lo = mid
        else:
            hi = mid
    rate = (lo+hi)/2
    rows, achieved = at_rate(rate)
    row = rows[horizon-1]
    if abs(achieved-required_return)>1e-9:
        raise ArithmeticError('Reverse valuation failed to meet its target')
    return dict(status='solved',horizon=horizon, selected_annual_return=required_return, achieved_annual_return=achieved, exit_multiple=multiple,
                required_first_five_year_ordinary_cagr=rate, years_six_to_ten_growth=0.15,
                terminal_revenue=row['revenue'], terminal_nopat=row['nopat'],
                gross_equity_raised=sum(x['gross_equity_raise'] for x in rows[:horizon]),
                terminal_shares_crore=row['shares_crore'])


output = {'case_kind': A['case_kind'], 'price_date': A['price_date'], 'reference_price': R['price'],
          'time_convention': A['time_convention'], 'probabilities': None,
          'reference_market_cap_diluted': reference_market_cap, 'reference_enterprise_value': reference_ev,
          'reference_operating_cash_reserve':reference_operating_cash_reserve,
          'reference_annual_nopat_assumption': reference_nopat,
          'reference_implied_operating_earnings_multiple': entry_multiple,
          'scenarios': {}, 'reverse_valuation': [], 'sensitivities': [], 'capex_sensitivities':[]}

csv_rows = []
for name, spec in A['scenarios'].items():
    rows = simulate(spec)
    output['scenarios'][name] = {
        'description': spec['description'], 'annual_cash_bridge': rows,
        'total_equity_raised': sum(r['gross_equity_raise'] for r in rows),
        'exit_valuation': [valuation(rows[h-1], spec['terminal_operating_earnings_multiple']) for h in (5,10)],
        'no_multiple_compression': [valuation(rows[h-1], entry_multiple) for h in (5,10)]}
    csv_rows.extend({'scenario':name, **row} for row in rows)
for horizon in (5,10):
    for rate in (0.0,0.10,0.12,0.15):
        for multiple in (30.0,40.0,entry_multiple):
            output['reverse_valuation'].append(solve_growth(horizon,rate,multiple))

# Resolve concrete remaining uncertainties, without choosing a best-fitting case.
for residual in (0.0,300.0,600.0):
    for base_revenue in (2000.0,2400.0,2800.0):
        original_base = R['normalized_ordinary_revenue_base_assumption']
        R['normalized_ordinary_revenue_base_assumption'] = base_revenue
        spec=copy.deepcopy(A['scenarios']['working'])
        spec['residual_old_project_revenue'][0]=residual
        rows=simulate(spec)
        output['sensitivities'].append({'ordinary_revenue_base':base_revenue,'one_time_residual':residual,
                                        'valuation':[valuation(rows[h-1],30) for h in (5,10)],
                                        'gross_equity_raised':sum(row['gross_equity_raise'] for row in rows)})
        R['normalized_ordinary_revenue_base_assumption']=original_base

for name in ('working','success'):
    for capex_rate in (0.02,0.03):
        spec=copy.deepcopy(A['scenarios'][name])
        spec['capex_fraction_revenue']=capex_rate
        rows=simulate(spec)
        output['capex_sensitivities'].append({'scenario':name,'all_in_capex_fraction_revenue':capex_rate,
                                            'valuation':[valuation(rows[h-1],spec['terminal_operating_earnings_multiple']) for h in (5,10)],
                                            'gross_equity_raised':sum(row['gross_equity_raise'] for row in rows)})

(HERE/'netweb_scenario_results.json').write_text(json.dumps(output,indent=2)+'\n')
with (HERE/'netweb_annual_cash_bridge.csv').open('w',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(csv_rows[0]))
    writer.writeheader()
    writer.writerows(csv_rows)
table=['# Netweb funded scenario calculation','',f'Reference: ₹{R["price"]:,.2f}, 27 November 2026. Discretionary assumptions, no assigned probabilities.','',
       '| Path | Year 5 revenue, ₹cr | Year 5 share value | 5-year annual return | Year 10 revenue, ₹cr | Year 10 share value | 10-year annual return | New equity, ₹cr |',
       '|---|---:|---:|---:|---:|---:|---:|---:|']
for name,data in output['scenarios'].items():
    a,b=data['exit_valuation']
    rows=data['annual_cash_bridge']
    table.append(f'| {name} | {rows[4]["revenue"]:,.0f} | ₹{a["terminal_share_price"]:,.0f} | {a["annualized_shareholder_return"]:.1%} | {rows[9]["revenue"]:,.0f} | ₹{b["terminal_share_price"]:,.0f} | {b["annualized_shareholder_return"]:.1%} | {data["total_equity_raised"]:,.1f} |')
(HERE/'netweb_scenario_table.md').write_text('\n'.join(table)+'\n')
print('\n'.join(table))
print(f'Entry reference EV/NOPAT: {entry_multiple:.2f}x. Input unit is INR crore.')
