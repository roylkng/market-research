#!/usr/bin/env python3
"""Gandhi Special Tubes, 29 November 2026.

INR crore, annual steps from the 27 November reference close. Deterministic
scenarios, not probability estimates. No dependencies or network access.
Run: python gandhi_model.py > gandhi_model_output.json
The narrative/claim ledger is in gandhi.md and gandhi.json.
"""
import copy
import json

PRICE = 889.75
SHARES_CR = 11283900 / 10000000
TAX = 0.25168
SOVEREIGN = {5: (1 + 0.071521 / 2) ** 2 - 1,
             10: (1 + 0.072805 / 2) ** 2 - 1}

FACTS = {
    "revenue_fy26": 191.7702, "revenue_h1_fy27": 115.2925,
    "revenue_h1_fy26": 96.1198,
    "pbt_before_exceptional_fy26": 91.9088,
    "pbt_before_exceptional_h1_fy27": 62.6744,
    "pbt_before_exceptional_h1_fy26": 51.2933,
    "other_income_fy26": 11.8447, "other_income_h1_fy27": 10.8934,
    "other_income_h1_fy26": 11.2767,
    "finance_cost_fy26": 0.0932, "finance_cost_h1_fy27": 0.0769,
    "finance_cost_h1_fy26": 0.0764,
    "pat_fy26": 68.3643, "pat_h1_fy27": 47.8322, "pat_h1_fy26": 39.2998,
    "cfo_fy26": 55.1951, "cfo_fy25": 47.0465,
    "cfo_h1_fy27": 60.5759, "cfo_h1_fy26": 25.8333,
    "capex_fy26": 1.9863, "capex_fy25": 3.8043,
    "capex_h1_fy27": 1.2188,
    "lease_principal_fy26": 0.0412, "lease_principal_fy25": 0.0427,
    "lease_principal_h1_fy27": 0.0397,
    "cash_interest_fy26": 0.0774, "cash_interest_fy25": 0.1528,
    "cash_interest_h1_fy27": 0.0769,
    "h1_working_capital_release": 18.2232,
    "h1_inventory_release": 20.8841,
    "h1_cash_tax": 11.4299, "h1_tax_expense": 14.8422,
    "investments_noncurrent_sep26": 175.4410,
    "investments_current_sep26": 11.9314,
    "cash_sep26": 3.7361, "other_bank_sep26": 1.5741,
    "current_tax_payable_sep26": 3.6757,
    "net_deferred_tax_liability_sep26": 7.8228,
    "other_financial_liabilities_sep26": 4.9001,
    "employee_and_other_provisions_sep26": 1.2977 + 2.7306,
    "disputed_taxes_march26": (11.22 + 25.23 + 5.11) / 100,
    "capital_commitments_march26": 0.2899,
    "bank_guarantees_and_lc_march26": 1.5408 + 0.1882,
    "inventory_sep26": 34.6712, "receivables_sep26": 24.2281,
    "other_current_assets_sep26": 2.1346,
    "trade_payables_sep26": 0.3958 + 1.8195,
    "other_current_liabilities_sep26": 7.3035,
    "lease_liability_sep26": 0.0620,
    "net_ppe_sep26": 40.2610,
    "gross_ppe_march26": 68.6031,
    "shares_pre_buyback": 12152000, "shares_cancelled": 868100,
    "buyback_consideration": 78.129, "buyback_cash_including_costs": 79.2085,
    "h1_dividends_paid": 18.228,
    "nse_eq_volume_20261127": 2322,
    "nse_eq_turnover_inr_20261127": 2069299.50,
}

