#!/usr/bin/env python3
"""CMS five-year funded owner-cash underwriting, dated 2026-11-28.

Standard library only. Units are INR crore except shares (crore), per-share
prices (INR), and ratios. Scenarios are assumptions, never probabilities.
Run directly to reproduce the calculation block embedded in cms.json.
No network access, external dependencies, or file mutation is required.
The lease_cash parameter is a combined full-lease and residual financing
cash budget. Base110 covers H1 annualized leases107.620 plus other finance
cash0.586. No additional financing-cash charge is omitted from that budget.
"""
from copy import deepcopy
import json

PRICE = 210.07
SHARES_CR = 16.0063415
TAX_RATE = 0.25168
OPENING_LIQUID_ASSETS = 59.102 + 205.309 + 32.208
BASE = dict(
    revenue_y1=2750.0, revenue_growth=0.06, cash_ebitda_margin=0.255,
    lease_cash_y1=110.0, lease_growth=0.04,
    tax_depreciation_y1=200.0, tax_depreciation_growth=0.03,
    total_cash_capex_y1=200.0, capex_growth=0.06,
    maintenance_budget_y1=170.0, maintenance_growth=0.03,
    working_capital_y1=30.0, incremental_working_capital_ratio=0.25,
    extra_working_capital_each_year=0.0,
    dividend_y1=90.0, dividend_growth=0.04,
    annual_dilution=0.005, exit_owner_cash_multiple=12.0,
    operating_liquidity_reserve=100.0, opening_risk_reserve=0.0,
    terminal_cash_realization=1.0, terminal_owner_cash_haircut=0.0,
)
SCENARIOS = {
    'adverse': dict(BASE, revenue_y1=2600.0, revenue_growth=0.01,
        cash_ebitda_margin=0.235, lease_cash_y1=125.0,
        total_cash_capex_y1=270.0, capex_growth=0.03,
        maintenance_budget_y1=220.0, working_capital_y1=60.0,
        incremental_working_capital_ratio=0.35, dividend_y1=55.0,
        dividend_growth=0.0, annual_dilution=0.01,
        exit_owner_cash_multiple=9.0, opening_risk_reserve=75.0),
    'base': BASE,
    'favorable': dict(BASE, revenue_y1=2850.0, revenue_growth=0.08,
        cash_ebitda_margin=0.265, total_cash_capex_y1=185.0,
        capex_growth=0.08, maintenance_budget_y1=160.0,
        working_capital_y1=20.0, incremental_working_capital_ratio=0.20,
        dividend_y1=100.0, dividend_growth=0.06,
        exit_owner_cash_multiple=14.0),
}


def npv(rate, flows):
    return sum(v / (1.0 + rate) ** t for t, v in enumerate(flows))


def irr(flows):
    # One negative purchase followed by positive distributions and exit.
    lo, hi = -0.9999, 10.0
    if npv(lo, flows) * npv(hi, flows) > 0:
        return None
    for _ in range(150):
        mid = (lo + hi) / 2
        if npv(mid, flows) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def run(params, price=PRICE):
    p = deepcopy(params)
    excess = OPENING_LIQUID_ASSETS - p['operating_liquidity_reserve'] - p['opening_risk_reserve']
    retained = excess
    rows, flows = [], [-price]
    funding_shortfall = 0.0
    for year in range(1, 6):
        n = year - 1
        rev = p['revenue_y1'] * (1 + p['revenue_growth']) ** n
        previous_rev = rev / (1 + p['revenue_growth'])
        ebitda = rev * p['cash_ebitda_margin']
        lease = p['lease_cash_y1'] * (1 + p['lease_growth']) ** n
        tax_dep = p['tax_depreciation_y1'] * (1 + p['tax_depreciation_growth']) ** n
        cash_tax = max(0.0, ebitda - lease - tax_dep) * TAX_RATE
        capex = p['total_cash_capex_y1'] * (1 + p['capex_growth']) ** n
        maintenance = p['maintenance_budget_y1'] * (1 + p['maintenance_growth']) ** n
        growth_capex = capex - maintenance
        wc = (p['working_capital_y1'] if year == 1 else
              (rev - previous_rev) * p['incremental_working_capital_ratio'])
        wc += p['extra_working_capital_each_year']
        cash = ebitda - lease - cash_tax - capex - wc
        intended_dividend = p['dividend_y1'] * (1 + p['dividend_growth']) ** n
        available = retained + cash
        dividend = max(0.0, min(intended_dividend, available))
        retained = available - dividend
        funding_shortfall = max(funding_shortfall, -retained)
        shares = SHARES_CR * (1 + p['annual_dilution']) ** year
        dividend_per_share = dividend / shares
        flows.append(dividend_per_share)
        rows.append(dict(year=year, revenue_cr=rev, cash_ebitda_cr=ebitda,
            full_lease_cash_cr=lease, tax_depreciation_proxy_cr=tax_dep,
            cash_tax_cr=cash_tax, total_cash_capex_cr=capex,
            maintenance_budget_cr=maintenance, growth_capex_budget_cr=growth_capex,
            working_capital_cash_cr=wc, owner_cash_cr=cash,
            dividend_cr=dividend, intended_dividend_cr=intended_dividend,
            retained_cash_cr=retained, shares_cr=shares,
            dividend_per_share=dividend_per_share))
    terminal_business = max(0.0, rows[-1]['owner_cash_cr']) * p['exit_owner_cash_multiple'] * (1 - p['terminal_owner_cash_haircut'])
    terminal_cash = retained * p['terminal_cash_realization']
    exit_price = (terminal_business + terminal_cash) / rows[-1]['shares_cr']
    flows[-1] += exit_price
    values = {str(int(r*100)): npv(r, [0.0] + flows[1:]) for r in [0.08, 0.10, 0.12]}
    return dict(parameters=p, years=rows, initial_market_cap_cr=price*SHARES_CR,
        starting_excess_cash_cr=excess, equity_cash_flows_per_share=flows,
        terminal_business_value_cr=terminal_business,
        terminal_cash_value_cr=terminal_cash, terminal_price_inr=exit_price,
        implied_annual_return=irr(flows), value_at_return_preferences_inr=values,
        maximum_funding_shortfall_cr=funding_shortfall,
        maintenance_budget_covered=all(r['growth_capex_budget_cr'] >= 0 for r in rows),
        dividends_funded=all(abs(r['dividend_cr']-r['intended_dividend_cr']) < 1e-8 for r in rows),
        terminal_business_share_of_total_pv_at_10pct=(terminal_business/rows[-1]['shares_cr']/1.1**5)/values['10'])


