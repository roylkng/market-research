"""Independent TCI cash-path, discount-polynomial and entry-price review.

Reads author inputs and outputs without importing or running the author model.
Uses a bracketed interest-equilibrium root instead of fixed-point iteration.
Uses Decimal discount-factor polynomial roots instead of rate-space IRR roots.
"""
from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = HERE.parents[1]


def independent_irr(flows):
    if not any(flows[1:]):
        return -1.0
    with localcontext() as ctx:
        ctx.prec = 60
        values = [Decimal(str(x)) for x in flows]
        def polynomial(q):
            answer = values[-1]
            for x in reversed(values[:-1]):
                answer = answer * q + x
            return answer
        lo, hi = Decimal(0), Decimal(1)
        while polynomial(hi) < 0:
            hi *= 2
        for _ in range(240):
            middle = (lo + hi) / 2
            if polynomial(middle) < 0:
                lo = middle
            else:
                hi = middle
        return float(1 / ((lo + hi) / 2) - 1)


def independent_pv(receipts, rate, entry_cost):
    with localcontext() as ctx:
        ctx.prec = 60
        discount = 1 + Decimal(str(rate))
        value = Decimal(0)
        for x in reversed(receipts):
            value = (value + Decimal(str(x))) / discount
        return float(value / (1 + Decimal(str(entry_cost))))


def tax(nonship, shipping, interest, jv_dividend, p):
    return (max(nonship - interest, 0) * p['corporate_tax_rate']
            + max(shipping, 0) * p['shipping_profit_tax_proxy']
            + jv_dividend * p['jv_distribution_tax_reserve'])


