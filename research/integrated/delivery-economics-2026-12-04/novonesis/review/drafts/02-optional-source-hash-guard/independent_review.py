#!/usr/bin/env python3
"""Independent arithmetic audit. Does not import or execute the author's calculator.

Run under Python 3.12.14 after the author's inputs and results are frozen.
This is dependent numerical verification, not investment-validation evidence.
"""
import copy
import csv
import hashlib
import json
import math
import platform
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
# Actual retained publisher bytes were hashed in the review session. References
# remain reproducible without requiring publisher PDFs in the repository.
SOURCE_ORIGINAL_HASHES = {'nine-months-2026.pdf': '4b63628a1f74debbce8086d2ca13a5f0342cddb77fbfe520c8e41c1dc36cf94a', 'annual-2025.pdf': 'dd3bf837735c9cd24760e717099568a0fe012707cb97536ca199e5e2ea98a2dc', 'articles-2026.pdf': 'f1d474d8b71ec4b5db048c52211b58c5af623d80e1b6985ba1922fb7a4d308ce', 'buyback-20261130.pdf': '63f441e0018dc0e1422d85a08193df2c0daf9868b8cf6b38a0587e0e7a7e618c'}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def opening(x, shock=0.0):
    sec = x['security']
    a = x['opening_bridge_assumptions']
    q = x['reported']['nine_months_2026']
    rev = x['reported']['fy2025']['revenue'] * (1 + a['fy2026_reported_sales_growth'])
    eb = rev * a['fy2026_adjusted_ebitda_margin']
    ce = rev * a['fy2026_gross_capex_ratio']
    last_eb = eb - q['adjusted_ebitda']
    last_ce = ce - q['gross_capex']
    last_special = a['fy2026_special_cash_cost'] - a['nine_months_special_cost']
    last_op = last_eb + a['q4_working_capital_release'] - sum([
        last_special, a['q4_lease_total_cash'], a['q4_nonlease_operating_cash_interest'], a['q4_cash_tax']])
    residual = q['cash'] + last_op - last_ce + shock - sum([
        a['microbiogen_cash_paid_20261001'], a['remaining_2026_buybacks_from_20260930'],
        a['legacy_claim_cash_reserve'], a['derivative_settlement_reserve'], a['maximum_legacy_feed_deferred_reserve']])
    reserve = rev * a['operating_cash_floor_ratio']
    facility = max(reserve-residual, 0) / (1-x['debt']['bridge_interest_rate']/4)
    facility_interest = facility*x['debt']['bridge_interest_rate']/4
    cash = residual + facility - facility_interest
    issued = sec['issued_a_shares_m'] + sec['issued_b_shares_m'] - sec['treasury_b_shares_m_asof_20261127']
    options = sec['legacy_options_m_asof_20251231'] * max(0, 1-sec['legacy_options_weighted_exercise_dkk']/sec['reference_close_dkk'])
    shares = issued + options + sec['legacy_performance_shares_m_asof_20251231']
    loan = q['bank_debt'] + q['mortgage_debt'] + facility + sum(b['face'] for b in x['debt']['bonds'])
    market = shares * sec['reference_close_dkk']/sec['dkk_per_eur']
    ev = market+loan+a['microbiogen_deferred_2027']-max(0, cash-reserve)
    rent_special_eb = eb-rev*x['common']['lease_cash_ratio']-a['fy2026_special_cash_cost']
    return {
        'projected_fy2026_revenue':rev, 'projected_fy2026_adjusted_ebitda':eb,
        'projected_fy2026_gross_capex':ce, 'q4_ebitda':last_eb, 'q4_gross_capex':last_ce,
        'q4_special_cash':last_special, 'q4_operating_cash_proxy':last_op,
        'q4_cash_after_capex_before_acquisitions_buybacks_claims':last_op-last_ce,
        'projected_fy2026_cash_tax':q['cash_tax']+a['q4_cash_tax'],
        'cash_before_facility_after_known_uses_and_analytical_reserves':residual,
        'cash_at_model_start':cash,'operating_cash_floor':reserve,
        'opening_bridge_debt':facility,'opening_bridge_interest':facility_interest,
        'financial_debt_at_face_excluding_leases_derivatives':loan,
        'microbiogen_pending_deferred_claim_in_entry_ev':a['microbiogen_deferred_2027'],
        'maximum_feed_deferred_reserve_deducted_once_from_cash':a['maximum_legacy_feed_deferred_reserve'],
        'economic_shares_m_asof_20261127':issued,'legacy_option_equivalent_dilution_m':options,
        'modeled_fully_diluted_shares_m':shares,'reference_price_eur':sec['reference_close_dkk']/sec['dkk_per_eur'],
        'reference_price_inr_at_ecb':sec['reference_close_dkk']/sec['dkk_per_eur']*sec['inr_per_eur'],
        'modeled_diluted_market_cap_eur_m':market,
        'reference_enterprise_value_excluding_operating_cash_eur_m':ev,
        'retained_current_ev_to_forward_ebitda_after_rent_special':ev/rent_special_eb,
        'equal_five_percent_nominal_dividend_threshold_eur_m':shares*sec['nominal_dkk_per_share']*0.05/sec['dkk_per_eur']}