def solve_parameter(name, desired_rate, low, high, increasing):
    # Returns parameter whose model value equals current price at a preference rate.
    def residual(v):
        p = dict(BASE, **{name: v})
        return npv(desired_rate, run(p)['equity_cash_flows_per_share'])
    if residual(low) * residual(high) > 0:
        return None
    for _ in range(100):
        mid = (low + high)/2
        above = residual(mid) > 0
        if above == increasing:
            high = mid
        else:
            low = mid
    return (low + high)/2


def calculate():
    main = {name: run(p) for name, p in SCENARIOS.items()}
    reverse = {}
    for rate in [0.08, 0.10, 0.12]:
        reverse[str(int(rate*100))] = {
            'maximum_initial_capex_growing_6pct_cr': solve_parameter('total_cash_capex_y1', rate, 0, 400, False),
            'minimum_cash_ebitda_margin': solve_parameter('cash_ebitda_margin', rate, 0.1, 0.4, True),
            'required_exit_owner_cash_multiple': solve_parameter('exit_owner_cash_multiple', rate, 0, 30, True),
            'maximum_extra_annual_working_capital_drain_cr': solve_parameter('extra_working_capital_each_year', rate, -100, 200, False),
        }
    sensitivity_inputs = {
        'capex_175_grows_6pct': dict(BASE,total_cash_capex_y1=175),
        'capex_225_grows_6pct': dict(BASE,total_cash_capex_y1=225),
        'capex_250_grows_6pct': dict(BASE,total_cash_capex_y1=250),
        'cash_margin_24_5pct': dict(BASE,cash_ebitda_margin=0.245),
        'lease_cash_125_grows_4pct': dict(BASE,lease_cash_y1=125),
        'tax_depreciation_150': dict(BASE,tax_depreciation_y1=150),
        'five_additional_receivable_days_each_year': dict(BASE,extra_working_capital_each_year=2750/365*5),
        'one_time_five_day_collection_shock': dict(BASE,opening_risk_reserve=2750/365*5),
        'liquidity_reserve_200': dict(BASE,operating_liquidity_reserve=200),
        'unpaid_fss_55_outside_forward_capex_budget': dict(BASE,opening_risk_reserve=55),
        'unpaid_fss_5_outside_forward_capex_budget': dict(BASE,opening_risk_reserve=5),
        'terminal_multiple_9': dict(BASE,exit_owner_cash_multiple=9),
        'terminal_multiple_10': dict(BASE,exit_owner_cash_multiple=10),
        'terminal_owner_cash_20pct_lower': dict(BASE,terminal_owner_cash_haircut=0.2),
        'terminal_cash_realized_75pct': dict(BASE,terminal_cash_realization=0.75),
        'annual_dilution_1pct': dict(BASE,annual_dilution=0.01),
        'opening_customer_loan_loss_not_double_charged': dict(BASE),
    }
    sensitivity = {name: {'implied_annual_return': run(p)['implied_annual_return'],
        'value_at_10pct_inr': run(p)['value_at_return_preferences_inr']['10']}
        for name, p in sensitivity_inputs.items()}
    # Finite duration alternative: value years 6-15 owner cash held flat at year5,
    # with no residual business value, at each return preference. This replaces
    # the terminal multiple, preserving accumulated cash and years1-5 dividends.
    runoff = {}
    for rate in [0.08, 0.10, 0.12]:
        multiple = sum((1/(1+rate))**i for i in range(1,11))
        p=dict(BASE,exit_owner_cash_multiple=multiple)
        v=npv(rate,[0.0]+run(p)['equity_cash_flows_per_share'][1:])
        runoff[str(int(rate*100))]={'ten_year_flat_cash_runoff_multiple':multiple,'value_inr':v}
    replacement = {
        'plant_low':942.476/10,'plant_high':942.476/7,
        'vehicles_low':284.687/8,'vehicles_high':284.687/7,
        'electrical':5.819/5,'furniture_low':57.132/10,'furniture_high':57.132/7,
        'office':15.401/5,'leasehold_improvement':44.415/7,
        'computers_low':60.404/6,'computers_high':60.404/3,
        'software_refresh_low_assumption':10,'software_refresh_high_assumption':20,
    }
    replacement['total_low_cr']=sum(v for k,v in replacement.items() if k.endswith('low') or k.endswith('low_assumption') or k in ['electrical','office','leasehold_improvement'])
    replacement['total_high_cr']=sum(v for k,v in replacement.items() if k.endswith('high') or k.endswith('high_assumption') or k in ['electrical','office','leasehold_improvement'])
    hist={
      'FY25':dict(cfo=482.528,capex=154.337,lease=62.012,other_interest=.210,customer_loan_net=0,acquisition=0),
      'FY26':dict(cfo=389.594,capex=409.268,lease=69.321,other_interest=.975,customer_loan_net=57,acquisition=46.266),
      'H1FY26':dict(cfo=-116.945,capex=173.942,lease=31.780,other_interest=.324,customer_loan_net=0,acquisition=25.003),
      'H1FY27':dict(cfo=177.255,capex=149.442,lease=53.810,other_interest=.293,customer_loan_net=5.929,acquisition=0),
    }
    hist['TTM_Sep2026']={k:hist['FY26'][k]-hist['H1FY26'][k]+hist['H1FY27'][k] for k in hist['FY26']}
    for row in hist.values():
        row['after_capex_and_full_lease_cash']=row['cfo']-row['capex']-row['lease']-row['other_interest']
        row['after_net_customer_financing']=row['after_capex_and_full_lease_cash']-row['customer_loan_net']
        row['after_acquisitions']=row['after_net_customer_financing']-row['acquisition']
    return dict(price_inr=PRICE,shares_cr=SHARES_CR,scenario_order=list(SCENARIOS),scenarios=main,
        reverse_at_current_price=reverse,sensitivities=sensitivity,
        finite_runoff_sensitivity=runoff,replacement_cost_diagnostic=replacement,
        historical_cash_bridges=hist,
        supplementary={
          'five_receivable_days_cr':2750/365*5,
          'h1_ebitda_ex_other_income_cr':208.389+12.329+146.028-25.904,
          'h1_ebitda_ex_other_income_and_esop_credit_cr':208.389+12.329+146.028-25.904-8.992,
          'ttm_reported_owner_pat_cr':303.392-166.932+164.573,
          'trailing_pe_using_current_shares':PRICE*SHARES_CR/(303.392-166.932+164.573),
          'rbi_atm_debit_volume_change':398306574/437090119-1,
          'rbi_atm_debit_value_change':2191312166/2297133845-1,
          'rbi_bank_atm_count_change':209761/206711-1,
        })


