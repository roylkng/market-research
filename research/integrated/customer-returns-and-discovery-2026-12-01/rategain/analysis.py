"""Dated price refresh and customer contribution illustrations, no forecast changes.

Run: python analysis.py. The prior reviewed model and every annual operating cash
flow remain untouched. Output is refresh-results.json beside this script.
"""
from pathlib import Path
import copy
import hashlib
import json

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1]/'option-economics-2026-12-01'/'rategain'

def main():
    inputs=json.loads((HERE/'refresh-inputs.json').read_text())
    raw=(PRIOR/'model-results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==inputs['prior_model_results_sha256']
    prior=json.loads(raw)
    common=prior['common']
    price=inputs['nse_close']
    entry=price*(1+common['entry_cost_rate'])

    def refresh(horizons):
        output=copy.deepcopy(horizons)
        for year,h in output.items():
            h['prior_price_cagr']=h['cagr']
            h['entry_cash_per_share']=entry
            h['cagr']=(h['net_exit_cash_per_share']/entry)**(1/int(year))-1
            # Reverse entry values do not change when only the observed quote changes.
            for target in (10,12,15,18):
                assert abs(h[f'reverse_price_{target}pct']*(1+target/100)**int(year)*(1+common['entry_cost_rate'])-h['net_exit_cash_per_share'])<1e-6
        return output

    cases={name:refresh(c['horizons']) for name,c in prior['cases'].items()}
    sensitivities={name:refresh(h) for name,h in prior['sensitivities'].items()}
    opening_excess=prior['entry_excess_cash']
    current_ev=price*common['shares_cr']+common['opening_debt']-opening_excess
    denom=prior['cases']['working']['annual'][0]['normalized_unlevered_owner_cash']
    current_multiple=current_ev/denom
    current_unchanged={}
    for case in ('working','success'):
        case_horizons={}
        for year in ('5','10'):
            n=int(year)
            row=prior['cases'][case]['annual'][n-1]
            excess=max(row['ending_cash']-row['operating_cash_buffer'],0)
            ev=row['normalized_unlevered_owner_cash']*current_multiple
            terminal=(ev+excess-row['ending_debt'])/row['ending_shares_cr']
            net=terminal*(1-common['exit_cost_rate'])
            case_horizons[year]=dict(years=n,exit_owner_cash_multiple=current_multiple,
                terminal_price=terminal,net_exit_cash_per_share=net,entry_cash_per_share=entry,
                cagr=(net/entry)**(1/n)-1,
                reverse_price_12pct=net/(1+common['entry_cost_rate'])/1.12**n,
                reverse_price_15pct=net/(1+common['entry_cost_rate'])/1.15**n)
        current_unchanged[case]=case_horizons

    p=inputs['customer_illustration']
    c=p['commission_rate']
    m=p['hotel_contribution_margin_before_marketing']
    ota=p['avoided_ota_commission_rate']
    d=p['incremental_direct_cost_rate']
    breakevens=[]
    for a in p['attribution_rates']:
        for q in p['ota_shift_shares']:
            f=max(0,(c*a+d-q*ota)/m)
            breakevens.append(dict(attribution_fraction=a,ota_shift_share=q,
                fee_per_100=p['booking_value']*c*a,
                genuinely_new_booking_fraction_required=f,
                feasible=f+q<=1,
                attributed_booking_roas_if_denominator_is_final_commission=1/(c*a)))
    examples=[]
    for label,f,q,a in [
        ('Existing direct demand dominates',.10,.10,1),
        ('Mix produces positive contribution',.25,.25,1),
        ('Same customer mix with fractional billing',.25,.25,.6),
    ]:
        profit=p['booking_value']*(f*m+q*ota-c*a-d)
        examples.append(dict(label=label,new_demand_share=f,ota_shift_share=q,
            attribution_fraction=a,incremental_hotel_contribution_per_100=profit,
            commission_per_100=p['booking_value']*c*a))
    funding=inputs['funding_sensitivity']
    pretax=funding['hypothetical_principal_cr']*funding['hypothetical_external_rate_reduction']
    aftertax=pretax*(1-funding['tax_rate'])
    out=dict(as_of=inputs['as_of'],price=price,previous_price=common['price'],
        price_change_fraction=price/common['price']-1,
        methodology='Price-only: retain every old annual cash flow, terminal value and hypothetical future equity-issue price. No new operating or funding assumption. Future stress equity issuance is therefore still priced at the prior reference fraction, not the new quote.',
        source_pins=dict(prior_results_sha256=inputs['prior_model_results_sha256'],
            market_archive_sha256=inputs['archive_sha256']),
        costs=dict(entry=common['entry_cost_rate'],exit=common['exit_cost_rate']),
        entry=dict(market_cap=price*common['shares_cr'],excess_cash=opening_excess,
            required_operating_cash=prior['entry_operating_cash_buffer'],enterprise_value=current_ev,
            owner_cash_denominator=denom,current_entry_owner_cash_multiple=current_multiple,
            prior_entry_owner_cash_multiple=prior['entry_ev_to_working_year1_normalized_owner_cash']),
        cases=cases,retained_prior_sensitivities=sensitivities,
        current_entry_multiple_unchanged=current_unchanged,
        customer_economics=dict(formula='Incremental contribution / full attributed completed-booking value = new-demand fraction * pre-marketing contribution margin + OTA-shift fraction * avoided OTA commission - commission rate * contractual attribution fraction - additional direct costs',
            classification='Illustration only. 15% is the public offer, while 50% contribution, 18% OTA cost, 60% fractional attribution and customer mix are analyst assumptions. Fractions refer to booking value. No group valuation input is changed.',
            assumptions=p,breakeven_rows=breakevens,examples=examples,
            limitation='No capacity displacement, ancillary profit, customer lifetime value, price discount or differences in transaction cost. q must mean a booking of the same hotel shifted from OTA, not all observed direct bookings. Rooms assumed otherwise available.'),
        funding_sensitivity=dict(**funding,annual_pretax_saving_cr=pretax,
            annual_aftertax_saving_cr=aftertax,aftertax_fraction_of_working_year1_owner_cash=aftertax/denom,
            limitation='A hypothetical scale illustration, not a forecast or executed HDFC term. Actual rate, fees, hedge cost, term and disbursement remain unverified. Do not capitalize indefinitely when original model repays debt early.'),
        model_change='None. Existing revenue growth, 23% working margin, claim cash and dilution are retained.')
    (HERE/'refresh-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Price',price,'current entry multiple',round(current_multiple,6))
    for name,h in cases.items():
        print(name,{y:round(v['cagr']*100,4) for y,v in h.items()})
    print('Current multiple unchanged', {name:{y:round(h['cagr']*100,4) for y,h in horizons.items()} for name,horizons in current_unchanged.items()})
    print('Customer break-even rows',breakevens)

if __name__=='__main__':
    main()
