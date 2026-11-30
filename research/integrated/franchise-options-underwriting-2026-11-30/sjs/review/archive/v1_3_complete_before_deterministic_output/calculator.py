#!/usr/bin/env python3
"""SJS funded owner-economics paths. Python 3.12.14, standard library only.

All amounts are INR crore except exact shares, prices and per-share figures.
No probability weights, automatic equity financing, terminal cash double count,
or forecast of a realizable exit price. See assumptions.json and README.md.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def irr(flows: list[float]) -> float | None:
    if not flows or flows[0] >= 0 or not any(x > 0 for x in flows[1:]):
        return None
    def npv(r: float) -> float:
        return sum(x / (1 + r) ** t for t, x in enumerate(flows))
    lo, hi = -0.999, 1.0
    while npv(hi) > 0 and hi < 1024:
        hi *= 2
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(140):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def simulate(a: dict, scenario: dict, overrides: dict | None = None) -> dict:
    s = deepcopy(scenario)
    if overrides:
        for k, v in overrides.items():
            s[k] = deepcopy(v)
    c = a['common']
    b = a['opening_bridge']
    cash = b['cash_and_current_investments'] - sum(b['holdbacks'].values())
    cash += s.get('opening_cash_adjustment', 0)
    opening_cash = cash
    shares = c['issued_shares']
    core = c['core_revenue_anchor']
    nwc = c['opening_operating_working_capital']
    capacity = c['core_capacity_after_committed_spend']
    display_capital = 0.0
    rows = []
    failure = None
    for j in range(10):
        year = j + 1
        start_cash, start_shares = cash, shares
        core *= 1 + s['core_growth'][j]
        display = s['display_revenue'][j]
        total = core + display
        option_shares = c['existing_option_issuance'][j]
        strike_cash = c['existing_option_proceeds'][j]
        new_dilution = round(shares * s.get('extra_dilution_per_year', 0))
        shares += option_shares + new_dilution

        # Core margins explicitly include a cash substitute for future incentives.
        # Therefore known options dilute once, future compensation costs cash,
        # and the same future grant is not charged again as assumed dilution.
        core_cash_incentive = core * c['future_incentive_cash_pct']
        core_ebitda_before_incentive = core * (s['core_ebitda_margin'][j] + c['future_incentive_cash_pct'])
        core_ebitda = core_ebitda_before_incentive - core_cash_incentive
        core_lease = c['core_lease_cash_anchor'] * (1 + s['lease_escalation']) ** year
        core_lease += max(0, core - c['core_capacity_after_committed_spend']) * c['lease_cash_on_extra_core_revenue']
        core_maintenance = core * s['core_maintenance_pct']
        core_owner_pretax = core_ebitda - core_lease - core_maintenance
        core_cash_tax = max(0, core_owner_pretax) * s['cash_tax_rate']
        core_owner_profit = core_owner_pretax - core_cash_tax

        dc = s['display_costs']
        purchased = display * dc['purchased_components_pct']
        conversion = display * dc['conversion_pct']
        royalty = display * dc['royalty_pct']
        warranty = display * dc['warranty_pct']
        sales_admin = display * dc['sales_admin_pct']
        discounts = display * dc['customer_discount_pct']
        fixed = s['display_fixed_cash_cost'][j]
        display_ebitda = display - purchased - conversion - royalty - warranty - sales_admin - discounts - fixed
        display_required_capital = display / s['display_asset_turns']
        display_extra_lease = max(0, display_required_capital - 65) / 65 * c['display_initial_annual_rent_proxy'] * (1+s['lease_escalation'])**year
        display_lease = s['display_lease_cash'][j] + display_extra_lease
        display_maintenance = display * s['display_maintenance_pct']
        display_owner_pretax = display_ebitda - display_lease - display_maintenance
        # Separate companies: no assumed immediate tax credit for startup losses.
        display_cash_tax = max(0, display_owner_pretax) * s['cash_tax_rate']
        display_owner_profit = display_owner_pretax - display_cash_tax

        core_committed = s['core_committed_growth_capex'][j]
        core_extra = max(0, core - capacity) / s['core_incremental_asset_turns']
        capacity += core_extra * s['core_incremental_asset_turns']
        display_committed = s['display_committed_capex'][j]
        display_capital += display_committed
        display_extra = max(0, display / s['display_asset_turns'] - display_capital)
        display_capital += display_extra
        growth_capex = core_committed + core_extra + display_committed + display_extra
        nwc_target = core * s['core_nwc_pct'][j] + display * s['display_nwc_pct']
        nwc_change = nwc_target - nwc
        nwc = nwc_target
        minimum_cash = total * c['minimum_operating_cash_pct']
        treasury_income = max(0, start_cash - minimum_cash) * s['treasury_yield_pretax']
        treasury_tax = treasury_income * s['cash_tax_rate']
        treasury_net = treasury_income - treasury_tax
        shock = s['one_time_owner_cost'][j]
        cash_fcf = core_owner_profit + display_owner_profit - growth_capex - nwc_change - shock
        before_dividend = start_cash + cash_fcf + treasury_net + strike_cash

        # Dividends are feasible distributions, never financed by a fictitious issue.
        # The low observed payout is retained as the planning convention.
        requested_dividend = max(0, core_owner_profit + display_owner_profit + treasury_net) * s['dividend_payout']
        dividend = min(requested_dividend, max(0, before_dividend - minimum_cash))
        cash = before_dividend - dividend
        if cash < 0 and failure is None:
            failure = {'year': year, 'cash_shortfall_crore': -cash, 'reason': 'Unfunded cash exhaustion. No debt/equity rescue assumed.'}
        # A buyer at the exit still funds the next increment of growth.
        # Terminal value uses next-year owner cash after 4% ongoing investment,
        # not current profit with all future capacity/working capital assumed free.
        tg=s.get('terminal_growth',c['terminal_growth'])
        next_core_lease=core_lease*(1+s['lease_escalation'])+core*tg*c['lease_cash_on_extra_core_revenue']
        next_core_pretax=core_ebitda*(1+tg)-next_core_lease-core_maintenance*(1+tg)
        next_core_profit=next_core_pretax-max(0,next_core_pretax)*s['cash_tax_rate']
        next_display_required=display*(1+tg)/s['display_asset_turns']
        next_extra_rent=max(0,next_display_required-max(65,display_required_capital))/65*c['display_initial_annual_rent_proxy']*(1+s['lease_escalation'])**(year+1)
        next_display_lease=display_lease*(1+s['lease_escalation'])+next_extra_rent
        next_display_pretax=display_ebitda*(1+tg)-next_display_lease-display_maintenance*(1+tg)
        next_display_profit=next_display_pretax-max(0,next_display_pretax)*s['cash_tax_rate']
        terminal_growth_capex=core*tg/s['core_incremental_asset_turns']+display*tg/s['display_asset_turns']
        terminal_growth_nwc=core*tg*s['core_nwc_pct'][j]+display*tg*s['display_nwc_pct']
        terminal_buffer_increase=total*tg*c['minimum_operating_cash_pct']
        terminal_owner_cash=next_core_profit+next_display_profit-terminal_growth_capex-terminal_growth_nwc-terminal_buffer_increase
        row = {
            'scenario': s['id'], 'year': year, 'year_end': f'{2026 + year}-11-30',
            'core_revenue': core, 'display_revenue': display, 'total_revenue': total,
            'core_ebitda_before_future_incentive_cash': core_ebitda_before_incentive,
            'future_incentive_cash': core_cash_incentive, 'core_ebitda': core_ebitda,
            'core_cash_lease': core_lease, 'core_maintenance_capex': core_maintenance,
            'core_cash_tax': core_cash_tax, 'core_owner_profit': core_owner_profit,
            'display_purchased_components': purchased, 'display_conversion_cost': conversion,
            'display_royalty_cost': royalty, 'display_warranty_cost': warranty,
            'display_sales_admin_cost': sales_admin, 'display_customer_discounts': discounts,
            'display_fixed_cash_cost': fixed, 'display_ebitda': display_ebitda,
            'display_cash_lease': display_lease, 'display_extra_facility_lease':display_extra_lease,
            'display_maintenance_capex': display_maintenance,
            'display_cash_tax': display_cash_tax, 'display_owner_profit': display_owner_profit,
            'owner_operating_profit': core_owner_profit + display_owner_profit,
            'core_committed_growth_capex': core_committed, 'core_extra_growth_capex': core_extra,
            'display_committed_capex': display_committed, 'display_extra_growth_capex': display_extra,
            'display_cumulative_growth_capital': display_capital,
            'total_growth_capex': growth_capex, 'operating_working_capital': nwc,
            'working_capital_cash_increase': nwc_change, 'other_owner_cost': shock,
            'unlevered_owner_fcf': cash_fcf, 'cash_start': start_cash,
            'treasury_income_pretax': treasury_income, 'treasury_cash_tax': treasury_tax,
            'option_exercise_proceeds': strike_cash, 'cash_before_dividend': before_dividend,
            'dividend_crore': dividend, 'cash_end': cash, 'minimum_operating_cash': minimum_cash,
            'cash_headroom': cash - minimum_cash, 'debt_end': 0.0,
            'shares_start': start_shares, 'existing_options_issued': option_shares,
            'extra_dilution_shares': new_dilution, 'shares_end': shares,
            'owner_profit_per_share': (core_owner_profit + display_owner_profit) * 1e7 / shares,
            'dividend_per_share': dividend * 1e7 / shares,
            'owner_fcf_per_share': cash_fcf * 1e7 / shares,
            'terminal_growth_rate':tg,'terminal_next_owner_profit':next_core_profit+next_display_profit,
            'terminal_growth_capex':terminal_growth_capex,'terminal_growth_working_capital':terminal_growth_nwc,
            'terminal_cash_buffer_increase':terminal_buffer_increase,'terminal_funded_owner_cash':terminal_owner_cash,
            'transaction_cost_fraction':c['transaction_cost_fraction'],
        }
        assert abs(cash - (start_cash + cash_fcf + treasury_net + strike_cash - dividend)) < 1e-7
        assert shares >= start_shares and dividend >= 0
        rows.append(row)
        if failure:
            break
    opening_headroom=opening_cash-c['core_revenue_anchor']*c['minimum_operating_cash_pct']
    return {'id': s['id'], 'description': s['description'], 'opening_cash': opening_cash,
            'solvent': failure is None, 'failure': failure,
            'minimum_cash_headroom': min([opening_headroom]+[r['cash_headroom'] for r in rows]),
            'opening_cash_headroom':opening_headroom,'annual': rows}


def valuation(path: dict, horizon: int, multiple: float, price: float, rates: list[float], basis: str='funded_terminal_cash') -> dict:
    if not path['solvent'] and path['failure']['year'] <= horizon:
        return {'horizon': horizon, 'multiple': multiple, 'funding_failed': True,
                'irr': None, 'entry_prices': {}, 'terminal_price': None,
                'loss_case_warning': 'No going-concern exit valuation. Recovery is unestimated, not silently set to a rescued business.'}
    rows = path['annual'][:horizon]
    r = rows[-1]
    terminal_earnings=r['terminal_funded_owner_cash'] if basis=='funded_terminal_cash' else r['owner_operating_profit']
    value = max(0, terminal_earnings) * multiple
    excess_cash = max(0, r['cash_end'] - r['minimum_operating_cash'])
    terminal = (value + excess_cash - r['debt_end']) * 1e7 / r['shares_end']
    dividends = [x['dividend_per_share'] for x in rows]
    friction=r['transaction_cost_fraction']
    terminal_net=terminal*(1-friction)
    flows = [-price*(1+friction), *dividends]
    flows[-1] += terminal_net
    entries = {str(rate): (sum(d / (1 + rate) ** (i+1) for i,d in enumerate(dividends)) + terminal_net / (1+rate)**horizon)/(1+friction) for rate in rates}
    return {'horizon': horizon, 'multiple': multiple, 'funding_failed': False,
            'terminal_price': terminal, 'terminal_price_after_exit_friction':terminal_net,
            'terminal_basis':basis,'terminal_cash_or_profit_crore':terminal_earnings,
            'entry_cost_per_share':price*(1+friction), 'total_dividends_per_share': sum(dividends),
            'terminal_operating_value_crore': value, 'terminal_excess_cash_crore': excess_cash,
            'total_value_multiple_of_price': (terminal_net + sum(dividends)) / (price*(1+friction)),
            'irr': irr(flows), 'entry_prices': entries,
            'cash_component_of_terminal_value_pct': excess_cash / (value + excess_cash) if value+excess_cash else 0}


def required_core_growth(a: dict, base: dict, horizon: int, rate: float, multiple: float) -> dict:
    lo,hi = -0.05,0.4
    def f(g: float) -> tuple[float,dict]:
        s=deepcopy(base);s['core_growth']=[g]*10
        p=simulate(a,s);v=valuation(p,horizon,multiple,a['price']['close'],[rate])
        return v['entry_prices'].get(str(rate),-1),p
    if f(hi)[0] < a['price']['close']:
        return {'horizon':horizon,'desired_return':rate,'exit_multiple':multiple,'required_constant_core_growth':None,'bounded_search_failed':True}
    for _ in range(70):
        mid=(lo+hi)/2
        if f(mid)[0] < a['price']['close']:lo=mid
        else:hi=mid
    g=(lo+hi)/2;_,p=f(g);r=p['annual'][horizon-1]
    return {'horizon':horizon,'desired_return':rate,'exit_multiple':multiple,
            'required_constant_core_growth':g,'core_revenue_at_horizon':r['core_revenue'],
            'display_revenue_at_horizon':r['display_revenue'],
            'owner_profit_per_share_at_horizon':r['owner_profit_per_share'],
            'cumulative_growth_capex':sum(x['total_growth_capex'] for x in p['annual'][:horizon]),
            'solvent':p['solvent']}


def main() -> None:
    raw=(ROOT/'assumptions.json').read_bytes();a=json.loads(raw)
    paths=[simulate(a,s) for s in a['scenarios']]
    valuations={p['id']:[valuation(p,h,m,a['price']['close'],a['comparison_returns']) for h in [5,10] for m in a['exit_multiples']] for p in paths}
    pretax_growth_multiple_comparison={p['id']:[valuation(p,h,m,a['price']['close'],a['comparison_returns'],'operating_profit_before_growth') for h in [5,10] for m in a['exit_multiples']] for p in paths}
    base=next(s for s in a['scenarios'] if s['id']=='measured_adoption')
    sensitivities=[]
    specs=[
        ('core_margin_minus_3pp',{'core_ebitda_margin':[x-0.03 for x in base['core_ebitda_margin']]}),
        ('core_margin_plus_3pp',{'core_ebitda_margin':[x+0.03 for x in base['core_ebitda_margin']]}),
        ('core_maintenance_5pct',{'core_maintenance_pct':0.05}),
        ('core_working_capital_plus_5pp',{'core_nwc_pct':[x+0.05 for x in base['core_nwc_pct']]}),
        ('display_working_capital_40pct',{'display_nwc_pct':0.40}),
        ('display_components_plus_10pp',{'display_costs':dict(base['display_costs'],purchased_components_pct=base['display_costs']['purchased_components_pct']+0.10)}),
        ('display_components_minus_5pp',{'display_costs':dict(base['display_costs'],purchased_components_pct=base['display_costs']['purchased_components_pct']-0.05)}),
        ('display_royalty_plus_3pp',{'display_costs':dict(base['display_costs'],royalty_pct=base['display_costs']['royalty_pct']+0.03)}),
        ('display_warranty_3pct',{'display_costs':dict(base['display_costs'],warranty_pct=0.03)}),
        ('display_asset_turns_2x',{'display_asset_turns':2.0}),
        ('display_delayed_two_years',{'display_revenue':[0,0]+base['display_revenue'][:-2]}),
        ('annual_dilution_extra_1pct',{'extra_dilution_per_year':0.01}),
        ('cash_tax_30pct',{'cash_tax_rate':0.30}),
        ('no_treasury_return',{'treasury_yield_pretax':0.0}),
        ('dividend_payout_30pct',{'dividend_payout':0.30}),
        ('dividend_payout_80pct',{'dividend_payout':0.80}),
        ('display_initial_license_cost_10cr',{'one_time_owner_cost':[12]+base['one_time_owner_cost'][1:]}),
        ('core_expansion_asset_turns_2x',{'core_incremental_asset_turns':2.0}),
        ('terminal_growth_0pct',{'terminal_growth':0.0}),
        ('terminal_growth_8pct',{'terminal_growth':0.08}),
        ('opening_holdbacks_returned_26cr',{'opening_cash_adjustment':26.027}),
        ('extra_acquisition_200cr_no_earnings_credit',{'one_time_owner_cost':[200]+base['one_time_owner_cost'][1:]}),
        ('option_upfront_no_strike_proceeds',{'opening_cash_adjustment':-sum(a['common']['existing_option_proceeds'])}),
    ]
    for name,override in specs:
        p=simulate(a,base,override)
        sensitivities.append({'name':name,'changes':override,'solvent':p['solvent'],
                              'minimum_cash_headroom':p['minimum_cash_headroom'],
                              'valuation_5y_24x':valuation(p,5,24,a['price']['close'],a['comparison_returns']),
                              'valuation_10y_24x':valuation(p,10,24,a['price']['close'],a['comparison_returns'])})
    renewal_stress={
        'display_revenue':base['display_revenue'][:4]+[0]*6,
        'display_fixed_cash_cost':base['display_fixed_cash_cost'][:4]+[3,1,1,1,1,1],
        'one_time_owner_cost':[2,0,0,0,20+base['display_revenue'][3]*base['display_nwc_pct']*.40,0,0,0,0,0]
    }
    rp=simulate(a,base,renewal_stress)
    sensitivities.append({'name':'five_year_B0E_license_not_renewed_after_2030',
                         'basis':'Executed18Dec2025filingdisclosesfive-yearIndiaTechnologylicence. Effective-date/renewaltermsnotpublic. Approximateexpiryend2030assumingexecutionstart. Alllicenseddisplayactivitystopsinyear5,60%displayNWCrecovers,20croreclosurecost,leasecontinues. Severe boundedcase, notforecast.',
                         'changes':renewal_stress,'solvent':rp['solvent'],
                         'minimum_cash_headroom':rp['minimum_cash_headroom'],
                         'valuation_5y_24x':valuation(rp,5,24,a['price']['close'],a['comparison_returns']),
                         'valuation_10y_24x':valuation(rp,10,24,a['price']['close'],a['comparison_returns'])})
    reverse=[required_core_growth(a,base,h,rate,m) for h in [5,10] for rate in [0.08,0.10,0.12,0.15] for m in [18,24,30]]
    ltm=deepcopy(a);ltm['common']['core_revenue_anchor']=1047.379
    lp=simulate(ltm,base)
    sensitivities.append({'name':'LTM_revenue_anchor_1047.379','solvent':lp['solvent'],
                         'valuation_5y_24x':valuation(lp,5,24,a['price']['close'],a['comparison_returns']),
                         'valuation_10y_24x':valuation(lp,10,24,a['price']['close'],a['comparison_returns'])})
    decompositions=[]
    for scenario_id in ['measured_adoption','capability_compounds']:
        sc=deepcopy(next(s for s in a['scenarios'] if s['id']==scenario_id))
        sc.update(display_revenue=[0]*10,display_fixed_cash_cost=[0]*10,display_lease_cash=[0]*10,
                  display_committed_capex=[0]*10,one_time_owner_cost=[0]*10)
        cp=simulate(a,sc);wp=next(p for p in paths if p['id']==scenario_id)
        for h in [5,10]:
            cv=valuation(cp,h,24,a['price']['close'],[.08,.10,.12,.15]);wv=valuation(wp,h,24,a['price']['close'],[.08,.10,.12,.15])
            decompositions.append({'scenario':scenario_id,'horizon':h,'exit_multiple':24,
                                   'core_only_entry_prices':cv['entry_prices'],
                                   'display_incremental_entry_value':{k:wv['entry_prices'][k]-v for k,v in cv['entry_prices'].items()},
                                   'core_only_irr':cv['irr'],'with_display_irr':wv['irr']})
    out={'model_version':'1.3','valuation_date':a['valuation_date'],
         'python_version_required':'3.12.14','input_sha256':hashlib.sha256(raw).hexdigest(),
         'generated_at_utc':datetime.now(timezone.utc).isoformat(),
         'opening_bridge':a['opening_bridge'],'paths':paths,'valuations':valuations,
         'pre_growth_profit_multiple_alternative':pretax_growth_multiple_comparison,
         'sensitivities':sensitivities,'reverse_constant_core_growth':reverse,'display_option_decomposition':decompositions,
         'verification':{'funding_checked_each_year':True,'no_rescue_financing':True,
                         'cash_recursion_assertions_passed':True,
                         'retained_cash_valued_once_at_exit':True,
                         'property_sale_not_in_forecast_profit':True}}
    # Preserve every previously generated numerical output before rerunning.
    archive=ROOT/'review'/'archive';archive.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    for name in ['results.json','annual.csv','decision_tables.md']:
        p=ROOT/name
        if p.exists():(archive/f'{stamp}_{name}').write_bytes(p.read_bytes())
    (ROOT/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    rows=[r for p in paths for r in p['annual']]
    with (ROOT/'annual.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    lines=['# Reproducible decision tables','','All amounts are INR crore except per-share prices. Scenario assumptions are not probabilities.','',
           '| Path | Five-year IRR at24x | Ten-year IRR at24x | Year5 revenue | Year10 revenue | Minimum cash headroom |',
           '|---|---:|---:|---:|---:|---:|']
    for p in paths:
        vv={v['horizon']:v for v in valuations[p['id']] if v['multiple']==24}
        def fmt(v):return 'Funding failed' if v['irr'] is None else f"{v['irr']*100:.2f}%"
        r5=next((r['total_revenue'] for r in p['annual'] if r['year']==5),None)
        r10=next((r['total_revenue'] for r in p['annual'] if r['year']==10),None)
        lines.append(f"| {p['id']} | {fmt(vv[5])} | {fmt(vv[10])} | {r5 if r5 is not None else 'failed'} | {r10 if r10 is not None else 'failed'} | {p['minimum_cash_headroom']:.2f} |")
    (ROOT/'decision_tables.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'model_version':'1.3','paths':[{p['id']:{'solvent':p['solvent'],'minimum_headroom':p['minimum_cash_headroom']}} for p in paths],
                      'output':'results.json, annual.csv, decision_tables.md'},indent=2))


if __name__=='__main__':
    main()