def dividends(pool_eur, n, a, fx, nominal=2):
    """Closed-form pieces for the author's feasible equal-normal-payout policy."""
    p=max(pool_eur,0)*fx
    b=n-a
    low=nominal*0.005
    high=nominal*0.05
    if p <= low*n:
        av=bv=p/n
    elif p <= low*a+high*b:
        av=low
        bv=(p-low*a)/b
    elif p <= high*n:
        av=(p-high*b)/a
        bv=high
    else:
        av=bv=p/n
    return av,bv


def liquidation(pool_eur,n,a,fx,nominal=2):
    p=max(pool_eur,0)*fx
    b=n-a
    if p <= b*nominal:
        return p/b
    if p <= n*nominal:
        return nominal
    return p/n


def project(x,name,delta=None,shock=0,extra=0,dilute=0):
    cfg=copy.deepcopy(x['scenarios'][name])
    if delta:
        cfg.update(delta)
    start=opening(x,shock)
    common=x['common']
    debt=x['debt']
    sec=x['security']
    sales=start['projected_fy2026_revenue']
    money=start['cash_at_model_start']
    bridge=start['opening_bridge_debt']
    bank=x['reported']['nine_months_2026']['bank_debt']
    mtg=x['reported']['nine_months_2026']['mortgage_debt']
    notes={b['maturity_year']:b for b in debt['bonds']}
    n=start['modeled_fully_diluted_shares_m']
    rows=[]
    failure=None
    for j in range(common['projection_years']):
        year=common['first_year']+j
        growth=cfg['growth'][j]
        new_sales=sales*(1+growth)
        change=new_sales-sales
        n*=1+dilute
        eb=new_sales*cfg['ebitda_margin_after_rd_sbc_pensions'][j]
        rd=new_sales*cfg['rd_ratio_embedded_in_margin']
        rent=new_sales*common['lease_cash_ratio']
        special=cfg['special_cash_costs'][j]
        dep=new_sales*common['cash_tax_depreciation_ratio']
        interest=sum(b['face']*b['coupon'] for b in notes.values())+bank*debt['bank_interest_rate']+mtg*debt['mortgage_interest_rate']+bridge*debt['bridge_interest_rate']
        tax=cfg['tax_rate']*max(0, eb-rent-special-dep-interest)
        maint=new_sales*cfg['maintenance_capex_ratio']
        expansion=max(0,change)/cfg['incremental_sales_to_growth_capital']
        capex=max(maint+expansion, cfg['capex_floor_ratio'][j]*new_sales)
        wc=change*cfg['incremental_working_capital_ratio']
        free=eb-rent-special-interest-tax-capex-wc
        claim=x['opening_bridge_assumptions']['microbiogen_deferred_2027'] if year==2027 else 0
        repay_bank=min(bank,debt['bank_principal_schedule'].get(str(year),0))
        repay_mtg=min(mtg,debt['mortgage_principal_schedule'].get(str(year),0))
        repay_note=notes.get(year,{}).get('face',0)
        principal=repay_bank+repay_mtg+repay_note
        bank-=repay_bank
        mtg-=repay_mtg
        notes.pop(year,None)
        reserve=new_sales*common['operating_cash_floor_ratio']
        opening_cash=money
        before_facility=money+free-claim-extra-principal
        pending_detail={
            'year':year,'sales':new_sales,'adjusted_ebitda':eb,'cash_tax':tax,
            'nonlease_interest':interest,'lease_cash':rent,'gross_capex_ex_financing':capex,
            'incremental_working_capital':wc,'special_cash_cost':special,'cash_start':opening_cash,
            'owner_cash_before_principal_claims':free,'scheduled_principal_due':principal,
            'deferred_consideration_due':claim,'cash_before_new_financing':before_facility,
            'operating_cash_required':reserve,'bridge_to_be_repaid':bridge,
            'minimum_fresh_cash_to_meet_floor_and_bridge_expiry':max(0,reserve+bridge-before_facility)}
        draw=0
        draw_interest=0
        money=before_facility
        if money<reserve:
            if year>=debt['bridge_final_repayment_year']:
                failure={'kind':'post_expiry_cash_shortfall','detail':pending_detail}
                break
            draw=(reserve-money)/(1-debt['bridge_interest_rate'])
            draw_interest=draw*debt['bridge_interest_rate']
            bridge+=draw
            if bridge>debt['bridge_limit']+1e-8:
                failure={'kind':'facility_limit','detail':pending_detail,'draw_exceeds_limit':bridge-debt['bridge_limit']}
                break
            money+=draw-draw_interest
        repay_bridge=min(bridge,max(0,money-reserve))
        bridge-=repay_bridge
        money-=repay_bridge
        if year>=debt['bridge_final_repayment_year'] and bridge>1e-7:
            failure={'kind':'facility_not_repaid','detail':pending_detail,'unrepaid_bridge':bridge}
            break
        due_next=debt['bank_principal_schedule'].get(str(year+1),0)+debt['mortgage_principal_schedule'].get(str(year+1),0)+notes.get(year+1,{}).get('face',0)
        prefund=min(max(0,money-reserve),due_next)
        paid=max(0,money-reserve-prefund)
        money-=paid
        av,bv=dividends(paid,n,sec['issued_a_shares_m'],sec['dkk_per_eur'],sec['nominal_dkk_per_share'])
        row={
            'scenario':name,'year':year,'sales':new_sales,'sales_growth':growth,
            'ebitda_margin_after_rd_sbc_pensions':cfg['ebitda_margin_after_rd_sbc_pensions'][j],
            'adjusted_ebitda':eb,'rd_budget_embedded_in_ebitda':rd,
            'lease_cash':rent,'special_cash_cost':special,'nonlease_interest':interest+draw_interest,
            'cash_tax_depreciation_proxy':dep,'cash_tax':tax,'maintenance_capex':maint,
            'growth_capex_required_at_assumed_turnover':expansion,
            'gross_capex_ex_financing':capex,'capacity_buffer_above_maintenance_growth':capex-maint-expansion,
            'incremental_working_capital':wc,'owner_cash_before_principal_claims':free-draw_interest,
            'microbiogen_deferred_paid':claim,'extra_mna_sensitivity_only':extra,
            'scheduled_principal_paid':principal,'bridge_draw':draw,'bridge_repaid':repay_bridge,
            'bridge_outstanding':bridge,'financial_debt_ending':bank+mtg+bridge+sum(z['face'] for z in notes.values()),
            'cash_ending':money,'operating_cash_required':reserve,'next_principal_prefunded':prefund,
            'total_distribution':paid,'modeled_diluted_shares_m':n,'b_distribution_dkk':bv,'a_distribution_dkk':av,
            'zero_distribution':paid<=0,'both_at_least_five_percent_nominal':paid>0 and min(av,bv)>=sec['nominal_dkk_per_share']*0.05-1e-10}
        identity=opening_cash+free-claim-extra-principal+draw-draw_interest-repay_bridge-paid
        if abs(money-identity)>1e-7:
            raise AssertionError('cash bridge')
        rows.append(row)
        sales=new_sales
    return start,cfg,rows,failure