def verify(result):
    for name,case in result['scenarios'].items():
        assert case['maintenance_budget_covered'],name
        assert case['maximum_funding_shortfall_cr'] == 0,name
        assert case['dividends_funded'],name
        for row in case['years']:
            bridge=row['cash_ebitda_cr']-row['full_lease_cash_cr']-row['cash_tax_cr']-row['total_cash_capex_cr']-row['working_capital_cash_cr']
            assert abs(bridge-row['owner_cash_cr'])<1e-8,name
        assert abs(npv(case['implied_annual_return'],case['equity_cash_flows_per_share']))<1e-7,name
    for pref,row in result['reverse_at_current_price'].items():
        capex=row['maximum_initial_capex_growing_6pct_cr']
        r=run(dict(BASE,total_cash_capex_y1=capex))
        assert abs(npv(int(pref)/100,r['equity_cash_flows_per_share']))<1e-7
    assert abs(result['historical_cash_bridges']['TTM_Sep2026']['after_net_customer_financing']-143.802)<1e-6
    return {'status':'PASS','scope':'Cash bridges, fully funded scenarios, IRR roots and reverse capex equations. Economic assumptions are not validated by arithmetic.'}


if __name__ == '__main__':
    result=calculate()
    result['verification']=verify(result)
    print(json.dumps(result,indent=2,sort_keys=True))