def derive():
    f = FACTS
    ttm_revenue = f['revenue_fy26'] + f['revenue_h1_fy27'] - f['revenue_h1_fy26']
    ebit = {}
    for period in ['fy26', 'h1_fy27', 'h1_fy26']:
        ebit[period] = (f['pbt_before_exceptional_' + period]
                        - f['other_income_' + period] + f['finance_cost_' + period])
    ttm_ebit = ebit['fy26'] + ebit['h1_fy27'] - ebit['h1_fy26']
    selected = {}
    for period in ['fy26', 'fy25', 'h1_fy27']:
        selected[period] = (f['cfo_' + period] - f['capex_' + period]
                            - f['lease_principal_' + period] - f['cash_interest_' + period])
    opening_nwc = (f['inventory_sep26'] + f['receivables_sep26']
                   + f['other_current_assets_sep26'] - f['trade_payables_sep26']
                   - f['other_current_liabilities_sep26'])
    return {
        'ttm_revenue': ttm_revenue, 'core_ebit_by_period': ebit,
        'ttm_core_ebit': ttm_ebit, 'ttm_core_ebit_margin': ttm_ebit / ttm_revenue,
        'ttm_core_nopat_at_assumed_tax': ttm_ebit * (1 - TAX),
        'ttm_reported_pat': f['pat_fy26'] + f['pat_h1_fy27'] - f['pat_h1_fy26'],
        'selected_cash_after_all_capex_leases_interest': selected,
        'h1_cash_without_wc_release_diagnostic': selected['h1_fy27'] - f['h1_working_capital_release'],
        'opening_core_nwc': opening_nwc,
        'opening_core_nwc_to_ttm_revenue': opening_nwc / ttm_revenue,
        'market_cap': PRICE * SHARES_CR,
        'reported_ttm_pe': PRICE * SHARES_CR / (f['pat_fy26'] + f['pat_h1_fy27'] - f['pat_h1_fy26']),
    }

DERIVED = derive()

SCENARIOS = {
 'downside': {
    'growth': [-0.20, -0.05] + [0.03] * 8,
    'ebit_margin': [0.28, 0.28] + [0.30] * 8,
    'depreciation_pct_sales': 0.016, 'maintenance_capex_pct_sales': 0.030,
    'growth_capex_per_incremental_sales': 0.60,
    'nwc_pct_sales': 0.35, 'operating_cash_buffer_pct_sales': 0.12,
    'opening_investment_haircut': 0.15, 'after_tax_treasury_yield': 0.025,
    'cash_distribution_fraction': 0.20,
    'terminal_growth': 0.02, 'terminal_funded_cash_multiple': 10.0,
 },
 'central': {
    'growth': [0.07] * 5 + [0.05] * 5,
    'ebit_margin': [0.42, 0.40] + [0.38] * 8,
    'depreciation_pct_sales': 0.016, 'maintenance_capex_pct_sales': 0.025,
    'growth_capex_per_incremental_sales': 0.40,
    'nwc_pct_sales': 0.28, 'operating_cash_buffer_pct_sales': 0.10,
    'opening_investment_haircut': 0.05, 'after_tax_treasury_yield': 0.04,
    'cash_distribution_fraction': 0.30,
    'terminal_growth': 0.04, 'terminal_funded_cash_multiple': 12.0,
 },
 'upside': {
    'growth': [0.12] * 5 + [0.08] * 5,
    'ebit_margin': [0.44, 0.44] + [0.43] * 8,
    'depreciation_pct_sales': 0.016, 'maintenance_capex_pct_sales': 0.022,
    'growth_capex_per_incremental_sales': 0.25,
    'nwc_pct_sales': 0.24, 'operating_cash_buffer_pct_sales': 0.08,
    'opening_investment_haircut': 0.00, 'after_tax_treasury_yield': 0.045,
    'cash_distribution_fraction': 0.35,
    'terminal_growth': 0.04, 'terminal_funded_cash_multiple': 14.0,
 },
}

def treasury_bridge(s):
    f = FACTS
    investments = f['investments_noncurrent_sep26'] + f['investments_current_sep26']
    gross = investments + f['cash_sep26'] + f['other_bank_sep26']
    # All other-bank balances excluded as restricted. The September split between
    # dividend accounts and pledged deposits is not disclosed. Reserve all other
    # financial liabilities too, explicitly over-reserving up to 1.5741 crore.
    # This is a conservative credited-value bridge, not exact net debt.
    deductions = {
        'entire_other_bank_balance': f['other_bank_sep26'],
        'current_tax_payable': f['current_tax_payable_sep26'],
        'full_net_deferred_tax_liability_conservative_reserve': f['net_deferred_tax_liability_sep26'],
        'all_other_financial_liabilities_conservative_overlap': f['other_financial_liabilities_sep26'],
        'existing_employee_and_other_provisions': f['employee_and_other_provisions_sep26'],
        'disputed_tax_reserve': f['disputed_taxes_march26'],
        'existing_capital_commitments': f['capital_commitments_march26'],
        'guarantees_and_lc_full_reserve_not_assumed_call': f['bank_guarantees_and_lc_march26'],
        'operating_cash_buffer': DERIVED['ttm_revenue'] * s['operating_cash_buffer_pct_sales'],
        'investment_market_realization_haircut': investments * s['opening_investment_haircut'],
    }
    return {'gross_financial_assets': gross, 'deductions': deductions,
            'opening_credited_surplus': gross - sum(deductions.values())}