def exit_value(x,start,cfg,row,convention,primary_multiple=None):
    c=x['common']
    g=cfg['terminal_growth']
    sales=row['sales']*(1+g)
    ds=sales-row['sales']
    cash_eb=sales*row['ebitda_margin_after_rd_sbc_pensions']-sales*c['lease_cash_ratio']-row['special_cash_cost']*(1+g)
    tax=max(0,cash_eb-sales*c['cash_tax_depreciation_ratio'])*cfg['tax_rate']
    maintenance=sales*cfg['maintenance_capex_ratio']
    growth=ds/cfg['incremental_sales_to_growth_capital']
    capex=max(maintenance+growth,sales*cfg['capex_floor_ratio'][row['year']-c['first_year']])
    wc=ds*cfg['incremental_working_capital_ratio']
    cash_add=ds*c['operating_cash_floor_ratio']
    free=cash_eb-tax-capex-wc-cash_add
    if convention=='primary_funded_cash_20x':
        ev=free*(c['primary_terminal_forward_funded_fcff_multiple'] if primary_multiple is None else primary_multiple)
    else:
        ev=cash_eb*start['retained_current_ev_to_forward_ebitda_after_rent_special']
    surplus=max(0,row['cash_ending']-row['operating_cash_required'])
    equity=max(0,ev-row['financial_debt_ending']+surplus)
    n=row['modeled_diluted_shares_m']
    fx=x['security']['dkk_per_eur']
    return {'convention':convention,'terminal_growth':g,'next_year_sales':sales,
            'next_year_ebitda_after_rent_special':cash_eb,'next_year_unlevered_cash_tax':tax,
            'next_year_maintenance_capex':maintenance,'next_year_growth_capex_required':growth,
            'next_year_total_capex':capex,'next_year_incremental_working_capital':wc,
            'next_year_incremental_operating_cash':cash_add,'forward_funded_fcff':free,
            'enterprise_value':ev,'terminal_ev_to_funded_fcff':ev/free if free>0 else None,
            'financial_debt_deducted':row['financial_debt_ending'],'excess_cash_added':surplus,
            'terminal_equity':equity,'b_terminal_price_dkk':equity*fx/n,
            'liquidation_waterfall_b_if_same_equity_pool_dkk':liquidation(equity,n,x['security']['issued_a_shares_m'],fx,x['security']['nominal_dkk_per_share'])}


