"""Independent cash reconstruction and economic challenge of the Veralto case.

Does not import the author calculator. Shared factual inputs and hypothetical
scenarios mean this remains dependent research, not independent market evidence.
"""
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent


def close(a,b,label):
    assert math.isclose(a,b,rel_tol=2e-11,abs_tol=2e-8),(label,a,b)


def rate(cash):
    low,high=-.95,1.0
    for _ in range(180):
        mid=(low+high)/2
        value=math.fsum(x/(1+mid)**t for t,x in enumerate(cash))
        if value>0:
            low=mid
        else:
            high=mid
    return (low+high)/2


def start(d):
    f=d['reported']
    a=d['assumptions']
    sales=f['fy25_sales']*(1+a['fy26_guidance_sales_growth_midpoint'])
    added=f['cleanwater_ltm_sales']*a['cleanwater_extra_annualization_fraction']
    normalized_ebita=(sales*(f['fy25_adjusted_ebit']/f['fy25_sales']+a['fy26_guidance_margin_expansion'])
        -f['ytd_tariff_refunds']
        +added*(f['cleanwater_tax_adjusted_price']/f['cleanwater_entry_ebitda_multiple']/f['cleanwater_ltm_sales']-a['depreciation_sales_ratio']))
    revenue=sales+added
    legacy=f['fy25_pension_obligation']-f['fy25_pension_plan_assets']+f['q3_deferred_compensation_liability']+f['q3_derivative_liabilities']-f['q3_derivative_assets']
    cash=(f['q3_cash']-f['cleanwater_gross_purchase_price']-f['q4_buybacks_disclosed_through_oct28']
        -f['q3_common_shares']*f['quarterly_dividend_per_share']-f['commercial_paper_face']
        -legacy-a['legacy_tax_repatriation_risk_reserve'])
    debt=f['q3_debt_carrying']+f['debt_issuance_costs_discount']-f['commercial_paper_face']
    shares=f['common_shares_oct20']+a['opening_dilution_allowance_million']
    return revenue,normalized_ebita/revenue,cash,debt,shares,legacy


def terminal_cash(sales,margin,s,a):
    new_sales=sales*(1+a['terminal_growth'])
    tax_profit=new_sales*(margin-a['recurring_adjustment_reserve_ratio'])
    operating=tax_profit*(1-s['tax_rate'])
    physical=new_sales*(a['depreciation_sales_ratio']-s['capex_sales_ratio'])
    extra=new_sales-sales
    return operating+physical-extra*(s['incremental_nwc_ratio']+a['minimum_cash_sales_ratio'])


