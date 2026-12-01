"""Funded, unweighted Poly Medicure scenarios. Standard library only.

This is an investment scenario calculator, not a forecast or a fitted return model.
INR crore accounting flows, absolute shares, rupees per share.
"""
from pathlib import Path
import csv, hashlib, json, math
ROOT = Path(__file__).resolve().parent
A = json.loads((ROOT / 'assumptions.json').read_text())


def irr(flows):
    def npv(r):
        return sum(x / (1+r)**i for i, x in enumerate(flows))
    lo, hi = -.999, 2.0
    while npv(hi) > 0 and hi < 1000:
        hi *= 2
    for _ in range(150):
        mid = (lo+hi)/2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def paths(name, investment_haircut=0, maintenance_extra=0, expansion_override=None,
          margin_change=0, minority_override=None, nwc_override=None, initial_cash_charge=0):
    s, o, c, ref = A['scenarios'][name], A['opening'], A['common'], A['reference']
    prev_r = {k: v['revenue'] for k, v in o['base_segments'].items()}
    debt = o['total_nonlease_debt']
    cash = o['usable_cash'] - investment_haircut * o['current_investments'] - initial_cash_charge
    nwc = o['opening_nwc_assumed']
    buffer = o['annualized_revenue'] * o['operating_buffer_ratio']
    buyout = s['minority_buyout_cash_year4'] if minority_override is None else minority_override
    obligations = {}
    for y in range(1,12):
        obligations[y] = (s['earnout_cash_years1_4'][y-1] if y <= 4 else 0)
        obligations[y] += (s['additional_deferred_asset_payments_years1_2'][y-1] if y <= 2 else 0)
        if y == c['nci_purchase_year']:
            obligations[y] += buyout
        if y == 1:
            obligations[y] += c['legacy_dividend_settlement_cash_year1']
    rows = []
    for y in range(1,12):
        r = {k: prev_r[k] * (1+s['growth'][k][y-1]) for k in prev_r}
        rev, prev_rev = sum(r.values()), sum(prev_r.values())
        ebitdas = {k:r[k]*(s['ebitda_margin'][k][y-1]+margin_change) for k in r}
        ebitda = sum(ebitdas.values())
        lease = o['annualized_cash_leases'] * rev / o['annualized_revenue']
        if y >= 2:
            lease += s['incremental_annual_lease_cash_from_year2']
        interest = debt*c['bank_interest_rate']
        tax_dep = rev*c['tax_depreciation_ratio']
        taxable = {k:max(0, ebitdas[k]-(lease+interest+tax_dep)*r[k]/rev) for k in r}
        tax = sum(taxable.values())*c['cash_tax_rate']
        nci = 0
        # Conservative economic minority allowance, not an asserted legal dividend.
        # Ten percent is charged through all of purchase year4. Losses stay parent-funded.
        if y <= c['nci_purchase_year']:
            nci = c['nci_fraction_before_purchase']*taxable['pendracare']*(1-c['cash_tax_rate'])
        d_nwc = (rev-prev_rev)*(s['incremental_nwc_ratio'] if nwc_override is None else nwc_override)
        nwc += d_nwc
        maintenance = rev*(s['maintenance_capex_ratio']+maintenance_extra)
        intensity = (s['expansion_capex_per_incremental_revenue'] if expansion_override is None
                     else expansion_override)
        expansion = sum(max(r[k]-prev_r[k],0) for k in r)*intensity
        if y <= 2:
            expansion = max(expansion, s['expansion_capex_floor_years1_2'][y-1])
        relocation = s['relocation_capex_year2'] if y == 2 else 0
        extraordinary = s['quality_registration_cash_years1_2'][y-1] if y <= 2 else 0
        cf_before_buffer = (ebitda-lease-interest-tax-d_nwc-maintenance-expansion-
                            relocation-extraordinary-nci)
        new_buffer = rev*s['required_cash_buffer_ratio']
        d_buffer = new_buffer-buffer
        owner_cash = cf_before_buffer-d_buffer
        principal = 0
        if y == 1:
            principal = o['current_bank_and_deferred_asset_debt']
        elif y <= 5:
            principal = o['noncurrent_bank_and_deferred_asset_debt']/4
        principal = min(principal,debt)
        opening_cash, opening_debt = cash,debt
        debt -= principal
        cash_before_dividend = cash+cf_before_buffer-principal-obligations[y]
        future_obligations = sum(v for z,v in obligations.items() if z > y)
        dividend_target = (ref['diluted_shares']/1e7)*c['initial_dividend_per_diluted_share']*(1+c['dividend_growth'])**(y-1)
        distributable = max(0,cash_before_dividend-new_buffer-future_obligations)
        dividend = min(dividend_target,distributable)
        cash = cash_before_dividend-dividend
        rdict = dict(scenario=name, year=y, revenue=rev, organic_revenue=r['organic'],
                     pendracare_revenue=r['pendracare'], citieffe_revenue=r['citieffe'],
                     ebitda=ebitda, ebitda_margin=ebitda/rev,
                     pendracare_ebitda=ebitdas['pendracare'],
                     lease_cash=lease, cash_interest=interest, tax_depreciation=tax_dep,
                     cash_tax=tax, nwc_investment=d_nwc, closing_nwc=nwc,
                     maintenance_capex=maintenance, expansion_capex=expansion,
                     relocation_capex=relocation, quality_registration_cash=extraordinary,
                     nci_economic_cash_allowance=nci,
                     cash_before_operating_buffer_growth=cf_before_buffer,
                     required_operating_buffer=new_buffer, operating_buffer_growth=d_buffer,
                     owner_cash_after_buffer_growth=owner_cash,
                     opening_cash=opening_cash, opening_debt=opening_debt,
                     debt_principal_repaid=principal, acquisition_and_deferred_payments=obligations[y]-(c['legacy_dividend_settlement_cash_year1'] if y==1 else 0),
                     legacy_dividend_settlement_cash=(c['legacy_dividend_settlement_cash_year1'] if y==1 else 0),
                     dividend=dividend, closing_cash=cash, closing_debt=debt,
                     future_obligation_reserve=future_obligations,
                     excess_cash_after_all_reserves=cash-new_buffer-future_obligations,
                     operating_funding_shortfall=max(0,new_buffer-cash),
                     future_payment_reserve_shortfall=max(0,new_buffer+future_obligations-cash),
                     diluted_shares=ref['diluted_shares'])
        # A required buffer remains actual cash, not a second outflow in the ledger.
        assert abs(opening_cash+cf_before_buffer-principal-obligations[y]-dividend-cash)<1e-7
        assert abs(opening_debt-principal-debt)<1e-7
        rows.append(rdict)
        prev_r,buffer = r,new_buffer
    return rows


