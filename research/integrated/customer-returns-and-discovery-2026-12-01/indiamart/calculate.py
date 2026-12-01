#!/usr/bin/env python3
"""Deterministic forward scenarios. No probabilities, forecasting fit or trading.

All flows in INR crore. Terminal value uses year n+1 owner cash after recurring
strategic funding, capital spending, leases, working capital and reserve growth.
Customer advances are modelled as a cash liability movement, with an explicit
liquidity reserve. Reported accounting earnings are never directly capitalized.
"""
import argparse
import copy
import json
import math
from pathlib import Path


def irr(flows):
    if not any(v > 0 for v in flows[1:]):
        return -1.0
    def npv(r):
        return sum(v / (1+r)**t for t, v in enumerate(flows))
    lo, hi = -0.95, 1.0
    while npv(hi) > 0 and hi < 1024:
        hi = hi * 2 + 1
    for _ in range(150):
        mid = (lo+hi)/2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def opening(x):
    o, c, sec = x['observed'], x['common_assumptions'], x['security']
    treasury = sum(o[k] for k in ('treasury_current_investments', 'cash', 'bank_deposits_current', 'bank_deposits_noncurrent', 'intercorporate_deposits'))
    prefunded_claims = o['current_income_tax_liability'] + o['current_and_noncurrent_employee_provisions'] + o['tax_contingencies']
    cash = treasury - c['treasury_realization_and_mark_to_market_haircut'] - prefunded_claims
    other_nwc = o['trade_receivables'] + o['operating_current_assets'] - o['trade_payables'] - o['other_financial_liabilities'] + o['unpaid_dividend_within_other_financial_liabilities'] - o['other_current_liabilities']
    reserve = c['base_operating_reserve'] + c['reserve_contract_liability_fraction'] * o['contract_liabilities']
    h1_cash = o['h1_cfo'] - o['h1_capex'] - o['h1_lease_cash'] - o['h1_sbc']
    shares = sec['issued_shares'] / 1e7 * (1+c['initial_claims_dilution_buffer'])
    return {'treasury_reconciled': treasury, 'prefunded_claims': prefunded_claims,
            'opening_cash_after_haircuts_and_claims': cash,
            'opening_selected_other_nwc': other_nwc, 'opening_liquidity_reserve': reserve,
            'opening_excess_cash': max(0, cash-reserve), 'economic_shares_crore': shares,
            'market_cap_issued': sec['price'] * sec['issued_shares']/1e7,
            'market_cap_with_analyst_claims_buffer': sec['price']*shares,
            'h1_cash_after_lease_capex_economic_sbc': h1_cash,
            'h1_cash_excluding_net_working_capital_source': h1_cash-o['h1_working_capital_cash_source']}


def build(x, scenario):
    o, c, a = x['observed'], x['common_assumptions'], opening(x)
    web, software = o['web_h1_revenue']*2, o['software_h1_revenue']*2
    suppliers = o['paying_suppliers']
    arpu = web * 1e7 / suppliers
    cash, reserve, cl, nwc = a['opening_cash_after_haircuts_and_claims'], a['opening_liquidity_reserve'], o['contract_liabilities'], a['opening_selected_other_nwc']
    rows = []
    for i in range(11):
        year = i+1
        suppliers *= 1+scenario['supplier_growth'][i]
        arpu *= 1+scenario['arpu_growth'][i]
        web = suppliers*arpu/1e7
        software *= 1+scenario['software_growth'][i]
        revenue = web+software
        ebitda = web*scenario['web_ebitda_margin'][i] + software*scenario['software_ebitda_margin'][i]
        lease = c['year_one_lease_cash']*(1+c['lease_cash_growth'])**i
        capex = revenue*c['cash_capex_revenue_fraction']
        tax_da = revenue*c['owned_tax_depreciation_revenue_fraction']
        tax = max(0, ebitda-lease-tax_da)*c['tax_rate']
        allocation = c['strategic_funding_years_one_to_five'] if year <= 5 else c['strategic_funding_year_six_onward']
        next_cl = revenue*scenario['contract_liability_to_revenue'][i]
        next_nwc = revenue*c['selected_other_nwc_revenue_fraction']
        next_reserve = c['base_operating_reserve']+next_cl*c['reserve_contract_liability_fraction']
        delta_cl, delta_nwc, delta_reserve = next_cl-cl, next_nwc-nwc, next_reserve-reserve
        before_wc = ebitda-lease-tax-capex-allocation
        core_cash_flow = before_wc+delta_cl-delta_nwc
        owner_cash = core_cash_flow-delta_reserve
        treasury_income = max(0, cash-c['base_operating_reserve'])*c['after_tax_treasury_cash_yield']
        cash_flow = core_cash_flow+treasury_income
        distributable = owner_cash+treasury_income
        distribution = max(0, min(distributable*c['annual_distribution_of_funded_surplus'], cash+cash_flow-next_reserve))
        closing_cash = cash+cash_flow-distribution
        row = {'year':year, 'paying_suppliers':suppliers, 'annual_revenue_per_supplier_rupees':arpu,
               'web_revenue':web, 'software_revenue':software, 'revenue':revenue,
               'ebitda_after_economic_compensation':ebitda, 'cash_lease':lease, 'cash_tax':tax,
               'cash_capex':capex, 'strategic_cash_funding':allocation,
               'contract_liabilities':next_cl, 'change_contract_liabilities':delta_cl,
               'selected_other_nwc':next_nwc, 'change_other_nwc':delta_nwc,
               'required_liquidity_reserve':next_reserve, 'change_reserve':delta_reserve,
               'cash_before_working_capital':before_wc, 'core_cash_flow_after_funding':core_cash_flow,
               'after_tax_treasury_income_not_terminal_capitalized':treasury_income,
               'cash_flow_after_funding':cash_flow,
               'funded_owner_cash':owner_cash, 'distribution':distribution,
               'distribution_per_share':distribution/a['economic_shares_crore'],
               'opening_cash':cash, 'closing_cash':closing_cash,
               'liquidity_headroom':closing_cash-next_reserve}
        assert abs(closing_cash-(cash+cash_flow-distribution))<1e-7
        assert abs(owner_cash-(before_wc+delta_cl-delta_nwc-delta_reserve))<1e-7
        assert distribution >= 0
        rows.append(row)
        cash, cl, nwc, reserve = closing_cash, next_cl, next_nwc, next_reserve
    entry_float_income = max(0,a['opening_liquidity_reserve']-c['base_operating_reserve'])*c['after_tax_treasury_cash_yield'] if c['capitalize_required_reserve_income'] else 0
    entry_multiple = (a['market_cap_with_analyst_claims_buffer']-a['opening_excess_cash'])/(rows[0]['cash_before_working_capital']+entry_float_income)
    return {'annual':rows, 'entry_multiple_on_normalized_year_one_cash':entry_multiple,
            'normalized_year_one_cash_with_required_float_income':rows[0]['cash_before_working_capital']+entry_float_income,
            'survives_ten_year_funding':min(r['liquidity_headroom'] for r in rows[:10])>=0,
            'minimum_ten_year_liquidity_headroom':min(r['liquidity_headroom'] for r in rows[:10])}