def rebuild(d,name):
    s=d['scenarios'][name]
    a=d['assumptions']
    sales,_,cash,debt,shares,_=start(d)
    debt_rows=d['debt_schedule']
    bridge=0.0
    rows=[]
    for t in range(1,11):
        old_sales=sales
        old_cash=cash
        old_debt=debt
        sales*=1+(s['growth_years_1_5'] if t<=5 else s['growth_years_6_10'])
        margin=(s['margin_year1']+(s['margin_year5']-s['margin_year1'])*(t-1)/4 if t<=5 else
                s['margin_year5']+(s['margin_year10']-s['margin_year5'])*(t-5)/5)
        interest=bridge*s['bridge_interest_rate']
        principal=0.0
        cash_day_adjustment=0.0
        reserve=0.0
        for loan in debt_rows:
            maturity=loan['repay_year']
            if maturity>=t:
                interest+=loan['principal_usd_m']*loan['coupon']*(loan['coupon_fraction_in_maturity_year'] if maturity==t else 1)
            if maturity==t:
                principal+=loan['principal_usd_m']
                if loan.get('reserve_at_prior_year_end'):
                    cash_day_adjustment+=loan['principal_usd_m']*(1-loan['coupon_fraction_in_maturity_year'])
            steps=maturity-t
            prefund=a['january_maturity_prefunding_years']
            if loan.get('reserve_at_prior_year_end') and 1<=steps<=prefund:
                reserve+=loan['principal_usd_m']*(prefund-steps+1)/prefund
        earned_interest=max(0,old_cash-cash_day_adjustment)*a['cash_interest_rate']
        profit=sales*(margin-a['recurring_adjustment_reserve_ratio'])-interest+earned_interest
        tax=max(0,profit)*s['tax_rate']
        nwc=(sales-old_sales)*s['incremental_nwc_ratio']+s.get('temporary_nwc_drag',{}).get(str(t),0)
        operating=(profit-tax+sales*(a['depreciation_sales_ratio']-s['capex_sales_ratio'])-nwc
                   -a['remaining_restructuring_cash_schedule'].get(str(t),0))
        floor=sales*a['minimum_cash_sales_ratio']+reserve
        available=old_cash+operating-principal
        draw=max(0,floor-available)
        bridge+=draw
        available+=draw
        repay=min(bridge,max(0,available-floor))
        bridge-=repay
        available-=repay
        distribution=max(0,available-floor)
        cash=available-distribution
        debt=old_debt-principal+draw-repay
        close(old_cash+operating+draw-principal-repay-distribution,cash,'cash rollforward')
        rows.append({'year':t,'sales':sales,'margin':margin,'beginning_cash':old_cash,
            'cash_after_interest_tax_reinvestment':operating,'gross_interest':interest,
            'cash_interest':earned_interest,'cash_tax':tax,'incremental_nwc':nwc,
            'scheduled_debt_repayment':principal,'new_bridge_debt':draw,'bridge_debt_repayment':repay,
            'ending_bridge_debt':bridge,'ending_cash':cash,'ending_debt':debt,
            'required_operating_cash':sales*a['minimum_cash_sales_ratio'],
            'cash_earmarked_for_next_january_maturity':reserve,
            'owner_distribution':distribution,'owner_distribution_per_share':distribution/shares})
    return rows


def value(d,name,rows,horizon,multiple):
    a=d['assumptions']
    _,_,_,_,shares,_=start(d)
    end=rows[horizon-1]
    funded=terminal_cash(end['sales'],end['margin'],d['scenarios'][name],a)
    # Earmarked debt cash is included here while the matching debt is deducted.
    equity=max(0,funded*multiple-end['ending_debt']+end['ending_cash']-end['required_operating_cash'])
    terminal=equity/shares*(1-a['exit_cost_rate'])
    flows=[-d['reference_price']['usd']*(1+a['entry_cost_rate'])]
    flows.extend(row['owner_distribution_per_share'] for row in rows[:horizon])
    flows[-1]+=terminal
    return {'irr':rate(flows),'terminal_equity':equity,'terminal_owner_cash':funded,
        'cashflows':flows,'terminal_value_share_of_pv':terminal/(1+rate(flows))**horizon/(-flows[0])}


