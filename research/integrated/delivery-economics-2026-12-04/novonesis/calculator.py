#!/usr/bin/env python3
"""Novonesis B-share funded cash paths. Stdlib only, Python 3.12.14.

This is conditional arithmetic, not a calibrated return forecast. Corporate tax
is included, personal tax is not. No forecast probabilities or allocations.
Run: python3.12 calculator.py [inputs.json] [output_directory]
"""
from __future__ import annotations
import copy
import csv
import hashlib
import json
from pathlib import Path
import platform
import sys


class FundingError(ValueError):
    def __init__(self, message, detail=None, completed_rows=None):
        super().__init__(message)
        self.detail=detail or {}
        self.completed_rows=completed_rows or []


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def b_share_distribution(total_eur_m, shares_m, a_shares_m, dkk_per_eur, nominal=2.0):
    """One feasible equal-after-threshold dividend policy, not a mandatory AGM payout.

    Reserve the A .5% priority while simultaneously matching the B rate to obey
    A<=B. Then B reaches5%, A catches up5%, then residual is equal per nominal.
    All core positive distributions exceed the full equal5% threshold.
    """
    if total_eur_m <= 0:
        return {"b_dkk": 0.0, "a_dkk": 0.0, "both_at_least_five_percent_nominal": False,
                "zero_distribution": True}
    b_shares_m = shares_m-a_shares_m
    pool = total_eur_m*dkk_per_eur
    a=b=0.0
    common_priority=nominal*0.005
    use=min(pool,common_priority*shares_m)
    a=b=use/shares_m
    pool-=use
    if pool>0:
        use=min(pool,b_shares_m*(nominal*0.05-b))
        b+=use/b_shares_m
        pool-=use
    if pool>0:
        use=min(pool,a_shares_m*(b-a))
        a+=use/a_shares_m
        pool-=use
    if pool>0:
        a+=pool/shares_m
        b+=pool/shares_m
    assert a<=b+1e-8
    assert abs(a*a_shares_m+b*b_shares_m-total_eur_m*dkk_per_eur)<1e-6
    return {"b_dkk": b, "a_dkk": a,
            "both_at_least_five_percent_nominal": min(a,b)>=nominal*0.05-1e-10,
            "zero_distribution": False}


def liquidation_b(total_eur_m, shares_m, a_shares_m, dkk_per_eur, nominal=2.0):
    """Article20 nominal capital priority after all external claims."""
    pool=max(total_eur_m,0)*dkk_per_eur
    b_shares_m=shares_m-a_shares_m
    bfirst=min(pool,b_shares_m*nominal)
    b=bfirst/b_shares_m
    pool-=bfirst
    afirst=min(pool,a_shares_m*nominal)
    pool-=afirst
    return b+pool/shares_m