def irr(cashflows):
    def npv(r): return sum(v / (1 + r) ** t for t, v in enumerate(cashflows))
    lo, hi = -0.999, 1.0
    while npv(hi) > 0: hi = hi * 2 + 1
    for _ in range(160):
        mid = (lo + hi) / 2
        if npv(mid) > 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def step(s, year, previous_revenue, previous_nwc, cash, growth, margin, terminal=False):
    revenue = previous_revenue * (1 + growth)
    delta_sales = revenue - previous_revenue
    nwc = revenue * s['nwc_pct_sales']
    delta_nwc = nwc - previous_nwc
    # No capex or operating-cash release credited on a revenue contraction.
    growth_capex = max(0, delta_sales) * s['growth_capex_per_incremental_sales']
    delta_buffer = max(0, delta_sales) * s['operating_cash_buffer_pct_sales']
    depreciation = revenue * s['depreciation_pct_sales']
    maintenance = revenue * s['maintenance_capex_pct_sales']
    full_lease_and_cash_interest = 0.12 * 1.03 ** (year - 1)
    ebit = revenue * margin
    nopat = ebit * (1 - TAX)
    owner_cash = nopat + depreciation - maintenance - growth_capex - delta_nwc - delta_buffer - full_lease_and_cash_interest
    treasury_income = max(cash, 0) * s['after_tax_treasury_yield']
    distribution = max(0, owner_cash + treasury_income) * s['cash_distribution_fraction']
    closing_surplus = cash + owner_cash + treasury_income - distribution
    return {
        'year': year, 'revenue': revenue, 'revenue_growth': growth,
        'core_ebit_margin': margin, 'core_ebit': ebit, 'corporate_tax': ebit * TAX,
        'core_nopat': nopat, 'depreciation': depreciation,
        'maintenance_capex': maintenance, 'growth_capex': growth_capex,
        'closing_core_nwc': nwc, 'change_in_core_nwc': delta_nwc,
        'incremental_operating_cash_buffer': delta_buffer,
        'full_lease_and_cash_interest': full_lease_and_cash_interest,
        'funded_operating_owner_cash': owner_cash,
        'opening_credited_surplus': cash, 'after_tax_treasury_income': treasury_income,
        'cash_distribution': distribution, 'closing_credited_surplus': closing_surplus,
        'terminal_diagnostic_only': terminal,
    }

def run(s, horizon, price=PRICE, terminal_cash_realization_fraction=1.0):
    bridge = treasury_bridge(s)
    cash, revenue, nwc = bridge['opening_credited_surplus'], DERIVED['ttm_revenue'], DERIVED['opening_core_nwc']
    rows, cashflows = [], [-price]
    for i in range(horizon):
        row = step(s, i + 1, revenue, nwc, cash, s['growth'][i], s['ebit_margin'][i])
        rows.append(row)
        revenue, nwc, cash = row['revenue'], row['closing_core_nwc'], row['closing_credited_surplus']
        cashflows.append(row['cash_distribution'] / SHARES_CR)
    next_year = step(s, horizon + 1, revenue, nwc, 0, s['terminal_growth'], s['ebit_margin'][horizon-1], True)
    terminal_owner_cash = next_year['funded_operating_owner_cash']
    terminal_operating_value = terminal_owner_cash * s['terminal_funded_cash_multiple']
    # Required cash, NWC and PPE are supporting operating assets. No second asset
    # value is added for them. Leases recur in the funded cash and are not netted twice.
    terminal_surplus_credit = cash * terminal_cash_realization_fraction
    terminal_equity = terminal_operating_value + terminal_surplus_credit
    cashflows[-1] += terminal_equity / SHARES_CR
    result = {
        'horizon_years': horizon, 'price': price, 'shares_cr': SHARES_CR,
        'opening_treasury_bridge': bridge, 'annual_rows': rows,
        'terminal_next_year': next_year,
        'terminal_funded_operating_cash': terminal_owner_cash,
        'terminal_operating_value': terminal_operating_value,
        'terminal_surplus_credit': terminal_surplus_credit,
        'terminal_equity_value': terminal_equity,
        'terminal_price_per_share': terminal_equity / SHARES_CR,
        'terminal_cash_share_of_equity_value': terminal_surplus_credit / terminal_equity,
        'cashflows_per_share': cashflows, 'gross_nominal_annual_irr': irr(cashflows),
        'minimum_credited_surplus': min([bridge['opening_credited_surplus']] + [x['closing_credited_surplus'] for x in rows]),
        'cumulative_cash_distributions_per_share': sum(x['cash_distribution'] for x in rows) / SHARES_CR,
    }
    result['central_path_spread_to_indicative_sovereign_pp'] = (result['gross_nominal_annual_irr'] - SOVEREIGN[horizon]) * 100
    result['maximum_entry_price_at_return_preference'] = {
        str(int(r * 100)) + 'pct': sum(v / (1 + r) ** t for t, v in enumerate(cashflows) if t)
        for r in [0.08, 0.10, 0.12]
    }
    result['required_terminal_funded_cash_multiple_at_current_price'] = {}
    dividends = [x['cash_distribution'] / SHARES_CR for x in rows]
    for r in [0.08, 0.10, 0.12]:
        pv_dividends = sum(v / (1 + r) ** t for t, v in enumerate(dividends, 1))
        required_terminal_equity = (price - pv_dividends) * (1 + r) ** horizon * SHARES_CR
        mult = (required_terminal_equity - terminal_surplus_credit) / terminal_owner_cash
        result['required_terminal_funded_cash_multiple_at_current_price'][str(int(r*100))+'pct'] = mult
    # Meaningful conservation checks for the two material model risks.
    for row in rows:
        assert abs(row['closing_credited_surplus'] - (row['opening_credited_surplus'] + row['funded_operating_owner_cash'] + row['after_tax_treasury_income'] - row['cash_distribution'])) < 1e-9
    assert result['minimum_credited_surplus'] >= 0, 'Scenario requires unmodeled funding'
    assert FACTS['shares_pre_buyback'] - FACTS['shares_cancelled'] == round(SHARES_CR * 1e7)
    assert abs(sum(v / (1 + result['gross_nominal_annual_irr']) ** t for t,v in enumerate(cashflows))) < 1e-7
    return result

