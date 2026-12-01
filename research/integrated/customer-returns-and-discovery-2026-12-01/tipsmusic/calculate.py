#!/usr/bin/env python3
"""Dated Tips Music scenarios. Standard library only. No data downloads.

Calculations can be reviewed. Commercial cohort yields cannot be validated by
these identities. Source and assumption scopes are retained in inputs.json.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def irr(flows):
    def npv(rate):
        return sum(v / (1 + rate) ** t for t, v in enumerate(flows))
    lo, hi = -0.95, 2.0
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cohort_yield(s, age):
    values = s['new_cohort_revenue_per_rights_rupee_ages1to5']
    return values[age - 1] if age <= 5 else values[-1] * (1 - s['cohort_revenue_decay_after5']) ** (age - 5)


def amounts(x):
    h = x['source_facts']['h1fy27']
    shares = x['security']['issued_shares']
    dividend = x['source_facts']['post_h1_dividend_per_share'] * shares / 1e7
    opening_cash = h['cash'] + h['current_investments'] - dividend - x['common_assumptions']['claim_reserve'] - x['common_assumptions']['current_tax_settlement_reserve']
    nwc = h['receivables'] + h['other_current_assets'] + h['other_noncurrent_assets'] - h['trade_payables'] - h['other_current_liabilities'] - h['other_financial_liabilities'] - h['provisions']
    return {'annualized_h1_revenue': h['revenue'] * 2, 'post_h1_dividend_reserved': dividend,
            'opening_selected_cash_before_claims': h['cash'] + h['current_investments'],
            'opening_cash': opening_cash, 'opening_nwc': nwc,
            'shares_crore': shares / 1e7,
            'market_cap': shares * x['security']['price'] / 1e7,
            'other_financial_assets_excluded': h['other_financial_assets_current'] + h['other_financial_assets_noncurrent']}


def cost_state(revenue, rights, s, c):
    advertising = revenue * s['catalogue_advertising_fraction'] + rights * s['launch_advertising_per_rights_rupee']
    royalty = revenue * s['royalty_fraction']
    employees = revenue * s['employee_fraction']
    other = revenue * s['other_cash_cost_fraction']
    cash_costs = rights + advertising + royalty + employees + other
    receivables = revenue * s['receivable_fraction']
    prepaid = rights * s['rights_and_prepaid_asset_budget_fraction'] + revenue * s['other_prepaid_asset_revenue_fraction']
    payables = cash_costs * s['supplier_credit_fraction_of_cash_costs']
    customer_advances = revenue * s['customer_advance_fraction']
    other_liabilities = revenue * s['other_liability_fraction']
    nwc = receivables + prepaid - payables - customer_advances - other_liabilities
    return dict(advertising=advertising, royalty=royalty, employee_cash=employees,
                other_cash_cost=other, total_cash_cost_before_lease=cash_costs,
                receivables=receivables, rights_and_other_prepaid_assets=prepaid,
                supplier_payables=payables, customer_advances=customer_advances,
                other_operating_liabilities=other_liabilities, nwc=nwc)


def build_case(x, s):
    c = x['common_assumptions']
    a = amounts(x)
    rev0 = a['annualized_h1_revenue']
    old = rev0 * x['source_facts']['management_claims']['older_content_revenue_fraction']
    young = rev0 - old
    cash = a['opening_cash']
    prev_nwc = a['opening_nwc']
    prev_buffer = rev0 * s['operating_cash_fraction']
    shares = a['shares_crore']
    rights = s['first_rights_budget']
    # The constant-multiple diagnostic removes only the one-off transition
    # from reported NWC to the scenario's funded operating policy. Growth in
    # required NWC and operating cash remains a cost.
    policy0 = cost_state(rev0, rights / (1 + s['rights_budget_growth_first5']), s, c)
    rows, cohorts = [], []
    for y in range(1, 12):
        old *= 1 + (s['legacy_growth_first5'] if y <= 5 else s['legacy_growth_later'])
        if y == 2:
            old *= s['legacy_year2_reset']
        young *= 1 + s['existing_young_annual_change']
        if y > 1:
            rights *= 1 + (s['rights_budget_growth_first5'] if y <= 5 else s['rights_budget_growth_later'])
        cohorts.append((y, rights))
        future_content_revenue = sum(cost * cohort_yield(s, y - year + 1) for year, cost in cohorts)
        platform_factor = 1 - (s.get('platform_revenue_haircut_from_year2', 0) if y >= 2 else 0)
        reported_old, reported_young = old * platform_factor, young * platform_factor
        future_content_revenue *= platform_factor
        revenue = reported_old + reported_young + future_content_revenue
        q = cost_state(revenue, rights, s, c)
        lease = c['first_year_lease_cash'] * (1 + c['lease_cash_growth']) ** (y - 1)
        capex = c['cash_capex_fraction_of_revenue'] * revenue
        tax_depn = c['owned_tax_depreciation_fraction_of_revenue'] * revenue
        taxable = revenue - q['total_cash_cost_before_lease'] - lease - tax_depn
        tax = max(0, taxable) * c['tax_rate']
        before_nwc = revenue - q['total_cash_cost_before_lease'] - lease - tax - capex
        delta_nwc = q['nwc'] - prev_nwc
        operating_buffer = revenue * s['operating_cash_fraction']
        buffer_growth = operating_buffer - prev_buffer
        owner_cash = before_nwc - delta_nwc - buffer_growth
        cash_before_distribution = cash + before_nwc - delta_nwc
        available = max(0, cash_before_distribution - operating_buffer)
        distribution = available * c['distribution_fraction_of_available_surplus']
        shares *= 1 + c['equity_dilution_rate']
        closing_cash = cash_before_distribution - distribution
        row = dict(year=y, existing_older_revenue=reported_old, existing_younger_revenue=reported_young,
                   future_purchased_content_revenue=future_content_revenue, revenue=revenue,
                   rights_cost_fully_charged=rights, lease_cash=lease,
                   cash_capex=capex, tax_depreciation_proxy=tax_depn, cash_tax=tax,
                   cash_before_nwc=before_nwc, incremental_nwc=delta_nwc,
                   required_operating_cash=operating_buffer, operating_cash_growth=buffer_growth,
                   fully_funded_owner_cash=owner_cash, opening_cash=cash,
                   distribution=distribution, shares_crore=shares,
                   distribution_per_share=distribution / shares, closing_cash=closing_cash,
                   funding_headroom=closing_cash - operating_buffer,
                   new_debt=0, new_equity_cash=0, **q)
        if y == 1:
            row['normalized_first_owner_cash'] = before_nwc - (q['nwc'] - policy0['nwc']) - buffer_growth
            row['one_time_nwc_policy_transition'] = policy0['nwc'] - a['opening_nwc']
        assert abs(closing_cash - (cash + before_nwc - delta_nwc - distribution)) < 1e-7
        assert abs(owner_cash - (before_nwc - delta_nwc - buffer_growth)) < 1e-7
        rows.append(row)
        cash, prev_nwc, prev_buffer = closing_cash, q['nwc'], operating_buffer
    excess0 = max(0, a['opening_cash'] - rev0 * s['operating_cash_fraction'])
    entry_multiple = (a['market_cap'] - excess0) / rows[0]['normalized_first_owner_cash']
    return {'annual': rows, 'entry_forward_owner_cash_multiple': entry_multiple,
            'entry_surplus_cash': excess0, 'normalized_first_owner_cash': rows[0]['normalized_first_owner_cash'],
            'funding_survives_10y': min(r['funding_headroom'] for r in rows[:10]) >= -1e-7,
            'cumulative_rights_cost_10y': sum(r['rights_cost_fully_charged'] for r in rows[:10]),
            'cumulative_advertising_10y': sum(r['advertising'] for r in rows[:10]),
            'cumulative_capex_10y': sum(r['cash_capex'] for r in rows[:10]),
            'revenue_cagr_10y_from_h1_proxy': (rows[9]['revenue'] / rev0) ** .1 - 1}


def horizon(x, case, n, multiple):
    c = x['common_assumptions']
    row = case['annual'][n - 1]
    next_row = case['annual'][n]
    next_owner_cash = next_row['fully_funded_owner_cash']
    surplus = max(0, row['closing_cash'] - row['required_operating_cash'])
    terminal_ev = max(0, next_owner_cash * multiple)
    terminal_price = (terminal_ev + surplus) / row['shares_crore']
    proceeds = terminal_price * (1 - c['exit_cost'])
    receipts = [r['distribution_per_share'] for r in case['annual'][:n]]
    receipts[-1] += proceeds
    flows = [-x['security']['price'] * (1 + c['entry_cost'])] + receipts
    return {'years': n, 'exit_multiple': multiple, 'forward_terminal_owner_cash': next_owner_cash,
            'terminal_ev': terminal_ev, 'terminal_surplus_cash_added_once': surplus,
            'terminal_price_before_sale_cost': terminal_price, 'cash_flows_per_share': flows,
            'irr': irr(flows), 'reverse_entry_prices': {str(int(rate * 100)): sum(v / (1 + rate) ** t for t, v in enumerate(receipts, 1)) / (1 + c['entry_cost']) for rate in (.10, .12, .15)}}


def cohort_project(x, s, years=30):
    """One rupee of rights plus launch promotion. Allocated overhead is charged.

    Year-one tax relief assumes sufficient taxable catalogue profit. No
    separately capitalized terminal copyright value is included. This is an
    assumption diagnostic, not an observed title-level cash series.
    """
    c = x['common_assumptions']
    initial = 1 + s['launch_advertising_per_rights_rupee']
    recurring_cost_rate = s['catalogue_advertising_fraction'] + s['royalty_fraction'] + s['employee_fraction'] + s['other_cash_cost_fraction']
    # The rights were paid fully at time zero. Adding a producer advance here
    # would charge them twice. Future receivables, operating cash and ordinary
    # prepaid assets are funded separately. No supplier credit is assumed for
    # this stand-alone unit comparison.
    capital_fraction = s['receivable_fraction'] + s['other_prepaid_asset_revenue_fraction'] - s['customer_advance_fraction'] - s['other_liability_fraction'] + s['operating_cash_fraction']
    flows, prior_capital = [-initial], 0
    for age in range(1, years + 1):
        revenue = cohort_yield(s, age)
        taxable = revenue * (1 - recurring_cost_rate - c['owned_tax_depreciation_fraction_of_revenue'])
        tax = max(0, taxable) * c['tax_rate']
        capital = revenue * capital_fraction
        flow = revenue * (1 - recurring_cost_rate - c['cash_capex_fraction_of_revenue']) - tax - (capital - prior_capital)
        if age == 1:
            flow += initial * c['tax_rate']
        if age == years:
            flow += capital
        flows.append(flow)
        prior_capital = capital
    cumulative = flows[0]
    payback = None
    for t, value in enumerate(flows[1:], 1):
        cumulative += value
        if payback is None and cumulative >= 0:
            payback = t
    return {'initial_cash_cost_per_rights_rupee': initial, 'year_one_tax_shield': initial * c['tax_rate'], 'cash_flows': flows,
            'years': years, 'simple_after_tax_payback_year': payback, 'project_irr': irr(flows),
            'npv_per_rights_rupee': {str(int(rate * 100)): sum(v / (1 + rate) ** t for t, v in enumerate(flows)) for rate in (.10, .12, .15)}}


def calculate(x):
    a = amounts(x)
    out = {'assessment_date': x['assessment_date'], 'security': x['security'], 'opening_bridge': a, 'cases': {}, 'sensitivities': {}}
    multiple = x['common_assumptions']['terminal_owner_cash_multiple']
    for name, s in x['scenarios'].items():
        case = build_case(x, s)
        case['horizons'] = {str(n): horizon(x, case, n, multiple) for n in (5, 10)}
        case['new_rights_cohort_diagnostic'] = cohort_project(x, s)
        out['cases'][name] = case
    work = out['cases']['working']
    out['common_unchanged_entry_multiple'] = work['entry_forward_owner_cash_multiple']
    for case in out['cases'].values():
        case['same_entry_multiple'] = {str(n): horizon(x, case, n, work['entry_forward_owner_cash_multiple']) for n in (5, 10)}
    out['sensitivities']['working_exit_multiples'] = {str(m): {str(n): horizon(x, work, n, m) for n in (5, 10)} for m in (20, 25, 30, 35, 40, 50)}
    for name, changes in {
        'working_no_legacy_growth': {'legacy_growth_first5': 0, 'legacy_growth_later': 0},
        'working_catalogue_advertising_5pct': {'catalogue_advertising_fraction': .05},
        'working_new_cohort_yields_half': {'new_cohort_revenue_per_rights_rupee_ages1to5': [v * .5 for v in x['scenarios']['working']['new_cohort_revenue_per_rights_rupee_ages1to5']]},
        'working_no_new_rights': {'first_rights_budget': 0},
        'working_warner_10pct_renewal_haircut': {'platform_revenue_haircut_from_year2': .0275},
        'working_no_customer_advance_funding': {'customer_advance_fraction': 0},
    }.items():
        s = copy.deepcopy(x['scenarios']['working'])
        s.update(changes)
        case = build_case(x, s)
        out['sensitivities'][name] = {str(n): horizon(x, case, n, multiple) for n in (5, 10)}
    for name, rate in [('working_100pct_distribution', 1.0), ('working_50pct_distribution', .5)]:
        z = copy.deepcopy(x)
        z['common_assumptions']['distribution_fraction_of_available_surplus'] = rate
        case = build_case(z, z['scenarios']['working'])
        out['sensitivities'][name] = {str(n): horizon(z, case, n, multiple) for n in (5, 10)}
    z = copy.deepcopy(x)
    z['source_facts']['h1fy27']['cash'] += a['other_financial_assets_excluded']
    case = build_case(z, z['scenarios']['working'])
    out['sensitivities']['working_all_other_financial_assets_liquid_upper_bound'] = {str(n): horizon(z, case, n, multiple) for n in (5, 10)}
    f = x['source_facts']
    out['historical_cash_bridge'] = {period: {'selected_cash_after_ppe_and_lease': f[period]['cfo'] - f[period]['ppe_cash'] - f[period]['lease_cash']} for period in ('fy25', 'fy26', 'h1fy26', 'h1fy27')}
    out['historical_cash_bridge']['fy26_rights_expense_plus_advance_increase_before_supplier_credit'] = f['fy26']['rights_expense'] + f['fy26']['rights_advances'] - f['fy25']['rights_advances']
    return out


if __name__ == '__main__':
    x = json.loads((ROOT / 'inputs.json').read_text())
    result = calculate(x)
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    for name, case in result['cases'].items():
        print(name, 'IRR 5/10', [round(case['horizons'][str(n)]['irr'] * 100, 3) for n in (5, 10)],
              'entry multiple', round(case['entry_forward_owner_cash_multiple'], 3),
              'revenue10', round(case['annual'][9]['revenue'], 2), 'funded', case['funding_survives_10y'])