def irr(flows):
    if not flows or flows[0]>=0 or not any(x>0 for x in flows[1:]): return None
    def npv(r): return sum(x/(1+r)**t for t,x in enumerate(flows))
    lo,hi=-0.95,1.0
    while npv(hi)>0 and hi<100: hi*=2
    if npv(lo)*npv(hi)>0:return None
    for _ in range(140):
        mid=(lo+hi)/2
        if npv(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def opening(inp, cash_shock=0.0):
    s=inp['security']; r=inp['reported']; b=inp['opening_bridge_assumptions']; d=inp['debt']
    revenue=r['fy2025']['revenue']*(1+b['fy2026_reported_sales_growth'])
    ebitda=revenue*b['fy2026_adjusted_ebitda_margin']
    capex=revenue*b['fy2026_gross_capex_ratio']
    q4eb=ebitda-r['nine_months_2026']['adjusted_ebitda']
    q4capex=capex-r['nine_months_2026']['gross_capex']
    q4special=b['fy2026_special_cash_cost']-b['nine_months_special_cost']
    # Q4 operating interest excludes interest capitalized into reported-style capex.
    q4operating=q4eb-q4special-b['q4_lease_total_cash']-b['q4_nonlease_operating_cash_interest']-b['q4_cash_tax']+b['q4_working_capital_release']
    q4postcapex=q4operating-q4capex
    cash_before_facility=(r['nine_months_2026']['cash']+q4postcapex
                         -b['microbiogen_cash_paid_20261001']
                         -b['remaining_2026_buybacks_from_20260930']
                         -b['legacy_claim_cash_reserve']-b['derivative_settlement_reserve']
                         -b['maximum_legacy_feed_deferred_reserve']+cash_shock)
    floor=revenue*b['operating_cash_floor_ratio']
    bridge=max(0,floor-cash_before_facility)/(1-d['bridge_interest_rate']/4)
    bridge_interest=bridge*d['bridge_interest_rate']/4
    if bridge>d['bridge_limit']+1e-8:raise FundingError('Opening facility limit exceeded')
    cash=cash_before_facility+bridge-bridge_interest
    economic_shares=s['issued_a_shares_m']+s['issued_b_shares_m']-s['treasury_b_shares_m_asof_20261127']
    option_dilution=s['legacy_options_m_asof_20251231']*max(0,1-s['legacy_options_weighted_exercise_dkk']/s['reference_close_dkk'])
    shares=economic_shares+option_dilution+s['legacy_performance_shares_m_asof_20251231']
    debt=r['nine_months_2026']['bank_debt']+r['nine_months_2026']['mortgage_debt']+sum(x['face'] for x in d['bonds'])+bridge
    market_cap=shares*s['reference_close_dkk']/s['dkk_per_eur']
    # Operating liquidity is an operating asset, not available to extinguish debt.
    # Pending MicroBioGen consideration is a separate debt-like entry claim.
    # The Feed maximum reserve was already deducted from opening cash above.
    ev=market_cap+debt+b['microbiogen_deferred_2027']-max(0,cash-floor)
    ebitda_after_rent_special=ebitda-revenue*inp['common']['lease_cash_ratio']-b['fy2026_special_cash_cost']
    return {
      'projected_fy2026_revenue':revenue,'projected_fy2026_adjusted_ebitda':ebitda,
      'projected_fy2026_gross_capex':capex,'q4_ebitda':q4eb,'q4_gross_capex':q4capex,
      'q4_special_cash':q4special,'q4_operating_cash_proxy':q4operating,
      'q4_cash_after_capex_before_acquisitions_buybacks_claims':q4postcapex,
      'projected_fy2026_cash_tax':r['nine_months_2026']['cash_tax']+b['q4_cash_tax'],
      'cash_before_facility_after_known_uses_and_analytical_reserves':cash_before_facility,
      'cash_at_model_start':cash,'operating_cash_floor':floor,
      'opening_bridge_debt':bridge,'opening_bridge_interest':bridge_interest,
      'financial_debt_at_face_excluding_leases_derivatives':debt,
      'microbiogen_pending_deferred_claim_in_entry_ev':b['microbiogen_deferred_2027'],
      'maximum_feed_deferred_reserve_deducted_once_from_cash':b['maximum_legacy_feed_deferred_reserve'],
      'economic_shares_m_asof_20261127':economic_shares,'legacy_option_equivalent_dilution_m':option_dilution,
      'modeled_fully_diluted_shares_m':shares,'reference_price_eur':s['reference_close_dkk']/s['dkk_per_eur'],
      'reference_price_inr_at_ecb':s['reference_close_dkk']/s['dkk_per_eur']*s['inr_per_eur'],
      'modeled_diluted_market_cap_eur_m':market_cap,
      'reference_enterprise_value_excluding_operating_cash_eur_m':ev,
      'retained_current_ev_to_forward_ebitda_after_rent_special':ev/ebitda_after_rent_special,
      'equal_five_percent_nominal_dividend_threshold_eur_m':shares*s['nominal_dkk_per_share']*0.05/s['dkk_per_eur'],
      'classification':'Analytical projected opening balance with stated reserves, not reported net debt or current cash.'
    }


def simulate(inp, scenario_name, override=None, cash_shock=0.0, extra_mna=0.0, dilution=0.0):
    scenario=copy.deepcopy(inp['scenarios'][scenario_name])
    if override:scenario.update(override)
    op=opening(inp,cash_shock); c=inp['common']; d=inp['debt']; s=inp['security']
    previous_sales=op['projected_fy2026_revenue']; cash=op['cash_at_model_start']; bridge=op['opening_bridge_debt']
    bank=inp['reported']['nine_months_2026']['bank_debt']
    mortgage=inp['reported']['nine_months_2026']['mortgage_debt']
    bonds=copy.deepcopy(d['bonds']); shares=op['modeled_fully_diluted_shares_m']; rows=[]
    for i in range(c['projection_years']):
        year=c['first_year']+i
        sales=previous_sales*(1+scenario['growth'][i]); delta=sales-previous_sales
        shares*=1+dilution
        ebitda=sales*scenario['ebitda_margin_after_rd_sbc_pensions'][i]
        rent=sales*c['lease_cash_ratio']; special=scenario['special_cash_costs'][i]
        interest=bank*d['bank_interest_rate']+mortgage*d['mortgage_interest_rate']+bridge*d['bridge_interest_rate']+sum(b['face']*b['coupon'] for b in bonds)
        depreciation=sales*c['cash_tax_depreciation_ratio']
        tax=max(0,ebitda-rent-special-depreciation-interest)*scenario['tax_rate']
        maintenance=sales*scenario['maintenance_capex_ratio']
        expansion=max(0,delta)/scenario['incremental_sales_to_growth_capital']
        capex=max(sales*scenario['capex_floor_ratio'][i],maintenance+expansion)
        wc=delta*scenario['incremental_working_capital_ratio']
        owner_cash_before_claims=ebitda-rent-special-interest-tax-capex-wc
        deferred=inp['opening_bridge_assumptions']['microbiogen_deferred_2027'] if year==2027 else 0.0
        bank_due=min(bank,d['bank_principal_schedule'].get(str(year),0.0))
        mortgage_due=min(mortgage,d['mortgage_principal_schedule'].get(str(year),0.0))
        bond_due=sum(b['face'] for b in bonds if b['maturity_year']==year)
        principal=bank_due+mortgage_due+bond_due
        bank-=bank_due; mortgage-=mortgage_due; bonds=[b for b in bonds if b['maturity_year']!=year]
        cash_start=cash
        cash+=owner_cash_before_claims-deferred-extra_mna-principal
        floor=sales*c['operating_cash_floor_ratio']
        failure_detail={'year':year,'sales':sales,'adjusted_ebitda':ebitda,
                        'cash_tax':tax,'nonlease_interest':interest,'lease_cash':rent,
                        'gross_capex_ex_financing':capex,'incremental_working_capital':wc,
                        'special_cash_cost':special,'cash_start':cash_start,
                        'owner_cash_before_principal_claims':owner_cash_before_claims,
                        'scheduled_principal_due':principal,'deferred_consideration_due':deferred,
                        'cash_before_new_financing':cash,'operating_cash_required':floor,
                        'bridge_to_be_repaid':bridge,
                        'minimum_fresh_cash_to_meet_floor_and_bridge_expiry':max(0,floor+bridge-cash),
                        'classification':'Unfunded under analytical accelerated maturity/expiry policy. This is not a verified contractual insolvency claim.'}
        new_bridge=0.0; new_bridge_interest=0.0
        if cash<floor:
            if year>=d['bridge_final_repayment_year']:raise FundingError(f'{year}: funding shortfall after facility expiry policy',failure_detail,rows)
            new_bridge=(floor-cash)/(1-d['bridge_interest_rate'])
            new_bridge_interest=new_bridge*d['bridge_interest_rate']
            bridge+=new_bridge
            if bridge>d['bridge_limit']+1e-8:raise FundingError(f'{year}: outstanding bridge debt exceeds facility limit',failure_detail,rows)
            cash+=new_bridge-new_bridge_interest
        bridge_repaid=min(bridge,max(0,cash-floor));bridge-=bridge_repaid;cash-=bridge_repaid
        if year>=d['bridge_final_repayment_year'] and bridge>1e-7:raise FundingError(f'{year}: facility not repaid by conservative expiry',failure_detail,rows)
        next_due=(d['bank_principal_schedule'].get(str(year+1),0.0)+d['mortgage_principal_schedule'].get(str(year+1),0.0)
                  +sum(b['face'] for b in bonds if b['maturity_year']==year+1))
        prefund=min(max(0,cash-floor),next_due)
        distribution=max(0,cash-floor-prefund)
        cash-=distribution
        right=b_share_distribution(distribution,shares,s['issued_a_shares_m'],s['dkk_per_eur'],s['nominal_dkk_per_share'])
        debt=bank+mortgage+bridge+sum(b['face'] for b in bonds)
        assert abs(cash-(cash_start+owner_cash_before_claims-deferred-extra_mna-principal+new_bridge-new_bridge_interest-bridge_repaid-distribution))<1e-6
        assert cash>=floor-1e-7 and debt>=-1e-7
        rows.append({
          'scenario':scenario_name,'year':year,'sales':sales,'sales_growth':scenario['growth'][i],
          'ebitda_margin_after_rd_sbc_pensions':scenario['ebitda_margin_after_rd_sbc_pensions'][i],
          'adjusted_ebitda':ebitda,'rd_budget_embedded_in_ebitda':sales*scenario['rd_ratio_embedded_in_margin'],
          'lease_cash':rent,'special_cash_cost':special,'nonlease_interest':interest+new_bridge_interest,
          'cash_tax_depreciation_proxy':depreciation,'cash_tax':tax,'maintenance_capex':maintenance,
          'growth_capex_required_at_assumed_turnover':expansion,'gross_capex_ex_financing':capex,
          'capacity_buffer_above_maintenance_growth':capex-maintenance-expansion,
          'incremental_working_capital':wc,'owner_cash_before_principal_claims':owner_cash_before_claims-new_bridge_interest,
          'microbiogen_deferred_paid':deferred,'extra_mna_sensitivity_only':extra_mna,
          'scheduled_principal_paid':principal,'bridge_draw':new_bridge,'bridge_repaid':bridge_repaid,
          'bridge_outstanding':bridge,'financial_debt_ending':debt,'cash_ending':cash,
          'operating_cash_required':floor,'next_principal_prefunded':prefund,'total_distribution':distribution,
          'modeled_diluted_shares_m':shares,'b_distribution_dkk':right['b_dkk'],
          'a_distribution_dkk':right['a_dkk'],'zero_distribution':right['zero_distribution'],
          'both_at_least_five_percent_nominal':right['both_at_least_five_percent_nominal']
        })
        previous_sales=sales
    return op,scenario,rows


def terminal(inp, op, scenario, row, convention):
    c=inp['common'];s=inp['security'];g=scenario['terminal_growth']
    sales=row['sales']*(1+g); delta=sales-row['sales']
    ebitda=sales*row['ebitda_margin_after_rd_sbc_pensions']
    rent=sales*c['lease_cash_ratio'];special=row['special_cash_cost']*(1+g)
    tax=max(0,ebitda-rent-special-sales*c['cash_tax_depreciation_ratio'])*scenario['tax_rate']
    maintenance=sales*scenario['maintenance_capex_ratio'];growth=delta/scenario['incremental_sales_to_growth_capital']
    floor_ratio=scenario['capex_floor_ratio'][row['year']-c['first_year']]
    capex=max(sales*floor_ratio,maintenance+growth)
    wc=delta*scenario['incremental_working_capital_ratio'];cash_growth=delta*c['operating_cash_floor_ratio']
    fcff=ebitda-rent-special-tax-capex-wc-cash_growth
    ebitda_cash=ebitda-rent-special
    if convention=='primary_funded_cash_20x':ev=fcff*c['primary_terminal_forward_funded_fcff_multiple']
    elif convention=='retained_current_cash_ebitda_multiple':ev=ebitda_cash*op['retained_current_ev_to_forward_ebitda_after_rent_special']
    else:raise ValueError(convention)
    excess_cash=max(0,row['cash_ending']-row['operating_cash_required'])
    equity=max(0,ev-row['financial_debt_ending']+excess_cash)
    # Going-concern sale allocation assumes equal normal economics, not legal liquidation.
    per_share=equity/row['modeled_diluted_shares_m']*s['dkk_per_eur']
    return {'convention':convention,'terminal_growth':g,'next_year_sales':sales,
            'next_year_ebitda_after_rent_special':ebitda_cash,'next_year_unlevered_cash_tax':tax,
            'next_year_maintenance_capex':maintenance,'next_year_growth_capex_required':growth,
            'next_year_total_capex':capex,'next_year_incremental_working_capital':wc,
            'next_year_incremental_operating_cash':cash_growth,'forward_funded_fcff':fcff,
            'enterprise_value':ev,'terminal_ev_to_funded_fcff':ev/fcff if fcff>0 else None,
            'financial_debt_deducted':row['financial_debt_ending'],'excess_cash_added':excess_cash,
            'terminal_equity':equity,'b_terminal_price_dkk':per_share,
            'liquidation_waterfall_b_if_same_equity_pool_dkk':liquidation_b(equity,row['modeled_diluted_shares_m'],s['issued_a_shares_m'],s['dkk_per_eur'])}


def valuation(inp, op, scenario, rows, horizon, convention, fx_growth=0.0, fx_terminal_shock=0.0, transaction_cost=0.0):
    use=rows[:horizon];t=terminal(inp,op,scenario,use[-1],convention);price=inp['security']['reference_close_dkk']
    distributions=[r['b_distribution_dkk']*(1+fx_growth)**(i+1) for i,r in enumerate(use)]
    end=t['b_terminal_price_dkk']*(1+fx_growth)**horizon*(1+fx_terminal_shock)*(1-transaction_cost)
    flows=[-price*(1+transaction_cost)]+distributions
    flows[-1]+=end
    pvs={str(h):sum(cf/(1+h)**(i+1) for i,cf in enumerate(flows[1:]))/(1+transaction_cost) for h in inp['common']['analytical_return_hurdles']}
    return {'horizon_years':horizon,'terminal_year':use[-1]['year'],'convention':convention,
            'irr':irr(flows),'cash_flows_dkk_per_entry_share_equivalent':flows,
            'cash_distributions_dkk_without_terminal':sum(distributions),'terminal':t,
            'entry_price_dkk_for_return_hurdles':pvs,
            'terminal_pv_share_at_12pct':(end/(1.12)**horizon)/(pvs['0.12']*(1+transaction_cost))}


def main(input_path,output_dir):
    inp=json.loads(input_path.read_text()); output_dir.mkdir(parents=True,exist_ok=True)
    r=inp['reported'];f=r['fy2025'];q=r['nine_months_2026'];p=r['nine_months_2025']
    ttm={k:f[k]+q[k]-p[k] for k in ['revenue','adjusted_ebitda','cfo','gross_capex','asset_disposals','cash_tax','cash_interest_paid','cash_interest_received','working_capital_cash_change']}
    ttm['fcf_before_acquisitions']=ttm['cfo']-ttm['gross_capex']+ttm['asset_disposals']
    recon={'fy2025_reported_fcf_before_acquisitions':f['cfo']-f['gross_capex']+f['asset_disposals'],
           'fy2025_reported_fcf_after_acquisitions':f['cfo']-f['gross_capex']+f['asset_disposals']-f['acquisitions_net_cash'],
           'fy2025_cash_after_lease_principal_before_acquisitions':f['cfo']-f['gross_capex']+f['asset_disposals']-f['lease_principal'],
           'fy2025_cash_after_lease_principal_and_sbc_reserve_before_acquisitions':f['cfo']-f['gross_capex']+f['asset_disposals']-f['lease_principal']-f['sbc'],
           'nine_months2026_reported_fcf_before_acquisitions':q['cfo']-q['gross_capex']+q['asset_disposals'],
           'nine_months2026_reported_fcf_after_acquisitions':q['cfo']-q['gross_capex']+q['asset_disposals']-q['acquisitions_net_cash'],
           'sep2026_trade_operating_nwc_proxy':q['inventory']+q['trade_receivables']+q['contract_assets']-q['trade_payables']-q['current_contract_liabilities'],
           'reported_sep_net_debt_reconciliation':q['gross_borrowings']-q['cash']-q['derivatives_in_borrowings'],
           'lease_and_interest_warning':'CFO already contains cash interest and tax. Historical adjustment deducts lease principal only. Forward model starts EBITDA and deducts total lease cash, so lease debt is excluded from financial-debt deductions.'}
    out={'schema':'novonesis-results-v1','analysis_date':inp['analysis_date'],'python':platform.python_version(),
         'input_sha256':sha(input_path),'calculator_sha256':sha(__file__),'probabilities':None,
         'historical_reconciliation':recon,'ttm_to_20260930':ttm,'opening':opening(inp),
         'scenario_results':{},'sensitivity_results':{},'reverse_price_evidence':{}}
    allrows=[]
    for name in inp['scenarios']:
        try:
            op,sc,rows=simulate(inp,name)
        except FundingError as exc:
            allrows.extend(exc.completed_rows)
            out['scenario_results'][name]={'valuations':None,'annual_path':exc.completed_rows,
                'failure_year_partial_calculation':exc.detail,
                'funding':{'funded':False,'failure':str(exc),'equity_return':None,
                           'reason_no_return':'No uncommitted refinancing or equity cash plug. Later-year sales/cash assumptions remain in inputs but are not valued as a funded claim.'}}
            continue
        allrows.extend(rows)
        vals=[valuation(inp,op,sc,rows,n,conv) for n in [5,10] for conv in ['primary_funded_cash_20x','retained_current_cash_ebitda_multiple']]
        out['scenario_results'][name]={'valuations':vals,'annual_path':rows,
          'funding':{'funded':True,'max_bridge_outstanding':max([op['opening_bridge_debt']]+[x['bridge_outstanding'] for x in rows]),
                     'facility_repaid_by_2028':all(x['bridge_outstanding']<1e-7 for x in rows if x['year']>=2028),
                     'min_cash_above_operating_floor':min(x['cash_ending']-x['operating_cash_required'] for x in rows),
                     'all_positive_dividends_cross_class_threshold':all(x['zero_distribution'] or x['both_at_least_five_percent_nominal'] for x in rows),
                     'debt_remaining_2036':rows[-1]['financial_debt_ending']},
          'cumulative_capex':sum(x['gross_capex_ex_financing'] for x in rows),
          'cumulative_rd_budget_embedded':sum(x['rd_budget_embedded_in_ebitda'] for x in rows)}
    # Small predetermined sensitivities around working. No probabilities.
    op,sc,rows=simulate(inp,'working')
    sens=inp['sensitivity_definitions'];baseconv='primary_funded_cash_20x'
    out['sensitivity_results']['eur_inr_translation_only']=[{'annual_fx_change':x,'irr':valuation(inp,op,sc,rows,10,baseconv,fx_growth=x)['irr']} for x in sens['eur_inr_annual_translation']]
    out['sensitivity_results']['eur_dkk_terminal_translation_only']=[{'terminal_fx_shock':x,'irr':valuation(inp,op,sc,rows,10,baseconv,fx_terminal_shock=x)['irr']} for x in sens['eur_dkk_terminal_translation_shock']]
    out['sensitivity_results']['entry_exit_costs']=[{'cost_each':x,'irr':valuation(inp,op,sc,rows,10,baseconv,transaction_cost=x)['irr']} for x in sens['entry_exit_transaction_cost_each']]
    out['sensitivity_results']['terminal_multiple_grid']=[]
    for scenario_name in ['working','success']:
        opg,scg,rsg=simulate(inp,scenario_name)
        for multiple in [15.0,20.0,25.0,30.0,35.0,40.0]:
            ig=copy.deepcopy(inp);ig['common']['primary_terminal_forward_funded_fcff_multiple']=multiple
            for horizon in [5,10]:
                vg=valuation(ig,opg,scg,rsg,horizon,baseconv)
                out['sensitivity_results']['terminal_multiple_grid'].append({'scenario':scenario_name,'horizon':horizon,'terminal_funded_fcff_multiple':multiple,'irr':vg['irr'],'price_for_12pct':vg['entry_price_dkk_for_return_hurdles']['0.12']})
    try:
        oj,sj,rj=simulate(inp,'adverse',cash_shock=-150.0)
        out['sensitivity_results']['joint_adverse_plus_opening_cash_shortfall']={'funded':True,'valuation':valuation(inp,oj,sj,rj,10,baseconv)}
    except FundingError as exc:
        out['sensitivity_results']['joint_adverse_plus_opening_cash_shortfall']={'funded':False,'failure':str(exc),'detail':exc.detail,'completed_annual_path':exc.completed_rows,'irr':None}
    for label,values,kw in [('extra_acquisition_cash_no_growth_credit',sens['annual_extra_acquisition_cash_without_growth_credit'],'extra_mna'),('opening_cash_uncertainty',sens['opening_cash_shock'],'cash_shock'),('uncompensated_dilution',sens['additional_uncompensated_share_dilution_annual'],'dilution')]:
        records=[]
        for x in values:
            try:
                op2,sc2,rows2=simulate(inp,'working',**{kw:x})
                v=valuation(inp,op2,sc2,rows2,10,baseconv)
                records.append({'parameter':x,'funded':True,'irr':v['irr'],'price_for_12pct':v['entry_price_dkk_for_return_hurdles']['0.12']})
            except FundingError as e:records.append({'parameter':x,'funded':False,'error':str(e)})
        out['sensitivity_results'][label]=records
    # Reverse growth: working margins, reinvestment productivity and capex floors.
    # Scan a disclosed grid, then bisect first funded crossing. No hidden selection.
    for horizon in [5,10]:
        for convention in ['primary_funded_cash_20x','retained_current_cash_ebitda_multiple']:
            for hurdle in inp['common']['analytical_return_hurdles']:
                grid=[]
                for step in range(-2,26):
                    g=step/100
                    try:
                        op2,sc2,rs=simulate(inp,'working',{'growth':[g]*10})
                        v=valuation(inp,op2,sc2,rs,horizon,convention)
                        pv=sum(cf/(1+hurdle)**(j+1) for j,cf in enumerate(v['cash_flows_dkk_per_entry_share_equivalent'][1:]))
                        grid.append((g,pv,True))
                    except FundingError:grid.append((g,None,False))
                brackets=[(a,b) for a,b in zip(grid,grid[1:]) if a[2] and b[2] and a[1]<=inp['security']['reference_close_dkk']<=b[1]]
                rec={'horizon':horizon,'convention':convention,'analytical_hurdle':hurdle,'constant_growth_required':None,
                     'search_grid_growth_percent':[-2,25],'fixed_constraints':'Working margins, tax, R&D budget, reinvestment productivity, debt and capex floors. Not pure organic volume and not a probability.'}
                if brackets:
                    lo=brackets[0][0][0];hi=brackets[0][1][0]
                    for _ in range(60):
                        mid=(lo+hi)/2
                        op2,sc2,rs=simulate(inp,'working',{'growth':[mid]*10})
                        v=valuation(inp,op2,sc2,rs,horizon,convention)
                        pv=sum(cf/(1+hurdle)**(j+1) for j,cf in enumerate(v['cash_flows_dkk_per_entry_share_equivalent'][1:]))
                        if pv<inp['security']['reference_close_dkk']:lo=mid
                        else:hi=mid
                    rec['constant_growth_required']=(lo+hi)/2
                    rec['sales_at_horizon']=rs[horizon-1]['sales']
                else:rec['limit']='No funded crossing within disclosed growth grid. No extrapolated answer.'
                out['reverse_price_evidence'][f'{horizon}y_{convention}_{hurdle}']=rec
    out['interpretation_limits']=[
      'Annual year-end timing begins2027. Entry3Dec2026 to31Dec2026 stub is included only through the projected opening balance, no interim owner payout.',
      'Model dividends are cash capacity under a stated feasible share-class policy, not enforceable distributions or a management payout forecast.',
      'No precision claim for unreported Q4 cash, 2026 remaining employee claims, MicroBioGen acquired cash or detailed covenant headroom.',
      'Terminal sale remains material. Retained current EBITDA multiple is a market-pricing sensitivity, not independently earned value.',
      'Nominal EUR business paths, constant DKK/EUR base. Translation sensitivities do not model operating FX pass-through.',
      'Capitalized-interest convention: reported Q4 capex contains2m assumed interest and Q4 operating-interest line excludes it. Forward capex budgets are ex-financing, all debt interest charged separately.'
    ]
    (output_dir/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    with (output_dir/'annual-cash-paths.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(allrows[0]),lineterminator='\n');writer.writeheader();writer.writerows(allrows)
    print(json.dumps({'python':platform.python_version(),'opening':out['opening'],
      'summary':{name:([{'years':v['horizon_years'],'convention':v['convention'],'irr':v['irr'],'price12':v['entry_price_dkk_for_return_hurdles']['0.12']} for v in sr['valuations']] if sr['valuations'] else sr['failure_year_partial_calculation']) for name,sr in out['scenario_results'].items()}},indent=2))


if __name__=='__main__':
    base=Path(__file__).resolve().parent
    main(Path(sys.argv[1]) if len(sys.argv)>1 else base/'inputs.json',Path(sys.argv[2]) if len(sys.argv)>2 else base)