def output():
    results = {name: {str(h): run(s, h) for h in [5, 10]} for name,s in SCENARIOS.items()}
    stress = {}
    specs = {
        'central_margin_5pp_lower': {'ebit_margin': [x - 0.05 for x in SCENARIOS['central']['ebit_margin']]},
        'central_maintenance_5pct_sales': {'maintenance_capex_pct_sales': 0.05},
        'central_nwc_36pct_sales': {'nwc_pct_sales': 0.36},
        'central_no_revenue_growth': {'growth': [0.0] * 10},
        'central_terminal_multiple_8x': {'terminal_funded_cash_multiple': 8.0},
        'central_zero_treasury_yield': {'after_tax_treasury_yield': 0.0},
        'central_cash_distribution_100pct': {'cash_distribution_fraction': 1.0},
    }
    for name, edits in specs.items():
        s=copy.deepcopy(SCENARIOS['central']); s.update(edits)
        stress[name] = {str(h): compact(run(s,h)) for h in [5,10]}
    stress['central_terminal_surplus_50pct_realized'] = {str(h): compact(run(SCENARIOS['central'],h,terminal_cash_realization_fraction=0.5)) for h in [5,10]}
    grid=[]
    for growth in [0.03,0.05,0.07,0.09,0.11]:
        for margin in [0.32,0.35,0.38,0.41,0.44]:
            s=copy.deepcopy(SCENARIOS['central'])
            s['growth']=[growth]*10
            s['ebit_margin']=[margin]*10
            r=run(s,10)
            grid.append({'constant_growth':growth,'constant_core_ebit_margin':margin,
                         'ten_year_irr':r['gross_nominal_annual_irr']})
    return {'as_of':'2026-11-29','price_date':'2026-11-27',
            'company':'Gandhi Special Tubes Limited','symbol':'GANDHITUBE','isin':'INE524B01027',
            'units':'INR crore except per-share INR and stated ratios',
            'facts':FACTS,'derived':DERIVED,'scenario_assumptions':SCENARIOS,
            'sovereign_annual_effective_comparators':SOVEREIGN,
            'results':results,'one_at_a_time_stresses':stress,'ten_year_growth_margin_grid':grid,
            'scope':'Before investor tax, fees, slippage and inflation. Annual-step assumptions, not guidance or calibrated probabilities. No portfolio allocation or transaction authority.'}

def compact(result):
    return {k:v for k,v in result.items() if k not in ['annual_rows', 'terminal_next_year', 'opening_treasury_bridge']}

if __name__ == '__main__':
    print(json.dumps(output(),indent=2))
