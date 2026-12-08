"""Conditional funded Daikin case. Standard library, Python 3.12.14.

All monetary model fields are JPY bn, shares million, per-share values JPY.
Annual dates are one-year increments from the 7 December 2026 reference.
Source FY2026 guidance is a run-rate anchor, not a full future-year cash receipt.
"""
import copy
import csv
import json
import math
import pathlib
import platform
import sys

ROOT = pathlib.Path(__file__).resolve().parent

def per_share(cash, shares):
    return cash * 1000.0 / shares

def irr(flows):
    if not any(x > 0 for x in flows[1:]):
        return None
    def value(rate):
        return sum(c / (1 + rate) ** i for i, c in enumerate(flows))
    lo, hi = -0.95, 5.0
    if value(lo) * value(hi) >= 0:
        return None
    for _ in range(140):
        mid = (lo + hi) / 2
        if value(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

def opening(d):
    a, r = d['opening'], d['reported']
    b, s = r['september_balance'], r['shares']
    shares_basic = (s['issued_september'] - s['treasury_september']) / 1e6
    interim_cash = shares_basic * a['interim_dividend_paid_after_september_per_share'] / 1000
    return {'basic_shares_m':shares_basic,'interim_dividend_cash':interim_cash,
            'cash':b['cash_equivalents'] - interim_cash - a['post_september_bond_redemption_assumed'] - a['deduct_pledged_cash'],
            'term_deposits':b['cash_and_deposits'] - b['cash_equivalents'],
            'current_bank':b['short_bank'] + b['current_long_bank'],
            'commercial_paper':b['commercial_paper'],'noncurrent_bank':b['noncurrent_long_bank'],
            'bonds':sum(x['principal'] for x in a['bonds']),
            'nwc':b['trade_receivables'] + b['inventories'] - b['trade_payables'],
            'pension':b['retirement_liability']}

def terminal_cash(d, sc, core_sales, option_sales=0.0, growth=None):
    c = d['common']
    g = c['terminal_growth'] if growth is None else growth
    sales = (core_sales + option_sales) * (1 + g)
    old_sales = core_sales + option_sales
    ebita = core_sales * (1+g) * sc['core_ebita_margins'][-1] + option_sales * (1+g) * sc['option_ebita_margin']
    # Ongoing product development is included in the core margin and separately identified.
    option_rd = option_sales * (1+g) * 0.04
    ebita -= option_rd
    da = sales * c['ordinary_depreciation_rate']
    lease_interest = sales * c['lease_interest_rate_of_sales']
    commitment_fee = c['annual_commitment_fee'] * sales/d['opening']['starting_sales']
    tax = max(0, ebita - lease_interest - commitment_fee) * c['tax_rate']
    maintenance = sales * c['maintenance_capex_rate']
    leases = sales * c['cash_lease_principal_rate']
    acquisitions = sales * c['terminal_acquisition_rate']
    acquired_sales = acquisitions / c['acquisition_price_to_sales']
    organic_added_sales = max(0, sales-old_sales-acquired_sales)
    # Acquisition consideration already purchases the acquired capacity and NWC.
    growth_capex = organic_added_sales * c['growth_capex_per_added_sales']
    nwc = organic_added_sales * c['nwc_rate']
    reserve_growth = max(0, g) * max(0, old_sales - ebita/(1+g) - da/(1+g)) / 12 * c['minimum_operating_cash_months']
    cash = ebita + da - lease_interest - commitment_fee - tax - maintenance - growth_capex - nwc - leases - acquisitions - reserve_growth
    return {'forward_sales':sales,'ebita':ebita,'depreciation_ex_goodwill':da,'lease_interest':lease_interest,
            'tax_without_financial_debt_shield':tax,'commitment_fee':commitment_fee,'maintenance':maintenance,'growth_capex':growth_capex,
            'working_capital':nwc,'lease_principal':leases,'acquisitions':acquisitions,
            'incremental_operating_cash_reserve':reserve_growth,'option_rd':option_rd,
            'acquired_sales_within_total_growth':acquired_sales,'organic_added_sales':organic_added_sales,
            'funded_unlevered_group_cash':cash,'terminal_growth':g}

def retained_multiple(d):
    o, c, a = opening(d), d['common'], d['opening']
    sc = copy.deepcopy(d['scenarios']['working'])
    # Calibrate to current-run-rate economics, not a future target margin.
    sc['core_ebita_margins'][-1] = (d['reported']['fy2026_guidance']['operating_profit'] + 55.0) / a['starting_sales']
    t = terminal_cash(d, sc, a['starting_sales'])
    reserve = (a['starting_sales'] - (a['starting_sales']*sc['core_ebita_margins'][-1] + a['starting_sales']*c['ordinary_depreciation_rate'])) / 12
    debt = o['current_bank'] + o['commercial_paper'] + o['noncurrent_bank'] + o['bonds']
    equity = d['price']['value'] * a['model_diluted_shares_m'] / 1000
    ev = (equity + debt - o['cash'] - o['term_deposits'] + reserve + o['pension']) / (1-c['minority_claim_rate'])
    return {'equity_value':equity,'synthetic_financial_debt':debt,'synthetic_cash':o['cash'],
            'term_deposits':o['term_deposits'],'required_operating_cash':reserve,'enterprise_value_proxy':ev,
            'normalized_terminal_cash':t,'multiple':ev / t['funded_unlevered_group_cash']}

def run_path(d, name, current_multiple, stress=None, growth_override=None):
    a, c = d['opening'], d['common']
    sc, st, o = copy.deepcopy(d['scenarios'][name]), stress or {}, opening(d)
    if growth_override is not None:
        sc['core_growth'] = [growth_override] * c['years']
    cash = o['cash'] - st.get('unobserved_opening_cash_loss',0)
    term = o['term_deposits']
    current_bank, cp, noncurrent = o['current_bank'], o['commercial_paper'], o['noncurrent_bank']
    bank_schedule = {i:o['noncurrent_bank']/len(a['noncurrent_bank_proxy_due_years']) for i in a['noncurrent_bank_proxy_due_years']}
    if st.get('accelerate_noncurrent_bank_to_year'):
        bank_schedule = {st['accelerate_noncurrent_bank_to_year']:o['noncurrent_bank']}
    bonds = copy.deepcopy(a['bonds'])
    pension, nwc, goodwill, core_sales, prev_sales = o['pension'], o['nwc'], a['starting_goodwill'], a['starting_sales'], a['starting_sales']
    rows, acquisition_evaluations = [], []
    acquisitions_cumulative = 0.0
    for i in range(1,c['years']+1):
        year = c['first_calendar_year'] + i - 1
        open_cash, open_debt = cash, current_bank+cp+noncurrent+sum(x['principal'] for x in bonds)
        organic_start = core_sales
        organic_sales = core_sales*(1+sc['core_growth'][i-1])
        previous_option_sales = sc['option_sales'][i-2] if i>1 else 0.0
        option_sales = sc['option_sales'][i-1]
        option_rd, option_capex = sc['option_rd'][i-1], sc['option_capex'][i-1]
        increment = st.get('bank_rate_increment',0)
        financial_interest = current_bank*(a['bank_short_rate']+increment) + cp*(a['commercial_paper_rate']+increment) + noncurrent*(a['bank_long_rate']+increment) + sum(x['principal']*x['coupon'] for x in bonds)
        bank_repaid = bank_schedule.get(i,0)
        principal = bank_repaid + sum(x['principal'] for x in bonds if x['due_year']==year)
        if i==a['current_bank_due_year']:
            principal += current_bank+cp
        next_due = bank_schedule.get(i+1,0)+sum(x['principal'] for x in bonds if x['due_year']==year+1)
        release = term if i==a['term_deposits_release_year'] and not st.get('term_deposits_unavailable') else 0.0
        pension_paid = min(pension,o['pension']/c['years'])
        cash_call = st.get('first_year_unanticipated_cash_call',0) if i==1 else 0
        budget_remaining = max(0,5*c['acquisition_budget_first_five_years']-acquisitions_cumulative)
        acquisition_desired = budget_remaining/(6-i) if i<=5 else (organic_sales+option_sales)*c['later_acquisitions_rate']
        def evaluate_acquisition(spend):
            acquired_runrate = spend/c['acquisition_price_to_sales']
            recognized_acquired_sales = acquired_runrate*c['acquisition_first_year_recognition_fraction']
            recognized_core_sales = organic_sales+recognized_acquired_sales
            total_sales = recognized_core_sales+option_sales
            local_ebita = recognized_core_sales*sc['core_ebita_margins'][i-1]+option_sales*sc['option_ebita_margin']-option_rd
            local_da = total_sales*c['ordinary_depreciation_rate']
            local_lease_principal = total_sales*c['cash_lease_principal_rate']
            local_lease_interest = total_sales*c['lease_interest_rate_of_sales']
            local_fee = c['annual_commitment_fee']*total_sales/a['starting_sales']
            local_tax = max(0,local_ebita-financial_interest-local_lease_interest-local_fee)*c['tax_rate']
            local_maintenance = max(total_sales,a['starting_sales'])*c['maintenance_capex_rate']
            # Purchased capacity and working capital are within acquisition consideration.
            local_growth_capex = (max(0,organic_sales-organic_start)+max(0,option_sales-previous_option_sales))*c['growth_capex_per_added_sales']
            local_topup = max(0,c['cash_capex_floor_first_five_years']-local_maintenance-local_growth_capex) if i<=5 else 0
            local_capex = local_maintenance+local_growth_capex+local_topup+option_capex
            acquired_nwc = acquired_runrate*c['nwc_rate']
            next_nwc = max(nwc+acquired_nwc,(organic_sales+acquired_runrate+option_sales)*c['nwc_rate'])
            local_nwc_use = next_nwc-nwc-acquired_nwc
            local_nci = max(c['minority_cash_floor_base']*total_sales/a['starting_sales'],max(0,local_ebita-financial_interest-local_lease_interest-local_tax)*c['minority_claim_rate'])
            local_funded_cash = local_ebita+local_da-financial_interest-local_lease_interest-local_fee-local_tax-local_capex-local_lease_principal-spend-local_nwc_use-pension_paid-local_nci-cash_call
            local_reserve = max(0,total_sales-local_ebita-local_da)/12*c['minimum_operating_cash_months']
            local_required = local_reserve+next_due*c['prefund_next_year_principal_fraction']
            local_available = cash+release+local_funded_cash-principal
            dividend_priority = a['model_diluted_shares_m']*370/1000 if st.get('force_dividend_370_jpy') else 0
            result={'sales':total_sales,'core_sales':recognized_core_sales,'acquired_sales_recognized':recognized_acquired_sales,
                'acquired_sales_runrate':acquired_runrate,'acquired_nwc_non_cash':acquired_nwc,'ebita':local_ebita,'da':local_da,
                'lease_principal':local_lease_principal,'lease_interest':local_lease_interest,'commitment_fee':local_fee,'tax':local_tax,'maintenance':local_maintenance,
                'growth_capex':local_growth_capex,'capex_topup':local_topup,'total_capex':local_capex,'nwc_use':local_nwc_use,'next_nwc':next_nwc,
                'nci_cash':local_nci,'funded_cash':local_funded_cash,'reserve':local_reserve,'required_cash':local_required,
                'available':local_available,'reserve_surplus':local_available-local_required-dividend_priority}
            acquisition_evaluations.append({'period':i,'acquisition_spend':spend,'reserve_surplus':result['reserve_surplus'],
                'sales':total_sales,'cash_before_distribution':local_available,'required_cash':local_required})
            return result
        chosen=evaluate_acquisition(acquisition_desired)
        acquisitions=acquisition_desired
        if chosen['reserve_surplus']<0:
            zero=evaluate_acquisition(0.0)
            acquisitions=0.0
            chosen=zero
            if zero['reserve_surplus']>=0:
                lo,hi=0.0,acquisition_desired
                for _ in range(55):
                    mid=(lo+hi)/2
                    trial=evaluate_acquisition(mid)
                    if trial['reserve_surplus']>=0:lo=mid
                    else:hi=mid
                acquisitions=lo
                chosen=evaluate_acquisition(acquisitions)
        sales,recognized_core_sales=chosen['sales'],chosen['core_sales']
        ebita,da=chosen['ebita'],chosen['da']
        lease_principal,lease_interest,tax=chosen['lease_principal'],chosen['lease_interest'],chosen['tax']
        maintenance,growth_capex,capex_topup,total_capex=chosen['maintenance'],chosen['growth_capex'],chosen['capex_topup'],chosen['total_capex']
        nwc_use,nwc=chosen['nwc_use'],chosen['next_nwc']
        nci_cash,funded_cash=chosen['nci_cash'],chosen['funded_cash']
        reserve,required_cash,available=chosen['reserve'],chosen['required_cash'],chosen['available']
        rd_core = c['rd_core_budgets_first_five_years'][i-1] if i<=5 else recognized_core_sales*c['later_rd_rate']
        acquisitions_cumulative+=acquisitions
        amort = goodwill*c['goodwill_amortization_rate'] + acquisitions*c['goodwill_fraction_of_acquisitions']*c['goodwill_amortization_rate']/2
        goodwill += acquisitions*c['goodwill_fraction_of_acquisitions'] - amort
        reported_style_ebit = ebita-amort
        pension -= pension_paid
        if i==a['current_bank_due_year']:
            current_bank=cp=0.0
        noncurrent = max(0,noncurrent-bank_repaid)
        bonds = [x for x in bonds if x['due_year']!=year]
        debt = current_bank+cp+noncurrent+sum(x['principal'] for x in bonds)
        term -= release
        distribution = max(0,available-required_cash)
        if st.get('force_dividend_370_jpy'):
            distribution=max(distribution,a['model_diluted_shares_m']*370/1000)
        cash = available-distribution
        gap = max(0,required_cash-cash)
        assert abs(open_cash+release+funded_cash-principal-distribution-cash)<1e-7
        assert abs(open_debt-principal-debt)<1e-7
        rows.append({'scenario':name,'period':i,'calendar_year':year,'sales':sales,'core_sales':recognized_core_sales,'option_sales':option_sales,
            'core_growth':sc['core_growth'][i-1],'core_ebita_margin':sc['core_ebita_margins'][i-1],
            'acquired_sales_recognized':chosen['acquired_sales_recognized'],'acquired_sales_runrate':chosen['acquired_sales_runrate'],
            'closing_core_sales_runrate':organic_sales+chosen['acquired_sales_runrate'],
            'acquired_nwc_non_cash':chosen['acquired_nwc_non_cash'],'acquisition_desired':acquisition_desired,
            'acquisition_deferral_this_year':acquisition_desired-acquisitions,
            'five_year_acquisition_budget_remaining':max(0,500-acquisitions_cumulative),
            'core_rd_included_in_margin':rd_core,'incremental_option_rd':option_rd,'ebita':ebita,'goodwill_amortization':amort,
            'reported_style_ebit':reported_style_ebit,'depreciation_ex_goodwill':da,'financial_interest':financial_interest,
            'lease_interest':lease_interest,'corporate_cash_tax':tax,'maintenance_capex':maintenance,'growth_capex':growth_capex,
            'commitment_fee':chosen['commitment_fee'],
            'strategic_capex_topup':capex_topup,'incremental_option_capex':option_capex,'total_cash_capex':total_capex,
            'dx_subset_not_additional':c['dx_subset_of_cash_capex_first_five_years'] if i<=5 else 0,
            'lease_principal':lease_principal,'acquisitions':acquisitions,'nwc_investment':nwc_use,'closing_nwc':nwc,
            'minority_cash_claim':nci_cash,'legacy_pension_payment':pension_paid,'remaining_pension_claim':pension,
            'unanticipated_cash_call':cash_call,'funded_cash_before_principal':funded_cash,'opening_cash':open_cash,
            'term_deposits_released':release,'unreleased_term_deposits':term,'principal_paid':principal,
            'opening_financial_debt':open_debt,'closing_financial_debt':debt,'required_operating_cash':reserve,
            'next_year_principal_reserve':next_due,'required_closing_cash':required_cash,'closing_cash':cash,
            'funding_gap':gap,'distribution':distribution,'distribution_per_share':per_share(distribution,a['model_diluted_shares_m']),
            'indicative_dividend_floor_370_jpy':a['model_diluted_shares_m']*370/1000,
            'dividend_floor_shortfall':max(0,a['model_diluted_shares_m']*370/1000-distribution)})
        prev_sales=sales
        core_sales=organic_sales+chosen['acquired_sales_runrate']
    out={'annual':rows,'acquisition_funding_evaluations':acquisition_evaluations,
        'funded_all_years':all(x['funding_gap']<1e-7 for x in rows),'five_year_acquisition_budget_completed':rows[4]['five_year_acquisition_budget_remaining']<1e-7,'horizons':{}}
    for h in (5,10):
        last=rows[h-1]
        tc=terminal_cash(d,sc,last['closing_core_sales_runrate'],last['option_sales'])
        funded=all(x['funding_gap']<1e-7 for x in rows[:h])
        conventions={}
        for convention,mult in [('primary',1/(c['terminal_discount_rate']-c['terminal_growth'])),('retained_current',current_multiple)]:
            ev=tc['funded_unlevered_group_cash']*mult
            minority_value=ev*c['minority_claim_rate']
            # Unavailable deposits are excluded even at exit in the stress.
            equity=ev-minority_value-last['closing_financial_debt']+last['closing_cash']-last['required_operating_cash']-last['remaining_pension_claim']
            exit_value=per_share(max(0,equity),a['model_diluted_shares_m'])*(1-c['exit_cost'])
            flows=[-d['price']['value']*(1+c['entry_cost'])]+[r['distribution_per_share'] for r in rows[:h]]
            flows[-1]+=exit_value
            conventions[convention]={'multiple':mult,'terminal_enterprise_value':ev,'terminal_minority_claim':minority_value,
                'terminal_equity_value':equity,'terminal_exit_per_share_after_cost':exit_value,'cashflows_jpy_per_share':flows,
                'funded_to_horizon':funded,'irr_jpy':irr(flows) if funded else None,
                'price_for_hurdle':{str(round(rate*100)):sum(v/(1+rate)**i for i,v in enumerate(flows) if i)/(1+c['entry_cost']) if funded else None for rate in c['analytical_hurdles']},
                'fx_translation_irr':{str(fx):irr([flows[0]]+[v*(1+fx)**i for i,v in enumerate(flows[1:],1)]) if funded else None for fx in c['fx_jpy_inr_translation_rates']},
                'terminal_share_of_undiscounted_receipts':exit_value/sum(flows[1:]) if sum(flows[1:])>0 else None}
        out['horizons'][str(h)]={'conventions':conventions,'terminal_cash_bridge':tc,
            'maximum_funding_gap':max(r['funding_gap'] for r in rows[:h]),
            'cumulative_capex':sum(r['total_cash_capex'] for r in rows[:h]),
            'cumulative_acquisitions':sum(r['acquisitions'] for r in rows[:h]),
            'cumulative_rd':sum(r['core_rd_included_in_margin']+r['incremental_option_rd'] for r in rows[:h]),
            'cumulative_lease_principal':sum(r['lease_principal'] for r in rows[:h]),
            'cumulative_nwc_investment':sum(r['nwc_investment'] for r in rows[:h]),
            'cumulative_distribution_per_share':sum(r['distribution_per_share'] for r in rows[:h])}
    return out

def historical_bridges(d):
    r=d['reported']['h1_2026']
    partial=r['cfo']-r['cash_ppe']-r['lease_principal']
    cash_after_investment_claims=partial-r['other_investing']-r['business_acquisitions']-r['subsidiary_acquisitions']-r['minority_dividends']-r['other_financing']
    net_financial_borrowing=r['net_short_borrowings']+r['long_borrowing_proceeds']-r['long_borrowing_repayments']+r['bond_proceeds']-r['bond_redemption']
    reconciled_cash=r['cash_beginning']+r['cfo']+r['reported_investing_cashflow']+r['reported_financing_cashflow']+r['fx_cash_change']+r['cash_reporting_period_change']
    s=d['reported']['shares']
    acquired=s['may13_acquired']+sum(s['adjustments'])
    return {'h1_partial_cfo_less_ppe_less_lease':partial,'h1_after_other_investment_acquisitions_minority_other_financing':cash_after_investment_claims,
            'h1_net_financial_borrowings':net_financial_borrowing,'h1_net_security_purchase':r['security_purchase']-r['security_sale'],
            'h1_after_net_security_purchase':cash_after_investment_claims-r['security_purchase']+r['security_sale'],
            'h1_cash_calculated_from_reported_subtotals':reconciled_cash,'h1_cash_rounding_difference':reconciled_cash-r['cash_ending'],
            'shares_acquired_fcsr':acquired,'net_other_treasury_disposals_inferred':s['treasury_march']+acquired-s['treasury_september'],
            'basic_outside_treasury_september':s['issued_september']-s['treasury_september'],
            'model_dilution_allowance_shares':d['opening']['model_diluted_shares_m']*1e6-(s['issued_september']-s['treasury_september']),
            'warning':'Interest and income taxes already reduce CFO. Time deposits are a liquidity transfer, not an operating expense. This historical diagnostic is not normalized annual owner cash.'}

def reverse_growth(d,current):
    output=[]
    # Every grid and root evaluation is preserved. No silent selection of a successful trial.
    grid=[]
    for step in range(-10,41):
        g=step/100
        path=run_path(d,'working',current,growth_override=g)
        grid.append({'growth':g,'funded':path['funded_all_years'],
            'horizons':{str(h):{k:v['irr_jpy'] for k,v in path['horizons'][str(h)]['conventions'].items()} for h in (5,10)}})
    trials=[]
    for h in (5,10):
        for conv in ('primary','retained_current'):
            for hurdle in d['common']['analytical_hurdles']:
                bracket=None
                for left,right in zip(grid,grid[1:]):
                    x,y=left['horizons'][str(h)][conv],right['horizons'][str(h)][conv]
                    if x is not None and y is not None and x<=hurdle<=y:
                        bracket=(left['growth'],right['growth'])
                        break
                solution=None
                if bracket:
                    lo,hi=bracket
                    for _ in range(45):
                        g=(lo+hi)/2
                        result=run_path(d,'working',current,growth_override=g)
                        value=result['horizons'][str(h)]['conventions'][conv]['irr_jpy']
                        trials.append({'horizon':h,'convention':conv,'hurdle':hurdle,'growth':g,'irr':value,'funded':result['funded_all_years']})
                        if value is None:
                            break
                        if value<hurdle:lo=g
                        else:hi=g
                    else:solution=(lo+hi)/2
                output.append({'horizon':h,'convention':conv,'hurdle':hurdle,'required_constant_core_growth':solution,
                    'status':'FOUND_FUNDED_BRACKET' if solution is not None else 'NO_FUNDED_BRACKET_IN_MINUS10_TO_40_PERCENT_GRID'})
    return {'solutions':output,'grid':grid,'root_evaluations':trials}

def main():
    assert sys.version_info[:3]==(3,12,14),sys.version
    d=json.loads((ROOT/'inputs.json').read_text())
    current=retained_multiple(d)
    paths={name:run_path(d,name,current['multiple']) for name in d['scenarios']}
    stresses={name:run_path(d,st['scenario'],current['multiple'],stress=st) for name,st in d['stresses'].items()}
    reverse=reverse_growth(d,current['multiple'])
    sd=copy.deepcopy(d)
    sd['opening']['model_diluted_shares_m']=d['sensitivities']['fcsr_upper_share_count_m']
    share_case=run_path(sd,'working',current['multiple'])
    terminal_grid=[]
    for horizon in (5,10):
        row=paths['working']['annual'][horizon-1]
        for growth in d['sensitivities']['terminal_growth_rates']:
            tc=terminal_cash(d,d['scenarios']['working'],row['closing_core_sales_runrate'],row['option_sales'],growth=growth)
            for discount in d['sensitivities']['terminal_discount_rates']:
                ev=tc['funded_unlevered_group_cash']/(discount-growth)
                equity=ev*(1-d['common']['minority_claim_rate'])-row['closing_financial_debt']+row['closing_cash']-row['required_operating_cash']-row['remaining_pension_claim']
                flows=[-d['price']['value']*(1+d['common']['entry_cost'])]+[r['distribution_per_share'] for r in paths['working']['annual'][:horizon]]
                flows[-1]+=per_share(max(0,equity),d['opening']['model_diluted_shares_m'])*(1-d['common']['exit_cost'])
                terminal_grid.append({'horizon':horizon,'terminal_growth':growth,'discount_rate':discount,'multiple':1/(discount-growth),
                    'funded_terminal_cash':tc['funded_unlevered_group_cash'],'irr_jpy':irr(flows),'cashflows':flows})
    customer_boundary=[{'assumed_jpy_per_kwh':tariff,'measured_annual_kwh_saved':7912,
        'gross_annual_energy_value_jpy':7912*tariff,'three_year_undiscounted_ceiling_before_installation_service_financing_and_maintenance_jpy':7912*tariff*3} for tariff in (20,30,40)]
    result={'runtime':platform.python_version(),'reference_price':d['price'],'opening':opening(d),'historical_bridges':historical_bridges(d),
        'retained_current_calibration':current,'scenarios':paths,'stresses':stresses,'reverse_growth':reverse['solutions'],
        'fcsr_upper_share_count_sensitivity':share_case,'terminal_sensitivity_grid':terminal_grid,'customer_value_boundaries':customer_boundary,
        'status':'CONDITIONAL_RESEARCH_ONLY','probabilities':None,'expected_return':None,'live_capital_allowed':False}
    (ROOT/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (ROOT/'reverse_growth_trials.json').write_text(json.dumps(reverse,indent=2,allow_nan=False)+'\n')
    for filename,collection in [('annual.csv',paths),('stress_annual.csv',stresses)]:
        rows=[]
        for path_name,path in collection.items():
            rows.extend({'path_name':path_name,**row} for row in path['annual'])
        with (ROOT/filename).open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps({'retained_multiple':current['multiple'],'scenarios':{k:{'funded':v['funded_all_years'],'max_gap':max(r['funding_gap'] for r in v['annual']),
        'irr':{h:{q:qq['irr_jpy'] for q,qq in hv['conventions'].items()} for h,hv in v['horizons'].items()}} for k,v in paths.items()},
        'stress_gaps':{k:max(r['funding_gap'] for r in v['annual']) for k,v in stresses.items()}},indent=2))

if __name__=='__main__':main()