def main():
    d=json.loads((BASE/'inputs.json').read_text())
    reported=json.loads((BASE/'results.json').read_text())
    a=d['assumptions']
    sales,margin,cash,debt,shares,legacy=start(d)
    close(sales,reported['opening']['annualized_sales_basis'],'opening sales')
    close(cash,reported['opening']['cash_available_after_legacy_reserves'],'opening cash')
    close(debt,reported['opening']['gross_debt_after_assumed_cp_repayment'],'opening debt')
    close(legacy,95,'legacy claims')
    excess=cash-sales*a['minimum_cash_sales_ratio']
    retained=(d['reference_price']['usd']*shares+debt-excess)/terminal_cash(sales,margin,d['scenarios']['working'],a)
    close(retained,reported['retained_current_analytical_ev_to_funded_cash_multiple'],'retained multiple')
    checks={}
    all_rows=0
    max_error=0.0
    for name in d['scenarios']:
        rebuilt=rebuild(d,name)
        author_rows=[r for r in reported['annual_rows'] if r['scenario']==name]
        for expected,actual in zip(rebuilt,author_rows,strict=True):
            for key in expected:
                if key=='margin':
                    actual_value=actual['ebita_margin_before_reserve']
                else:
                    actual_value=actual[key]
                close(expected[key],actual_value,f'{name} year{expected["year"]} {key}')
                max_error=max(max_error,abs(expected[key]-actual_value))
            all_rows+=1
        assert max(row['new_bridge_debt'] for row in rebuilt)<1e-8
        close(rebuilt[3]['cash_earmarked_for_next_january_maturity'],362.5,'2030prefunding')
        close(rebuilt[4]['cash_earmarked_for_next_january_maturity'],725,'2031prefunding')
        close(rebuilt[6]['ending_debt'],0,'debt extinguished')
        checks[name]={}
        for convention,multiple in [('common_terminal_convention',a['common_terminal_multiple']),('retained_current_valuation',retained)]:
            checks[name][convention]={}
            for horizon in [5,10]:
                value_check=value(d,name,rebuilt,horizon,multiple)
                output=reported['scenario_results'][name][convention][str(horizon)]
                close(value_check['irr'],output['annualized_usd_irr'],'IRR')
                close(value_check['terminal_equity'],output['terminal_equity_value'],'exit equity')
                close(value_check['terminal_value_share_of_pv'],output['terminal_value_fraction_of_discounted_inflows_at_irr'],'terminal share')
                for x,y in zip(value_check['cashflows'],output['cashflows_per_share_after_entry_exit_cost'],strict=True):
                    close(x,y,'investor cash')
                checks[name][convention][str(horizon)]=value_check
    # Different economic assumptions, evaluated with this independent rebuild.
    stress=deepcopy(d)
    stress['assumptions']['legacy_tax_repatriation_risk_reserve']=250
    s=stress['scenarios']['working']
    for key in ['margin_year1','margin_year5','margin_year10']:
        s[key]-=.015
    s['capex_sales_ratio']+=.005
    s['incremental_nwc_ratio']+=.04
    stressed_rows=rebuild(stress,'working')
    stressed={str(h):value(stress,'working',stressed_rows,h,20) for h in [5,10]}
    zero_sbc=deepcopy(d)
    for key in ['margin_year1','margin_year5','margin_year10']:
        zero_sbc['scenarios']['working'][key]+=a['economic_sbc_ratio_included_in_margin']
    free_comp_rows=rebuild(zero_sbc,'working')
    free_comp={str(h):value(zero_sbc,'working',free_comp_rows,h,25)['irr'] for h in [5,10]}
    out={
        'issued':'2026-12-03','status':'PASS_INDEPENDENT_CASH_RECONSTRUCTION_WITH_ECONOMIC_LIMITS',
        'method':'Standalone rebuild from the same disclosed inputs, without importing the author engine. Financial assumptions remain dependent and uncalibrated.',
        'input_sha256':hashlib.sha256((BASE/'inputs.json').read_bytes()).hexdigest(),
        'author_results_sha256':hashlib.sha256((BASE/'results.json').read_bytes()).hexdigest(),
        'author_calculator_sha256':hashlib.sha256((BASE/'calculate_veralto.py').read_bytes()).hexdigest(),
        'annual_rows_rebuilt':all_rows,'largest_absolute_ledger_difference_usd_m':max_error,
        'reported_results_reconstructed':checks,
        'joint_downside_assumptions':{'working_margins_reduced_by':.015,'capex_ratio_increase':.005,'incremental_nwc_increase':.04,'legacy_tax_reserve':250,'terminal_multiple':20},
        'joint_downside':stressed,
        'joint_downside_additional_credit_required':max(row['ending_bridge_debt'] for row in stressed_rows),
        'joint_downside_funding_limit':'Any future bridge need is a conditional financing requirement, not assured access to the currently disclosed facility.',
        'incorrect_free_sbc_counterfactual_irr':free_comp,
        'incorrect_free_sbc_counterfactual_limit':'This deliberately removes the economic compensation charge while retaining fixed shares. It is an error illustration, not an investment scenario.',
        'evidence_limits':['Customer sourcing supports specific applications, not group-wide retention.','Annual funding is not an intrayear liquidity audit.','Opening legacy and tax reserves are conservative assumptions across differing observation dates.','Currency translation and investor taxes can change realized results.','A25x terminal multiple is an explicit convention, not verified fair value.'],
        'independent_market_trial_increment':0,'independent_validation_evidence_increment':0,
    }
    (OUT/'review-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'status':out['status'],'rows':all_rows,'max_difference':max_error,'joint_downside_irr':{h:x['irr'] for h,x in stressed.items()},'joint_downside_bridge':out['joint_downside_additional_credit_required']}))


if __name__=='__main__':
    main()