def yield_rate(flows):
    def f(r):
        return math.fsum(cf/(1+r)**i for i,cf in enumerate(flows))
    left,right=-0.95,1
    while f(right)>0:
        right*=2
    for _ in range(160):
        mid=(left+right)/2
        if f(mid)>0:
            left=mid
        else:
            right=mid
    return (left+right)/2


def value(x,start,cfg,rows,n,conv,fxgrowth=0,fxshock=0,cost=0,multiple=None):
    end=exit_value(x,start,cfg,rows[n-1],conv,multiple)
    payouts=[r['b_distribution_dkk']*(1+fxgrowth)**(j+1) for j,r in enumerate(rows[:n])]
    resale=end['b_terminal_price_dkk']*(1+fxgrowth)**n*(1+fxshock)*(1-cost)
    flows=[-x['security']['reference_close_dkk']*(1+cost)]+payouts
    flows[-1]+=resale
    prices={str(h):math.fsum(cf/(1+h)**j for j,cf in enumerate(flows[1:],1))/(1+cost) for h in x['common']['analytical_return_hurdles']}
    return {'horizon_years':n,'terminal_year':rows[n-1]['year'],'convention':conv,'irr':yield_rate(flows),
            'cash_flows_dkk_per_entry_share_equivalent':flows,'cash_distributions_dkk_without_terminal':sum(payouts),
            'terminal':end,'entry_price_dkk_for_return_hurdles':prices,
            'terminal_pv_share_at_12pct':resale/(1.12)**n/(prices['0.12']*(1+cost))}