def rebuild(f, p, n):
    shares = f['issued_shares'] / 1e7
    cash = (f['cash_and_equivalents_cr']
            + f['current_investments_cr'] * (1 - p['opening_investment_haircut'])
            - f['completed_post_september_buyback_cr']
            - p['buyback_expense_allowance_cr']
            + p.get('opening_unreported_cash_delta_cr', 0))
    debt = f['gross_bank_debt_cr']
    nonship, shipping = f['ttm_other_operating_revenue_cr'], f['ttm_shipping_net_revenue_cr']
    jv = f['ttm_jv_profit_share_cr']
    fleet = f['old_fleet_dwt']
    noncore = f['estimated_noncore_noncurrent_investments_cr']
    rows, receipts = [], []
    for t in range(n):
        old_nonship, old_shipping = nonship, shipping
        nonship *= 1 + p['other_revenue_growth'][t]
        vg = p['shipping_volume_growth'][t]
        shipping *= (1 + vg) * (1 + p['shipping_price_growth'])
        fleet *= 1 + vg
        total = nonship + shipping
        treasury_income = max(cash-(old_nonship+old_shipping)*p['minimum_cash_ratio'],0)*p.get('excess_cash_net_yield',0)
        dn, ds = nonship - old_nonship, shipping - old_shipping
        ratio = total / f['ttm_operating_revenue_cr']
        n_ebitda = nonship * p['other_ebitda_margin'][t]
        s_ebitda = shipping * p['shipping_ebitda_margin'][t]
        ebitda = n_ebitda + s_ebitda
        n_ebit = n_ebitda - nonship * p['other_da_rate']
        s_ebit = s_ebitda - shipping * p['shipping_da_rate']
        sbc = f['ttm_share_compensation_cr'] * ratio
        minority = f['ttm_minority_profit_cr'] * ratio
        jv *= 1 + p['jv_profit_growth'][t]
        jv_cash = max(jv, 0) * p['jv_payout_ratio']
        wc = (dn * p['other_incremental_working_capital']
              + ds * p['shipping_incremental_working_capital']
              + p['working_capital_catchup_cr'][t])
        tax_assets = p['additional_tax_deposits_cr'][t]
        if tax_assets is None:
            tax_assets = max(dn + ds, 0) * p['terminal_tax_asset_ratio']
        lease = f['ttm_full_lease_cash_cr'] * ratio ** p['lease_growth_exponent']
        maintenance = (nonship * p['other_maintenance_capex_rate']
                       + shipping * p['shipping_drydock_container_capex_rate'])
        hull = p['hull_replacement_2026_cr'][t] * (1 + p['hull_cost_inflation']) ** (t + 1)
        maintenance *= p.get('maintenance_multiplier', 1)
        hull *= p.get('maintenance_multiplier', 1) * p.get('hull_schedule_cost_factor', 1)
        ship_growth = p['remaining_ship_budget_proxy_cr'] if t == 0 else 0
        if t >= 2:
            ship_growth += max(vg, 0) * old_shipping * p['shipping_growth_fixed_capital_per_revenue']
        growth = (max(dn, 0) * p['other_growth_fixed_capital_per_revenue']
                  + ship_growth + p['other_backlog_capex_allowance_cr'][t])
        growth *= p.get('growth_capex_multiplier', 1)
        capex = max(maintenance + hull + growth, p.get('annual_cash_capex_floor_cr', [0]*10)[t])
        venture = p['venture_capital_spend_cr'] * (1 + p['hull_cost_inflation']) ** t
        noncore += venture
        minimum = total * p['minimum_cash_ratio']
        esop = shares * p['esop_annual_dilution']
        esop_proceeds = esop * p['esop_exercise_price_rupees'] * (1 + p['esop_exercise_price_growth']) ** t
        scheduled = min(debt, p['scheduled_bank_repayment_cr'][t])
        before_tax_interest = (ebitda + sbc + jv_cash - wc - tax_assets - lease
                               - minority - capex - venture
                               - p['tax_dispute_cash_cr'][t] - p['jv_capital_call_cr'][t] + treasury_income)
        ceiling = max(ebitda + sbc, 0) * p['maximum_gross_debt_to_cash_ebitda']

        def funding(interest):
            taxes = tax(n_ebit, s_ebit, interest, jv_cash, p)
            pat = n_ebit + s_ebit - interest - taxes + jv - minority + treasury_income
            fcfe = before_tax_interest - taxes - interest
            available = cash + fcfe + esop_proceeds - scheduled
            dividend = min(max(pat, 0) * p['dividend_payout_ratio'], max(available - minimum, 0))
            available -= dividend
            remaining = debt - scheduled
            draw = min(max(minimum - available, 0), max(ceiling - remaining, 0))
            equity = max(minimum - available - draw, 0)
            repayment = min(remaining, max(available - minimum, 0))
            end_debt = remaining + draw - repayment
            end_cash = available + draw + equity - repayment
            return taxes, pat, fcfe, dividend, draw, equity, repayment, end_debt, end_cash

        lower, upper = 0.0, p['borrowing_rate'] * (debt + max(debt, ceiling)) + 1
        for _ in range(120):
            interest = (lower + upper) / 2
            out = funding(interest)
            residual = interest - p['borrowing_rate'] * (debt + out[7]) / 2
            if residual < 0:
                lower = interest
            else:
                upper = interest
        interest = (lower + upper) / 2
        taxes, pat, fcfe, dividend, draw, equity, repayment, end_debt, end_cash = funding(interest)
        equity_gross = equity / (1 - p['equity_issue_cost_rate'])
        shares += esop + equity_gross / (f['price_rupees'] * p['rescue_issue_price_fraction'])
        rows.append(dict(year=t+1, revenue_cr=total, implied_volume_capacity_dwt=fleet,
                         interest_cr=interest, cash_tax_accrual_proxy_cr=taxes,
                         cash_after_bank_interest_cr=fcfe, owner_pat_proxy_cr=pat,
                         capex_cr=capex, end_cash_cr=end_cash, end_bank_debt_cr=end_debt,
                         ending_shares=shares*1e7, dividend_cr=dividend,
                         dividend_per_share_rupees=dividend/shares,
                         new_borrowing_cr=draw, rescue_equity_net_cr=equity,
                         extra_debt_repayment_cr=repayment))
        cash, debt = end_cash, end_debt
        receipts.append(dividend / shares)

    g = p['terminal_nominal_growth']
    next_n, next_s = nonship * (1+g), shipping * (1+g)
    next_total = next_n + next_s
    ratio = next_total / f['ttm_operating_revenue_cr']
    n_ebitda = next_n * p['terminal_other_ebitda_margin']
    s_ebitda = next_s * p['terminal_shipping_ebitda_margin']
    jv_cash = jv * (1+p['terminal_jv_growth']) * p['jv_payout_ratio']
    taxes = tax(n_ebitda-next_n*p['other_da_rate'], s_ebitda-next_s*p['shipping_da_rate'], 0, jv_cash, p)
    working = g*(nonship*p['other_incremental_working_capital'] + shipping*p['shipping_incremental_working_capital'])
    tax_assets = total*g*p['terminal_tax_asset_ratio']
    lease = f['ttm_full_lease_cash_cr'] * ratio ** p['lease_growth_exponent']
    vg = (1+g)/(1+p['shipping_price_growth'])-1
    hull = (fleet*(1+vg)*f['delivered_vessel_cost_cr']/f['delivered_vessel_dwt']
            * p['terminal_hull_replacement_cost_factor']*(1+p['hull_cost_inflation'])**(n+1)
            / p['terminal_hull_life_years'])
    maintenance = (next_n*p['other_maintenance_capex_rate']
                   + next_s*p['shipping_drydock_container_capex_rate'] + hull)
    maintenance *= p.get('maintenance_multiplier', 1)
    growth = (nonship*g*p['other_growth_fixed_capital_per_revenue']
              + max(vg,0)*shipping*p['shipping_growth_fixed_capital_per_revenue'])
    growth *= p.get('growth_capex_multiplier', 1)
    venture = p['venture_capital_spend_cr']*(1+p['hull_cost_inflation'])**n
    funded = (n_ebitda+s_ebitda+jv_cash-taxes-working-tax_assets-lease
              -f['ttm_minority_profit_cr']*ratio-maintenance-growth-venture)
    surplus = max(cash-total*p['minimum_cash_ratio'],0)
    noncore_recovery = noncore*p['noncore_terminal_recovery_fraction']
    enterprise = max(funded,0)*p['terminal_funded_cash_multiple']
    equity_value = max(enterprise+surplus+noncore_recovery-debt,0)
    receipts[-1] += equity_value/shares*(1-p['exit_cost_rate'])
    flows = [-f['price_rupees']*(1+p['entry_cost_rate'])]+receipts
    return dict(irr=independent_irr(flows), entries={f'{r:.0%}':independent_pv(receipts,r,p['entry_cost_rate']) for r in (.08,.10,.12)},
                flows=flows, years=rows, terminal_cash=funded, enterprise=enterprise,
                equity_value=equity_value, surplus=surplus, noncore_recovery=noncore_recovery)