def horizon(x, case, years, multiple):
    a, c = opening(x), x['common_assumptions']
    row, forward = case['annual'][years-1], case['annual'][years]
    excess = max(0, row['closing_cash']-row['required_liquidity_reserve'])
    reserve_income = max(0,row['required_liquidity_reserve']-c['base_operating_reserve'])*c['after_tax_treasury_cash_yield'] if c['capitalize_required_reserve_income'] else 0
    ev = max(0, multiple*(forward['funded_owner_cash']+reserve_income))
    terminal_price = (ev+excess)/a['economic_shares_crore']
    receipts = [r['distribution_per_share'] for r in case['annual'][:years]]
    receipts[-1] += terminal_price*(1-c['exit_cost'])
    flows = [-x['security']['price']*(1+c['entry_cost'])]+receipts
    return {'years':years, 'terminal_multiple':multiple,
            'forward_funded_owner_cash':forward['funded_owner_cash'],
            'required_reserve_income_in_terminal_value':reserve_income,
            'forward_owner_cash_including_required_reserve_income':forward['funded_owner_cash']+reserve_income,
            'terminal_enterprise_value':ev,
            'terminal_excess_cash_added_once':excess, 'terminal_price':terminal_price,
            'cash_flows_per_share':flows, 'irr':irr(flows),
            'reverse_entry_prices':{str(int(r*100)):sum(v/(1+r)**t for t,v in enumerate(receipts,1))/(1+c['entry_cost']) for r in (.10,.12,.15)}}


def calculate(x):
    out = {'assessment_date':x['assessment_date'], 'security':x['security'], 'opening':opening(x), 'cases':{}, 'sensitivities':{}}
    for name, s in x['scenarios'].items():
        case = build(x,s)
        case['horizons']={str(n):horizon(x,case,n,x['common_assumptions']['terminal_owner_cash_multiple']) for n in (5,10)}
        out['cases'][name]=case
    common_entry = out['cases']['working']['entry_multiple_on_normalized_year_one_cash']
    for case in out['cases'].values():
        case['unchanged_entry_multiple']={str(n):horizon(x,case,n,common_entry) for n in (5,10)}
    for label, field, values in (
        ('terminal_multiple','terminal_owner_cash_multiple',(15,25,30)),
        ('claims_dilution','initial_claims_dilution_buffer',(0,.01,.03)),
        ('reserve_fraction','reserve_contract_liability_fraction',(.25,.75,1.0)),
        ('strategic_funding','strategic_funding_years_one_to_five',(0,165)),
        ('distribution_fraction','annual_distribution_of_funded_surplus',(0,1)),
        ('treasury_yield','after_tax_treasury_cash_yield',(0,.05)),
        ('capex_fraction','cash_capex_revenue_fraction',(.002,.02)),
        ('terminal_reserve_income','capitalize_required_reserve_income',(False,))):
        for value in values:
            y=copy.deepcopy(x)
            y['common_assumptions'][field]=value
            if label=='strategic_funding':
                y['common_assumptions']['strategic_funding_year_six_onward']=value
            case=build(y,y['scenarios']['working'])
            out['sensitivities'][f'{label}_{value}']={str(n):horizon(y,case,n,y['common_assumptions']['terminal_owner_cash_multiple']) for n in (5,10)}
    y=copy.deepcopy(x)
    y['scenarios']['working']['web_ebitda_margin']=[.4]*11
    case=build(y,y['scenarios']['working'])
    out['sensitivities']['keep_40_percent_web_margin']={str(n):horizon(y,case,n,20) for n in (5,10)}
    return out


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    result=calculate(json.loads((root/'inputs.json').read_text()))
    rendered=json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n'
    path=root/'results.json'
    if args.check:
        assert path.read_text()==rendered, 'results.json differs from deterministic calculation'
    else:
        path.write_text(rendered)
    print(json.dumps({k:{n:round(v['irr']*100,4) for n,v in c['horizons'].items()} for k,c in result['cases'].items()},indent=2))


if __name__=='__main__':
    main()