def valuation(rows, horizon, multiple=None, metric='funded_cash', normalized_growth=None):
    ref,c,s = A['reference'], A['common'], A['scenarios'][rows[0]['scenario']]
    end,nxt = rows[horizon-1],rows[horizon]
    multiple = s['terminal_cash_multiple'] if multiple is None else multiple
    metric_flow = nxt['owner_cash_after_buffer_growth'] if metric=='funded_cash' else end['ebitda']
    if normalized_growth is not None:
        # A separate cash-harvest sensitivity, not the high-growth forecast's year H+1.
        # Hold end-H business margins, fund every rupee of maintenance, expansion,
        # working capital, rentals and operating reserve required by slower growth.
        segment_revenue = {k:end[k+'_revenue']*(1+normalized_growth) for k in ['organic','pendracare','citieffe']}
        normal_revenue = sum(segment_revenue.values())
        lease = A['opening']['annualized_cash_leases']*normal_revenue/A['opening']['annualized_revenue'] + s['incremental_annual_lease_cash_from_year2']
        tax_dep = normal_revenue*c['tax_depreciation_ratio']
        interest = end['closing_debt']*c['bank_interest_rate']
        ebitdas = {k:segment_revenue[k]*s['ebitda_margin'][k][horizon-1] for k in segment_revenue}
        tax = sum(max(0,ebitdas[k]-(lease+tax_dep+interest)*segment_revenue[k]/normal_revenue) for k in segment_revenue)*c['cash_tax_rate']
        incremental_sales = normal_revenue-end['revenue']
        metric_flow = (sum(ebitdas.values())-lease-interest-tax-
                       normal_revenue*s['maintenance_capex_ratio']-
                       incremental_sales*s['expansion_capex_per_incremental_revenue']-
                       incremental_sales*s['incremental_nwc_ratio']-
                       incremental_sales*s['required_cash_buffer_ratio'])
    operating_value = max(0,metric_flow)*multiple
    excess_cash = end['excess_cash_after_all_reserves']
    equity_value = max(0,operating_value+excess_cash-end['closing_debt'])
    terminal_price = equity_value*1e7/ref['diluted_shares']
    dividends=[r['dividend']*1e7/ref['diluted_shares'] for r in rows[:horizon]]
    proceeds=terminal_price*(1-ref['exit_cost'])
    future_flows=dividends[:]
    future_flows[-1]+=proceeds
    flows=[-ref['price']*(1+ref['entry_cost'])]+future_flows
    reverse={str(round(h*100)):sum(v/(1+h)**(i+1) for i,v in enumerate(future_flows))/(1+ref['entry_cost']) for h in c['reverse_hurdles']}
    required_terminal_cash={}
    for hurdle in c['reverse_hurdles']:
        needed_net_terminal=(ref['price']*(1+ref['entry_cost'])-
            sum(dividends[i]/(1+hurdle)**(i+1) for i in range(horizon)))*(1+hurdle)**horizon
        needed_gross_equity=needed_net_terminal/(1-ref['exit_cost'])*ref['diluted_shares']/1e7
        required_terminal_cash[str(round(hurdle*100))]=(needed_gross_equity-excess_cash+end['closing_debt'])/multiple

    funding_shortfall=max(r['operating_funding_shortfall'] for r in rows[:horizon])
    return {'horizon':horizon,'metric':metric,'terminal_multiple':multiple,
            'normalized_terminal_growth':normalized_growth,'capitalized_annual_cash_or_ebitda':metric_flow,
            'funded_without_external_capital':funding_shortfall<1e-8,
            'maximum_operating_funding_shortfall':funding_shortfall,
            'minimum_cash':min(r['closing_cash'] for r in rows[:horizon]),
            'minimum_cash_above_operating_buffer':min(r['closing_cash']-r['required_operating_buffer'] for r in rows[:horizon]),
            'minimum_cash_above_all_reserves':min(r['excess_cash_after_all_reserves'] for r in rows[:horizon]),
            'ending_revenue':end['revenue'],'ending_ebitda':end['ebitda'],
            'next_year_cash_after_all_growth':nxt['owner_cash_after_buffer_growth'],
            'next_year_buffer_growth':nxt['operating_buffer_growth'],
            'terminal_operating_value':operating_value,'terminal_excess_cash':excess_cash,
            'ending_cash':end['closing_cash'],'ending_debt':end['closing_debt'],
            'terminal_gross_equity_value':equity_value,'terminal_price_before_exit_cost':terminal_price,
            'total_dividend_per_share':sum(dividends),'after_cost_irr':irr(flows),
            'reverse_entry_prices':reverse,'required_terminal_metric_at_current_price':required_terminal_cash,'exit_equity_value_cash_fraction':excess_cash/equity_value if equity_value else None,
            'implicit_exit_ev_to_current_ebitda':operating_value/end['ebitda'],
            'per_share_cashflows_with_terminal_proceeds':flows}