def difference(expected,found,path=''):
    diffs=[]
    if isinstance(expected,dict):
        for k,v in expected.items():
            if k not in found:
                diffs.append({'path':path+'/'+k,'issue':'missing'})
            else:
                diffs.extend(difference(v,found[k],path+'/'+k))
    elif isinstance(expected,list):
        if len(expected)!=len(found):
            diffs.append({'path':path,'issue':'length','expected':len(expected),'actual':len(found)})
        for j,(a,b) in enumerate(zip(expected,found)):
            diffs.extend(difference(a,b,path+'/'+str(j)))
    elif isinstance(expected,(float,int)) and not isinstance(expected,bool):
        if not math.isclose(expected,found,rel_tol=1e-10,abs_tol=1e-8):
            diffs.append({'path':path,'expected':expected,'actual':found})
    elif expected!=found:
        diffs.append({'path':path,'expected':expected,'actual':found})
    return diffs


def reverse_growth(x,horizon,convention,hurdle):
    def check(g):
        st,cf,rs,fail=project(x,'working',{'growth':[g]*10})
        if fail:
            return None,None
        val=value(x,st,cf,rs,horizon,convention)
        return val['entry_price_dkk_for_return_hurdles'][str(hurdle)],rs[horizon-1]['sales']
    samples=[(step/100,*check(step/100)) for step in range(-2,26)]
    price=x['security']['reference_close_dkk']
    bracket=next(((a,b) for a,b in zip(samples,samples[1:]) if a[1] is not None and b[1] is not None and a[1]<=price<=b[1]),None)
    if bracket is None:
        return {'constant_growth_required':None}
    lo,hi=bracket[0][0],bracket[1][0]
    for _ in range(70):
        middle=(lo+hi)/2
        pv,sales=check(middle)
        if pv<price:
            lo=middle
        else:
            hi=middle
    return {'constant_growth_required':(lo+hi)/2,'sales_at_horizon':sales}


