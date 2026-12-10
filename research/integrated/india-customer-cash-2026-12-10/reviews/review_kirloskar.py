"""Independently reconstruct Kirloskar's annual ledger and exit arithmetic.

Uses Decimal arithmetic and never imports the author's calculator. The final
reserve-value comparison is a dependent valuation sensitivity, not a new forecast.
"""
import argparse
from copy import deepcopy
from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import sys

getcontext().prec = 42
D = Decimal
ZERO, ONE = D(0), D(1)


def load(path):
    return json.loads(path.read_text(), parse_float=D, parse_int=D)


def irr(flows):
    low, high = D('-0.99'), D('4')
    for _ in range(190):
        midpoint = (low + high) / 2
        value = sum(c / (ONE + midpoint) ** t for t, c in enumerate(flows))
        if value > 0:
            low = midpoint
        else:
            high = midpoint
    return (low + high) / 2


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-dir', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if sys.version_info[:3] != (3, 12, 14):
        raise RuntimeError('Use CPython 3.12.14')
    x = load(args.case_dir/'inputs.json')
    published = load(args.case_dir/'results.json')
    facts = x['reported']
    comparisons = []

    def compare(label, value, actual):
        difference = abs(value - actual)
        if difference > D('0.000001'):
            raise AssertionError(f'{label}: {value} != {actual}')
        comparisons.append(difference)

    ttm = {key: facts['fy26_'+key] + facts['h1fy27_'+key] - facts['h1fy26_'+key]
           for key in ('revenue', 'parent_pat', 'cfo', 'capex_cash', 'finance_cash', 'lease_cash', 'sbc')}
    ttm['operating_ebitda'] = (
        facts['fy26_pbt'] + facts['fy26_labour_code_exceptional_expense']
        - facts['fy26_other_income'] + facts['fy26_finance_cost'] + facts['fy26_depreciation']
        + facts['h1fy27_pre_exceptional_pbt'] - facts['h1fy27_other_income']
        + facts['h1fy27_finance_cost'] + facts['h1fy27_depreciation']
        - facts['h1fy26_pre_exceptional_pbt'] + facts['h1fy26_other_income']
        - facts['h1fy26_finance_cost'] - facts['h1fy26_depreciation'])
    ttm['opening_nwc'] = (facts['sept_inventory'] + facts['sept_current_receivables']
        + facts['sept_noncurrent_receivables'] + facts['sept_other_current_assets']
        - facts['sept_trade_payables'] - facts['sept_other_current_liabilities'])
    for key, value in ttm.items():
        compare('historical/'+key, value, published['historical'][key])

    cases = [(key, spec, {}, published['core'][key]) for key, spec in x['scenarios'].items()]
    tweaks = {
        'zero_opening_cash_haircut': {'opening_cash_haircut': ZERO},
        'no_noncurrent_equity_value': {'noncurrent_equity_realization_fraction': ZERO},
        'full_noncurrent_equity_value': {'noncurrent_equity_realization_fraction': ONE},
        'issued_shares_only': {'additional_old_option_claim_shares': ZERO},
        'additional_annual_025pct_dilution': {'future_dilution_rate': D('.0025')},
        'no_additional_labour_cash': {'finite_labour_cash_year1': ZERO},
    }
    for key, change in tweaks.items():
        cases.append((key, x['scenarios']['working'], change, published['sensitivities'][key]))
    for key in ('full_320_remaining', 'growth_capital_productivity_3', 'collection_and_inventory_stress'):
        spec = deepcopy(x['scenarios']['working'])
        if key == 'full_320_remaining':
            spec['project_tranches'] = list(map(D, (80,140,100,0,0,0,0,0,0,0,0)))
        elif key == 'growth_capital_productivity_3':
            spec['growth_capital_productivity'] = D(3)
        else:
            spec['nwc_to_revenue'] = list(map(D, ('.25','.25','.24','.23','.22','.22','.22','.22','.22','.22')))
        cases.append((key, spec, {}, published['sensitivities'][key]))

    decisions, reserve_comparison = [], {}
    for name, spec, changes, author in cases:
        a = {**x['assumptions'], **changes}
        cash = facts['sept_cash'] + facts['sept_current_investments'] - a['opening_cash_haircut']
        noncore = facts['sept_noncurrent_equity_investments'] * a['noncurrent_equity_realization_fraction']
        share = facts['issued_shares_oct27'] + a['additional_old_option_claim_shares']
        entry_ev = x['price']['close'] * share / D('1e7') + facts['sept_debt'] - cash - noncore
        retained_multiple = entry_ev / ttm['operating_ebitda']
        compare(name+'/entry_multiple', retained_multiple, author['historical']['current_analytical_ev_ebitda'])
        revenue, nwc, debt = ttm['revenue'], ttm['opening_nwc'], facts['sept_debt']
        rows = []
        for i in range(10):
            previous_revenue, previous_nwc, previous_cash, previous_debt = revenue, nwc, cash, debt
            revenue *= ONE + spec['growth'][i]
            share *= ONE + a['future_dilution_rate']
            operating = revenue * spec['ebitda_margin'][i]
            depreciation = revenue * a['tax_depreciation_to_revenue']
            lease = a['base_capitalized_lease_cash'] * revenue / ttm['revenue']
            maintenance = revenue * spec['maintenance_to_revenue']
            growth_investment = max(ZERO, revenue-previous_revenue) / spec['growth_capital_productivity']
            capex = maintenance + max(growth_investment, spec['project_tranches'][i])
            nwc = revenue * spec['nwc_to_revenue'][i]
            labour = a['finite_labour_cash_year1'] if i == 0 else ZERO
            reserve = max(a['liquidity_floor_crore'], revenue*a['liquidity_to_revenue'])
            required = reserve + spec['project_tranches'][i+1]
            # Closed-form debt draw, with positive taxable income on these paths.
            interest_before_draw = previous_debt * a['cash_credit_rate']
            tax_before_draw = max(ZERO, operating-depreciation-lease-interest_before_draw)*a['tax_rate']
            minority_before_draw = max(ZERO, operating-tax_before_draw-lease-interest_before_draw)*a['minority_cash_fraction']
            cash_before_draw = previous_cash + operating-tax_before_draw-lease-interest_before_draw-capex-(nwc-previous_nwc)-labour-minority_before_draw
            cash_drag = a['cash_credit_rate']/2*(ONE-a['tax_rate'])*(ONE-a['minority_cash_fraction'])
            draw = min(max(ZERO, a['cash_credit_limit']-previous_debt), max(ZERO, required-cash_before_draw)/(ONE-cash_drag))
            interest = (previous_debt+draw/2)*a['cash_credit_rate']
            tax = max(ZERO, operating-depreciation-lease-interest)*a['tax_rate']
            minority = max(ZERO, operating-tax-lease-interest)*a['minority_cash_fraction']
            generated = operating-tax-lease-interest-capex-(nwc-previous_nwc)-labour-minority
            debt = previous_debt+draw
            cash = previous_cash+generated+draw
            repayment = min(debt,max(ZERO,cash-required))
            debt -= repayment
            cash -= repayment
            gap = max(ZERO,required-cash)
            distribution = max(ZERO,cash-required) if debt < D('1e-9') else ZERO
            cash -= distribution
            row = dict(revenue=revenue, operating_ebitda=operating, tax_depreciation=depreciation,
                cash_tax=tax, capitalized_lease_cash=lease, interest=interest, minority_cash_claim=minority,
                maintenance_capex=maintenance, ordinary_growth_capex=growth_investment,
                project_tranche=spec['project_tranches'][i], capex=capex,
                opening_nwc=previous_nwc, closing_nwc=nwc, change_nwc=nwc-previous_nwc,
                finite_labour_cash=labour, owner_cash_before_financing=generated,
                opening_cash=previous_cash, opening_debt=previous_debt, debt_draw=draw,
                debt_repayment=repayment, operating_reserve=reserve,
                next_project_reserve=spec['project_tranches'][i+1], cash_required=required,
                closing_cash=cash, closing_debt=debt, funding_gap=gap, distribution=distribution,
                shares=share, distribution_per_share=distribution*D('1e7')/share)
            for key,value in row.items():
                compare(f'{name}/year{i+1}/{key}', value, author['annual'][i][key])
            rows.append(row)
        for horizon in (5,10):
            end = rows[horizon-1]
            next_revenue = end['revenue']*(ONE+a['terminal_growth'])
            next_profit = next_revenue*spec['ebitda_margin'][horizon-1]
            next_lease = a['base_capitalized_lease_cash']*next_revenue/ttm['revenue']
            next_tax = max(ZERO,next_profit-next_revenue*a['tax_depreciation_to_revenue']-next_lease)*a['tax_rate']
            next_minority = max(ZERO,next_profit-next_tax-next_lease)*a['minority_cash_fraction']
            increase = next_revenue-end['revenue']
            next_cash = (next_profit-next_lease-next_tax-next_minority
                -next_revenue*spec['maintenance_to_revenue']
                -increase/spec['growth_capital_productivity']
                -increase*spec['nwc_to_revenue'][horizon-1]
                -(max(a['liquidity_floor_crore'],next_revenue*a['liquidity_to_revenue'])-end['operating_reserve']))
            output = author['horizons'][str(horizon)]
            compare(f'{name}/{horizon}/terminal_cash',next_cash,output['terminal_next_funded_cash'])
            values = {'cash_'+str(int(m)): m*next_cash for m in a['terminal_cash_multiples']}
            values['retain_current_ev_ebitda'] = retained_multiple*end['operating_ebitda']
            for label,value in values.items():
                equity = value + end['closing_cash']+noncore-end['closing_debt']-a['minority_opening_value_claim']
                terminal = equity*D('1e7')/end['shares']*(ONE-a['exit_cost'])
                flows = [-x['price']['close']*(ONE+a['entry_cost'])]+[r['distribution_per_share'] for r in rows[:horizon]]
                flows[-1] += terminal
                reproduced = irr(flows)
                target = output['variants'][label]
                compare(f'{name}/{horizon}/{label}/irr',reproduced,target['irr'])
                compare(f'{name}/{horizon}/{label}/equity',equity,target['terminal_equity_value'])
                for t,(got,expected) in enumerate(zip(flows,target['receipts_per_share'],strict=True)):
                    compare(f'{name}/{horizon}/{label}/flow{t}',got,expected)
                for rate in a['illustrative_discount_rates']:
                    price = sum(flows[t]/(ONE+rate)**t for t in range(1,horizon+1))/(ONE+a['entry_cost'])
                    compare(f'{name}/{horizon}/{label}/price{rate}',price,target['illustrative_entry_prices'][str(float(rate))])
                if name == 'working' and label == 'cash_20':
                    reduced_flows = list(flows)
                    reduced_flows[-1] -= end['operating_reserve']*D('1e7')/end['shares']*(ONE-a['exit_cost'])
                    reserve_comparison[str(horizon)] = dict(
                        author_adds_all_terminal_cash_at_par=float(reproduced),
                        required_operating_cash_not_separately_added=float(irr(reduced_flows)),
                        operating_reserve_crore=float(end['operating_reserve']),
                        interpretation='Cash added at exit is a valuation convention. If this reserve is necessary to sustain the capitalized operation, exclude it from separately distributable assets. No actual cash is destroyed.')
            decisions.append(dict(case=name,horizon=horizon,max_funding_gap=float(max(r['funding_gap'] for r in rows[:horizon]))))
    result = dict(status='PASS_WITH_ECONOMIC_LIMITS',python=sys.version.split()[0],
        author_inputs_sha256=digest(args.case_dir/'inputs.json'),
        author_results_sha256=digest(args.case_dir/'results.json'),
        reviewer_code_sha256=digest(Path(__file__)),
        independent_implementation='Decimal ledger, closed-form debt draw, independent present-value root solver. No author import.',
        core_annual_rows=40, author_sensitivity_annual_rows=90,
        numeric_comparisons=len(comparisons), maximum_absolute_difference=float(max(comparisons)),
        terminal_reserve_valuation_comparison=reserve_comparison, horizon_funding_checks=decisions,
        independent_market_trials_added=0, independent_validation_evidence_added=0,
        limits='Arithmetic reconstruction uses shared facts and assumptions. Source and economic review are separate. Terminal-reserve comparison changes only exit valuation, not operating cash or funding.')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'horizon_funding_checks'},indent=2))


if __name__ == '__main__':
    main()