def main():
    inputs = json.loads((PACKET/'tci_inputs.json').read_text())
    published = json.loads((PACKET/'tci_results.json').read_text())
    facts = inputs['facts']
    errors, comparisons, independent = [], [], {}
    def compare(label, got, expected, absolute=1e-6, relative=1e-10):
        difference = abs(got-expected)
        comparisons.append(dict(label=label,absolute_difference=difference))
        if difference > max(absolute,abs(expected)*relative):
            errors.append(dict(label=label,independent=got,published=expected,difference=difference))
    for name, parameters in inputs['scenarios'].items():
        independent[name] = {}
        for n in (5,10):
            actual = rebuild(facts,parameters,n)
            expected = published['scenarios'][name][str(n)]
            independent[name][str(n)] = actual
            compare(f'{name}/{n}/irr', actual['irr'],expected['irr'],1e-12)
            for key,value in actual['entries'].items():
                compare(f'{name}/{n}/entry/{key}',value,expected['entry_values_rupees'][key])
            for t,(row,target) in enumerate(zip(actual['years'],expected['years']),1):
                for key,value in row.items():
                    compare(f'{name}/{n}/year{t}/{key}',value,target[key])
            for key,target in [('terminal_cash','next_year_owner_cash_before_bank_interest_cr'),('enterprise','enterprise_value_cr'),('equity_value','equity_value_cr'),('surplus','excess_cash_credited_once_cr'),('noncore_recovery','noncore_assets_recovery_cr')]:
                compare(f'{name}/{n}/{key}',actual[key],expected['terminal'][target])
            for t,(value,target) in enumerate(zip(actual['flows'],expected['per_share_cashflows_rupees'])):
                compare(f'{name}/{n}/cashflow{t}',value,target)
    for v in published['sensitivities']:
        parameters = deepcopy(inputs['scenarios']['base'])
        parameters.update(v['change'])
        for n,label in [(5,'five_year_irr'),(10,'ten_year_irr')]:
            actual = rebuild(facts,parameters,n)
            compare(v['variant']+'/'+label,actual['irr'],v[label],1e-12)
            if n==10:
                compare(v['variant']+'/entry10',actual['entries']['10%'],v['ten_year_10pct_entry'])
    for v in published['terminal_multiple_sensitivity']:
        parameters = deepcopy(inputs['scenarios']['base'])
        parameters['terminal_funded_cash_multiple'] = v['multiple']
        for n,label in [(5,'five_year_irr'),(10,'ten_year_irr')]:
            actual = rebuild(facts,parameters,n)
            compare(f'multiple{v["multiple"]}/{n}',actual['irr'],v[label],1e-12)
    for v in published.get('hull_cost_life_sensitivity', []):
        parameters = deepcopy(inputs['scenarios']['base'])
        factor = v['replacement_cost_factor_of_newbuild_dwt_benchmark']
        life = v['terminal_life_years']
        parameters.update(hull_schedule_cost_factor=factor,terminal_hull_replacement_cost_factor=factor,terminal_hull_life_years=life)
        for n,label in [(5,'five_year_irr'),(10,'ten_year_irr')]:
            actual = rebuild(facts,parameters,n)
            compare(f'hull{factor}/life{life}/{n}',actual['irr'],v[label],1e-12)
            if n==10:
                compare(f'hull{factor}/life{life}/entry10',actual['entries']['10%'],v['ten_year_10pct_entry'])
    for v in published.get('combined_alternatives', []):
        parameters = deepcopy(inputs['scenarios']['base'])
        parameters.update(v['change'])
        for n,label in [(5,'five_year_irr'),(10,'ten_year_irr')]:
            actual = rebuild(facts,parameters,n)
            compare(v['variant']+'/'+label,actual['irr'],v[label],1e-12)
            if n==10:
                compare(v['variant']+'/entry10',actual['entries']['10%'],v['ten_year_10pct_entry'])
    if 'separate_unrestrained_renewal_stress' in published:
        for n in (5,10):
            actual = rebuild(facts,inputs['separate_unrestrained_renewal_stress'],n)
            expected = published['separate_unrestrained_renewal_stress']['results'][str(n)]
            compare(f'unrestrained/{n}/irr',actual['irr'],expected['irr'],1e-12)
            for key,value in actual['entries'].items():
                compare(f'unrestrained/{n}/entry/{key}',value,expected['entry_values_rupees'][key])
            for t,(row,target) in enumerate(zip(actual['years'],expected['years']),1):
                for key,value in row.items():
                    compare(f'unrestrained/{n}/year{t}/{key}',value,target[key])
    for v in published['reverse_valuation']:
        n, rate = v['horizon_years'], v['hurdle']
        data = independent['base'][str(n)]
        p = inputs['scenarios']['base']
        rows = data['years']
        dividend_pv = independent_pv([row['dividend_per_share_rupees'] for row in rows],rate,0)
        required_share_exit = (facts['price_rupees']*(1+p['entry_cost_rate'])-dividend_pv)*(1+rate)**n/(1-p['exit_cost_rate'])
        required_equity = required_share_exit*rows[-1]['ending_shares']/1e7
        required_enterprise = required_equity-data['surplus']-data['noncore_recovery']+rows[-1]['end_bank_debt_cr']
        compare(f'reverse/{n}/{rate}/multiple',required_enterprise/data['terminal_cash'],v['required_terminal_multiple'])
        compare(f'reverse/{n}/{rate}/cash',required_enterprise/p['terminal_funded_cash_multiple'],v['required_terminal_funded_cash_cr_at_base_multiple'])
    for v in published.get('pe_market_pricing_diagnostic', []):
        name,n = v['scenario'],v['horizon_years']
        data = independent[name][str(n)]
        p = inputs['scenarios'][name]
        rows = data['years']
        equity = max(rows[-1]['owner_pat_proxy_cr'],0)*v['pe']
        asset_credit = 0
        if v['convention']=='core_owner_pe_plus_excess_cash_and_noncore':
            asset_credit = data['surplus']+data['noncore_recovery']
            equity += asset_credit
        dividends = [row['dividend_per_share_rupees'] for row in rows]
        dividends[-1] += equity/(rows[-1]['ending_shares']/1e7)*(1-p['exit_cost_rate'])
        flows = [-facts['price_rupees']*(1+p['entry_cost_rate'])]+dividends
        label = f'pe/{name}/{n}/{v["pe"]}/{v["convention"]}'
        compare(label+'/irr',independent_irr(flows),v['irr'],1e-12)
        compare(label+'/entry10',independent_pv(dividends,.10,p['entry_cost_rate']),v['ten_percent_entry_value'])
        compare(label+'/equity',equity,v['exit_equity_cr'])
        compare(label+'/asset_credit',asset_credit,v['additional_asset_credit_cr'])
        compare(label+'/debt_subtraction',0,v['additional_debt_deduction_cr'])
    receipt = dict(status='PASS' if not errors else 'FAIL',method=__doc__,
                   input_sha256=hashlib.sha256((PACKET/'tci_inputs.json').read_bytes()).hexdigest(),
                   model_sha256=hashlib.sha256((PACKET/'tci_model.py').read_bytes()).hexdigest(),
                   output_sha256=hashlib.sha256((PACKET/'tci_results.json').read_bytes()).hexdigest(),
                   comparisons=len(comparisons),errors=errors,
                   maximum_absolute_difference=max(c['absolute_difference'] for c in comparisons),
                   largest_difference=max(comparisons,key=lambda c:c['absolute_difference']),
                   scenarios={name:{n:dict(irr=v['irr'],entry_values=v['entries']) for n,v in horizons.items()} for name,horizons in independent.items()})
    (HERE/'independent_recomputation.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (HERE/'independent_cash_paths.json').write_text(json.dumps(independent,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))
    if errors:
        raise SystemExit(1)


if __name__=='__main__':
    main()