def main():
    if platform.python_version()!='3.12.14':
        raise RuntimeError('Pinned Python 3.12.14 is required')
    x=json.loads((BASE/'inputs.json').read_text())
    author=json.loads((BASE/'results.json').read_text())
    freeze=json.loads((BASE/'model-freeze.json').read_text())
    for filename,record in freeze['core_files'].items():
        if digest(BASE/filename)!=record['sha256']:
            raise RuntimeError('Author file differs from declared freeze: '+filename)
    for filename,expected in SOURCE_ORIGINAL_HASHES.items():
        original=BASE/'originals'/filename
        if original.exists() and digest(original)!=expected:
            raise RuntimeError('Retained source bytes changed: '+filename)
    comparisons=difference(opening(x),author['opening'],'opening')
    rebuilt={}
    allrows=[]
    for name in x['scenarios']:
        start,cfg,rows,fail=project(x,name)
        allrows+=rows
        rec={'annual_rows':rows,'funding_failure':fail,'valuations':[]}
        actual=author['scenario_results'][name]
        comparisons.extend(difference(rows,actual.get('annual_path',[]),'scenario/'+name+'/annual'))
        comparisons.extend(difference({'funded':fail is None},actual['funding'],'scenario/'+name+'/funded'))
        if fail:
            comparisons.extend(difference(fail['detail'],actual['failure_year_partial_calculation'],'scenario/'+name+'/failed_year'))
            if actual['valuations'] is not None or actual['funding']['equity_return'] is not None:
                comparisons.append({'path':'scenario/'+name,'issue':'unfunded path has valued return'})
        else:
            rec['valuations']=[value(x,start,cfg,rows,n,conv) for n in (5,10) for conv in ('primary_funded_cash_20x','retained_current_cash_ebitda_multiple')]
            comparisons.extend(difference(rec['valuations'],actual['valuations'],'scenario/'+name+'/valuations'))
            comparisons.extend(difference({'cumulative_capex':sum(r['gross_capex_ex_financing'] for r in rows),'cumulative_rd_budget_embedded':sum(r['rd_budget_embedded_in_ebitda'] for r in rows)},actual,'scenario/'+name+'/cumulative'))
        rebuilt[name]=rec
    # Every CSV cell is independently compared, not just a file hash.
    csvrows=list(csv.DictReader((BASE/'annual-cash-paths.csv').open(newline='')))
    if len(csvrows)!=len(allrows):
        comparisons.append({'path':'annual_csv','issue':'row_count'})
    for idx,(expected,actual) in enumerate(zip(allrows,csvrows)):
        parsed={k:(actual[k]=='True' if isinstance(v,bool) else float(actual[k]) if isinstance(v,(int,float)) else actual[k]) for k,v in expected.items()}
        comparisons.extend(difference(expected,parsed,'annual_csv/'+str(idx)))
    # Historical arithmetic is independently reconstructed from disclosed lines.
    f=x['reported']['fy2025']
    q=x['reported']['nine_months_2026']
    old=x['reported']['nine_months_2025']
    historical={
        'fy2025_reported_fcf_before_acquisitions':f['cfo']+f['asset_disposals']-f['gross_capex'],
        'fy2025_reported_fcf_after_acquisitions':f['cfo']+f['asset_disposals']-f['gross_capex']-f['acquisitions_net_cash'],
        'fy2025_cash_after_lease_principal_before_acquisitions':f['cfo']+f['asset_disposals']-f['gross_capex']-f['lease_principal'],
        'fy2025_cash_after_lease_principal_and_sbc_reserve_before_acquisitions':f['cfo']+f['asset_disposals']-f['gross_capex']-f['lease_principal']-f['sbc'],
        'nine_months2026_reported_fcf_before_acquisitions':q['cfo']+q['asset_disposals']-q['gross_capex'],
        'nine_months2026_reported_fcf_after_acquisitions':q['cfo']+q['asset_disposals']-q['gross_capex']-q['acquisitions_net_cash'],
        'sep2026_trade_operating_nwc_proxy':q['inventory']+q['trade_receivables']+q['contract_assets']-q['trade_payables']-q['current_contract_liabilities'],
        'reported_sep_net_debt_reconciliation':q['gross_borrowings']-q['cash']-q['derivatives_in_borrowings']}
    comparisons.extend(difference(historical,author['historical_reconciliation'],'historical'))
    ttm={k:f[k]+q[k]-old[k] for k in ['revenue','adjusted_ebitda','cfo','gross_capex','asset_disposals','cash_tax','cash_interest_paid','cash_interest_received','working_capital_cash_change']}
    ttm['fcf_before_acquisitions']=ttm['cfo']+ttm['asset_disposals']-ttm['gross_capex']
    comparisons.extend(difference(ttm,author['ttm_to_20260930'],'ttm'))
    # Rebuild all declared working-case sensitivity families.
    start,cfg,rows,fail=project(x,'working')
    sen=x['sensitivity_definitions']
    conv='primary_funded_cash_20x'
    sensitivities={
        'eur_inr_translation_only':[{'annual_fx_change':a,'irr':value(x,start,cfg,rows,10,conv,fxgrowth=a)['irr']} for a in sen['eur_inr_annual_translation']],
        'eur_dkk_terminal_translation_only':[{'terminal_fx_shock':a,'irr':value(x,start,cfg,rows,10,conv,fxshock=a)['irr']} for a in sen['eur_dkk_terminal_translation_shock']],
        'entry_exit_costs':[{'cost_each':a,'irr':value(x,start,cfg,rows,10,conv,cost=a)['irr']} for a in sen['entry_exit_transaction_cost_each']]}
    for label,parameters,arg in [
        ('extra_acquisition_cash_no_growth_credit',sen['annual_extra_acquisition_cash_without_growth_credit'],'extra'),
        ('opening_cash_uncertainty',sen['opening_cash_shock'],'shock'),
        ('uncompensated_dilution',sen['additional_uncompensated_share_dilution_annual'],'dilute')]:
        entries=[]
        for param in parameters:
            st,cf,rs,fl=project(x,'working',**{arg:param})
            entry={'parameter':param,'funded':fl is None}
            if fl is None:
                v=value(x,st,cf,rs,10,conv)
                entry.update(irr=v['irr'],price_for_12pct=v['entry_price_dkk_for_return_hurdles']['0.12'])
            entries.append(entry)
        sensitivities[label]=entries
    multiples=[]
    for name in ('working','success'):
        st,cf,rs,fl=project(x,name)
        for mult in (15.0,20.0,25.0,30.0,35.0,40.0):
            for years in (5,10):
                val=value(x,st,cf,rs,years,conv,multiple=mult)
                multiples.append({'scenario':name,'horizon':years,'terminal_funded_fcff_multiple':mult,'irr':val['irr'],'price_for_12pct':val['entry_price_dkk_for_return_hurdles']['0.12']})
    sensitivities['terminal_multiple_grid']=multiples
    st,cf,rs,fl=project(x,'adverse',shock=-150)
    joint={'funded':fl is None}
    if fl:
        joint.update(detail=fl['detail'],completed_annual_path=rs,irr=None)
    else:
        joint['valuation']=value(x,st,cf,rs,10,conv)
    sensitivities['joint_adverse_plus_opening_cash_shortfall']=joint
    comparisons.extend(difference(sensitivities,author['sensitivity_results'],'sensitivities'))
    reverse={}
    for years in (5,10):
        for conv in ('primary_funded_cash_20x','retained_current_cash_ebitda_multiple'):
            for hurdle in x['common']['analytical_return_hurdles']:
                key=f'{years}y_{conv}_{hurdle}'
                reverse[key]=reverse_growth(x,years,conv,hurdle)
                comparisons.extend(difference(reverse[key],author['reverse_price_evidence'][key],'reverse/'+key))
    # Source-rights boundary checks use simple exact distribution pools.
    st=opening(x)
    n=st['modeled_fully_diluted_shares_m']
    a=x['security']['issued_a_shares_m']
    fx=x['security']['dkk_per_eur']
    threshold=st['equal_five_percent_nominal_dividend_threshold_eur_m']
    rights=[]
    for fraction in (0,0.05,0.1,0.4,0.9,1,2):
        pool=fraction*threshold
        av,bv=dividends(pool,n,a,fx)
        rights.append({'distribution_eur_m':pool,'a_dkk':av,'b_dkk':bv,'pool_reconciles':abs(av*a+bv*(n-a)-pool*fx)<1e-8,'a_never_exceeds_b':av<=bv+1e-10})
    liquidation_checks=[{'equity_pool_eur_m':p,'b_dkk':liquidation(p,n,a,fx)} for p in (0,(n-a)/fx,n*2/fx,n*4/fx)]
    payload={'schema':'novonesis-independent-review-v1','python':platform.python_version(),
             'inputs_sha256':digest(BASE/'inputs.json'),'author_calculator_sha256':digest(BASE/'calculator.py'),
             'author_results_sha256':digest(BASE/'results.json'),'author_csv_sha256':digest(BASE/'annual-cash-paths.csv'),
             'review_calculator_sha256':digest(Path(__file__)),
             'method':'Independent reconstruction without importing author helpers or running author calculator',
             'tolerances':{'relative':1e-10,'absolute':1e-8},'comparisons':comparisons,
             'all_compared_values_match':len(comparisons)==0,'completed_annual_rows_checked':len(allrows),
             'failure_year_partial_calculations_checked':sum(v['funding_failure'] is not None for v in rebuilt.values()),
             'rebuilt_scenarios':rebuilt,'historical_reconciliation':historical,'ttm_reconciliation':ttm,
             'rebuilt_sensitivities':sensitivities,'rebuilt_reverse_growth':reverse,
             'share_class_distribution_boundary_checks':rights,'liquidation_boundary_checks':liquidation_checks,
             'source_original_hashes':SOURCE_ORIGINAL_HASHES,
             'source_check_scope':'Cash-flow classification, reported debt classes and bond maturities, facility-expiry range, MicroBioGen purchase and deferral, and Articles18.2/20.2 checked against retained issuer originals and extracted text. No fresh HTTP acquisition by reviewer. Stored hash references reproduce without original PDFs and do not imply a new source acquisition.',
             'independent_market_trials_added':0,'validation_evidence_added':0,'capital_authority_added':False}
    (OUT/'review-results.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'matches':payload['all_compared_values_match'],'differences':comparisons,'rows':{k:len(v['annual_rows']) for k,v in rebuilt.items()},'failed_years':{k:v['funding_failure'] for k,v in rebuilt.items() if v['funding_failure']}},indent=2))


if __name__=='__main__':
    main()