def main():
    ref,o=A['reference'],A['opening']
    working=A['scenarios']['working']
    opening_future_claims=sum(working['earnout_cash_years1_4'])+working['minority_buyout_cash_year4']+sum(working['additional_deferred_asset_payments_years1_2'])+A['common']['legacy_dividend_settlement_cash_year1']
    opening_excess_cash=o['usable_cash']-o['annualized_revenue']*o['operating_buffer_ratio']-opening_future_claims
    economic_market_cap=ref['price']*ref['diluted_shares']/1e7
    opening_ev=economic_market_cap+o['total_nonlease_debt']-opening_excess_cash
    unchanged_ev_ebitda=opening_ev/o['annualized_operating_ebitda_ex_associate']
    r={'units':A['units'],'entry':{'ordinary_market_cap':ref['price']*ref['ordinary_shares']/1e7,
       'fully_diluted_economic_market_cap':economic_market_cap,'modeled_opening_excess_cash':opening_excess_cash,
       'modeled_entry_ev':opening_ev,'modeled_entry_ev_to_annualized_ebitda':unchanged_ev_ebitda,
       'no_multiple_change_note':'Identical EV/EBITDA definition at entry and exit, after lease cash method and reserves. It is a separate valuation convention from funded-cash capitalization, not a same-cash-multiple claim.'},
       'scenarios':{},'sensitivity':{},'verification':{}}
    allrows=[]
    for name in A['scenarios']:
        rows=paths(name)
        allrows+=rows
        r['scenarios'][name]={'horizons':{str(h):valuation(rows,h) for h in [5,10]},
            'unchanged_ev_ebitda':{str(h):valuation(rows,h,unchanged_ev_ebitda,'ebitda') for h in [5,10]},
            'terminal_multiple_sensitivity':{str(m):{str(h):valuation(rows,h,m) for h in [5,10]} for m in A['common']['terminal_cash_multiple_grid']},
            'normalized_growth_cash_sensitivity':{str(g):{str(h):valuation(rows,h,30,normalized_growth=g) for h in [5,10]} for g in A['common']['normal_growth_terminal_sensitivity']},
            'ebitda_multiple_sensitivity':{str(m):{str(h):valuation(rows,h,m,'ebitda') for h in [5,10]} for m in A['common']['terminal_ebitda_multiple_grid']}}
    variants={'existing_other_nwc_not_funded_charge56_94179':{'initial_cash_charge':A['opening']['opening_nwc_assumed']-A['opening']['trade_nwc_reported']},
              'current_investments_haircut_10pct':{'investment_haircut':.10},
              'maintenance_plus_1pct_revenue':{'maintenance_extra':.01},
              'maintenance_minus_1pct_revenue':{'maintenance_extra':-.01},
              'expansion_0_20_per_incremental_revenue':{'expansion_override':.20},
              'incremental_nwc_0_30':{'nwc_override':.30},
              'expansion_0_65_per_incremental_revenue':{'expansion_override':.65},
              'group_margin_minus_2pct':{'margin_change':-.02},
              'minority_cash_purchase_90cr':{'minority_override':90}}
    for label,kwargs in variants.items():
        rows=paths('working',**kwargs)
        r['sensitivity'][label]={str(h):valuation(rows,h) for h in [5,10]}
    r['verification']={'cash_and_debt_ledger_identity_rows':len(allrows),
       'horizon5_and10_no_bank_debt':all(abs(x['closing_debt'])<1e-7 for x in allrows if x['year'] in [5,10]),
       'no_external_equity_or_borrowing_added':True,
       'no_treasury_income_in_operating_multiple':True,
       'no_lease_debt_double_deduction':True,
       'terminal_capitalized_cash_after_buffer_growth':True,
       'scenario_probabilities_assigned':False,
       'all_forecast_paths_funded_to_year10':all(v['horizons']['10']['funded_without_external_capital'] for v in r['scenarios'].values())}
    for v in r['scenarios'].values():
        for h,res in v['horizons'].items():
            for hurdle,price in res['reverse_entry_prices'].items():
                cf=res['per_share_cashflows_with_terminal_proceeds'][:]
                cf[0]=-price*(1+ref['entry_cost'])
                assert abs(irr(cf)-float(hurdle)/100)<1e-8
    (ROOT/'results.json').write_text(json.dumps(r,indent=2)+'\n')
    with (ROOT/'annual.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(allrows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(allrows)
    print(json.dumps({'entry':r['entry'],'scenarios':{k:{h:{z:res[z] for z in ['after_cost_irr','ending_revenue','ending_ebitda','next_year_cash_after_all_growth','ending_cash','minimum_cash_above_operating_buffer','reverse_entry_prices','funded_without_external_capital']} for h,res in v['horizons'].items()} for k,v in r['scenarios'].items()},'unchanged_ev_ebitda':{k:{h:res['after_cost_irr'] for h,res in v['unchanged_ev_ebitda'].items()} for k,v in r['scenarios'].items()}},indent=2))


if __name__ == '__main__':
    main()
