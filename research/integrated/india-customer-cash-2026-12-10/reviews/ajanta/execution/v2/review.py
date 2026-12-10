#!/usr/bin/env python3
"""Independent Ajanta arithmetic review. Never imports or executes author code.

Decimal cash balances and direct discounted investor receipts are reconstructed
from the author's dated input facts and stated policy assumptions. Copied author
results are used only after the independent paths have been calculated.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import platform
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
D = Decimal
ZERO = D(0)
ONE = D(1)


def load(path):
    return json.loads(path.read_text(), parse_float=D)


def to_json(value):
    if isinstance(value, D):
        return float(value)
    raise TypeError(type(value).__name__)


def digest(path):
    payload = path.read_bytes()
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def return_rate(receipts):
    low, high = D('-0.9999'), D(1)

    def present_value(rate):
        return sum(amount / (ONE + rate) ** t for t, amount in enumerate(receipts))

    while present_value(high) > 0:
        high = high * 2 + 1
    for _ in range(140):
        middle = (low + high) / 2
        if present_value(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def base_bridge(f):
    names = ['revenue', 'owner_pat', 'cfo_after_tax', 'cash_capex',
             'nonlease_interest_paid', 'lease_cash_paid', 'equity_sbc_addback']
    trailing = {k: f['fy26'][k] + f['h1_fy27'][k] - f['h1_fy26'][k] for k in names}
    histories = {}
    for name in ['fy26', 'h1_fy27', 'h1_fy26']:
        source = f[name]
        histories[name] = source['pbt'] + source['finance_cost'] + source['depreciation'] + source['fx_loss_in_operating_expenses'] - source['other_income']
        cash = source['cfo_after_tax'] - sum(source[k] for k in ['cash_capex', 'nonlease_interest_paid', 'lease_cash_paid'])
        histories[name + '_selected_cash_before_equity_sbc'] = cash
        histories[name + '_selected_cash_after_equity_sbc'] = cash - source['equity_sbc_addback']
    trailing['adjusted_operating_ebitda'] = histories['fy26'] + histories['h1_fy27'] - histories['h1_fy26']
    cash = trailing['cfo_after_tax'] - sum(trailing[k] for k in ['cash_capex', 'nonlease_interest_paid', 'lease_cash_paid'])
    histories['ttm_selected_cash_before_equity_sbc'] = cash
    histories['ttm_selected_cash_after_equity_sbc'] = cash - trailing['equity_sbc_addback']
    product = f['fy26_product_revenue']
    region = {'india': product['india'], 'asia': f['fy26_asia_rounded_presentation'],
              'africa': product['emerging_markets'] - f['fy26_asia_rounded_presentation'],
              'us': product['us'], 'institution': product['institution']}
    for name in region:
        region[name] += f['h1_fy27_region_rounded'][name] - f['h1_fy26_region_rounded'][name]
    region['other'] = trailing['revenue'] - sum(region.values())
    b = f['sep26_balance']
    capital = b['trade_receivables'] + b['inventories'] + b['other_current_assets'] - b['trade_payables'] - b['other_current_liabilities']
    claims = b['current_tax_liability'] + b['noncurrent_other_financial_liability'] + f['mar26_capital_creditors_proxy'] + f['mar26_book_overdraft_proxy']
    return {'ttm': trailing, 'historical_cash_and_ebitda': histories,
            'regions': region, 'opening_nwc': capital, 'opening_claims': claims,
            'gross_liquid_assets': b['cash_equivalents'] + b['current_investments']}


def simulate(inputs, scenario, label, overrides=None):
    f = inputs['facts']
    rules = copy.deepcopy(inputs['assumptions'])
    rules.update(overrides or {})
    bridge = base_bridge(f)
    shares = (D(f['issued_shares_sep26']) + D(rules['shares_current_option_allowance'])) / D(10_000_000)
    balances = {'cash': bridge['gross_liquid_assets'] - rules['opening_ringfenced_cash'],
                'debt': f['sep26_balance']['bank_debt'], 'nwc': bridge['opening_nwc']}
    sales = bridge['regions'].copy()
    opening_reserve = max(rules['minimum_operating_cash'], rules['operating_cash_revenue_fraction'] * sum(sales.values()))
    opening_excess = max(ZERO, balances['cash'] - opening_reserve - bridge['opening_claims'])
    ev = rules['starting_price_inr'] * shares + balances['debt'] - opening_excess
    multiple = ev / (bridge['ttm']['adjusted_operating_ebitda'] - rules['forecast_cash_rent_year1'])
    rows = []
    for t in range(1, 11):
        new_sales = {k: sales[k] * (ONE + scenario['growth'][k][t - 1]) for k in sales}
        positive_growth = sum(max(ZERO, new_sales[k] - sales[k]) for k in sales)
        total = sum(new_sales.values())
        rent = rules['forecast_cash_rent_year1'] * (ONE + rules['rent_growth']) ** (t - 1)
        margin = scenario['ebitda_margin'][t - 1]
        cash_ebitda = total * margin - rent
        depreciation = total * rules['nonlease_depreciation_fraction_revenue']
        interest = balances['debt'] * rules['bank_debt_rate']
        tax = max(ZERO, cash_ebitda - depreciation - interest) * rules['tax_rate']
        maintenance = total * scenario['maintenance_capex_fraction']
        expansion = positive_growth / scenario['growth_capital_turnover']
        capex = max(maintenance + expansion, scenario['strategic_capex_floors'][t - 1])
        new_nwc = total * scenario['nwc_ratio'][t - 1]
        delta_nwc = new_nwc - balances['nwc']
        old_claims = bridge['opening_claims'] if t == 1 else ZERO
        extra_claims = D(scenario.get('additional_claims', {}).get(str(t), 0))
        principal = balances['debt'] if t == 1 and rules['bank_debt_repaid_year1'] else ZERO
        cash_before = balances['cash'] + cash_ebitda - interest - tax - delta_nwc - capex - old_claims - extra_claims - principal
        reserve = max(rules['minimum_operating_cash'], total * rules['operating_cash_revenue_fraction'])
        distribution = max(ZERO, cash_before - reserve)
        shortfall = max(ZERO, reserve - cash_before)
        closing_cash = cash_before - distribution
        row = {'case': label, 'year': t, 'revenue': total,
               **{k + '_revenue': v for k, v in new_sales.items()},
               'gross_growing_revenue': positive_growth, 'ebitda_margin': margin,
               'ebitda': total * margin, 'cash_rent': rent, 'after_lease_ebitda': cash_ebitda,
               'nonlease_depreciation': depreciation, 'interest': interest, 'tax': tax,
               'maintenance_capex': maintenance, 'growth_capex_need': expansion,
               'strategic_capex_floor': scenario['strategic_capex_floors'][t - 1],
               'total_capex': capex, 'nwc_ratio': scenario['nwc_ratio'][t - 1],
               'nwc': new_nwc, 'incremental_nwc': delta_nwc,
               'opening_claims_paid': old_claims, 'additional_claims_paid': extra_claims,
               'principal_paid': principal, 'opening_cash': balances['cash'],
               'cash_before_distribution': cash_before, 'reserve': reserve,
               'distribution': distribution, 'distribution_per_share': distribution / shares,
               'closing_cash': closing_cash, 'closing_debt': balances['debt'] - principal,
               'shares_crore': shares, 'funding_gap': shortfall, 'funded': shortfall < D('1e-8')}
        rows.append(row)
        if not row['funded']:
            break
        balances = {'cash': closing_cash, 'debt': row['closing_debt'], 'nwc': new_nwc}
        sales = new_sales
    horizons = {}
    for n in [5, 10]:
        if len(rows) < n or not rows[n - 1]['funded']:
            horizons[str(n)] = {'funded': False, 'irr_primary': None,
                                'irr_retained_current_operating_multiple': None}
            continue
        r = rows[n - 1]
        next_sales = r['revenue'] * (ONE + rules['terminal_growth'])
        next_rent = r['cash_rent'] * (ONE + rules['rent_growth'])
        next_ebitda = next_sales * r['ebitda_margin'] - next_rent
        next_da = next_sales * rules['nonlease_depreciation_fraction_revenue']
        next_tax = max(ZERO, next_ebitda - next_da) * rules['tax_rate']
        next_capex = next_sales * scenario['maintenance_capex_fraction'] + (next_sales - r['revenue']) / scenario['growth_capital_turnover']
        next_nwc = next_sales * r['nwc_ratio'] - r['nwc']
        next_reserve = max(rules['minimum_operating_cash'], next_sales * rules['operating_cash_revenue_fraction'])
        reserve_change = max(ZERO, next_reserve - r['reserve'])
        continuing_cash = next_ebitda - next_tax - next_capex - next_nwc - reserve_change
        dividends = [x['distribution_per_share'] for x in rows[:n]]
        initial = -rules['starting_price_inr'] * (ONE + rules['entry_cost_fraction'])
        terminal_adjustment = -r['closing_debt'] + rules['terminal_noncurrent_investment_value']
        grid = {}
        cashflows = {}
        for factor in rules['terminal_cash_multiple_grid']:
            sale_equity = max(ZERO, continuing_cash * factor + terminal_adjustment)
            receipts = [initial] + dividends[:]
            receipts[-1] += sale_equity / shares * (ONE - rules['exit_cost_fraction'])
            key = str(int(factor))
            grid[key] = return_rate(receipts)
            cashflows[key] = receipts
        primary = cashflows[str(int(rules['primary_terminal_cash_multiple']))]
        operating = [initial] + dividends[:]
        operating[-1] += max(ZERO, next_ebitda * multiple + terminal_adjustment) / shares * (ONE - rules['exit_cost_fraction'])
        entries = {}
        required_cash_multiples = {}
        required_operating_multiples = {}
        for hurdle in [D('.08'), D('.10'), D('.12'), D('.15')]:
            entries[str(float(hurdle))] = sum(primary[t] / (ONE + hurdle) ** t for t in range(1, n + 1)) / (ONE + rules['entry_cost_fraction'])
            compounded_dividends = sum(dividends[t - 1] * (ONE + hurdle) ** (n - t) for t in range(1, n + 1))
            needed_sale_receipt = -initial * (ONE + hurdle) ** n - compounded_dividends
            needed_equity = needed_sale_receipt * shares / (ONE - rules['exit_cost_fraction'])
            required_cash_multiples[str(float(hurdle))] = (needed_equity - terminal_adjustment) / continuing_cash
            required_operating_multiples[str(float(hurdle))] = (needed_equity - terminal_adjustment) / next_ebitda
        horizons[str(n)] = {'funded': True, 'irr_primary': grid[str(int(rules['primary_terminal_cash_multiple']))],
                            'irr_retained_current_operating_multiple': return_rate(operating),
                            'terminal_cash_multiple_grid': grid, 'illustrative_entry_prices': entries,
                            'terminal': {'revenue': next_sales, 'after_lease_ebitda': next_ebitda,
                                         'nonlease_da': next_da, 'tax': next_tax, 'capex': next_capex,
                                         'incremental_nwc': next_nwc, 'incremental_operating_reserve': reserve_change,
                                         'cash_after_continuing_growth': continuing_cash, 'growth': rules['terminal_growth']},
                            'primary_cashflows_per_share': primary, 'alternative_cashflows_per_share': operating,
                            'cumulative_distributions': sum(x['distribution'] for x in rows[:n]),
                            'cumulative_capex': sum(x['total_capex'] for x in rows[:n]),
                            'cumulative_growth_nwc': sum(x['incremental_nwc'] for x in rows[:n]),
                            'required_terminal_cash_multiple_for_hurdle': required_cash_multiples,
                            'required_terminal_operating_multiple_for_hurdle': required_operating_multiples}
    return {'annual': rows, 'horizons': horizons, 'shares_crore': shares,
            'current_analytical_enterprise_value': ev,
            'current_analytical_after_lease_ebitda_multiple': multiple}


def author_variants(inputs, actual_results):
    """Reconstruct published named interventions without reading their outputs."""
    w = inputs['scenarios']['working']
    variants = {}
    for name in actual_results['sensitivities']:
        sc, override = copy.deepcopy(w), {}
        if name == 'tax_payment_300':
            sc['additional_claims'] = {'1': D(250)}
        elif name == 'lower_investment_condition':
            sc['strategic_capex_floors'] = [D(250)] * 3 + [ZERO] * 7
            sc['growth_capital_turnover'] = D(4)
        elif name == 'higher_investment_condition':
            sc['strategic_capex_floors'] = [D(600), D(550), D(500)] + [ZERO] * 7
            sc['maintenance_capex_fraction'] = D('.03')
            sc['growth_capital_turnover'] = D(2)
        elif name == 'stronger_branded_growth':
            for region in ['india', 'asia', 'africa']:
                sc['growth'][region] = [g + D('.03') if i < 5 else g for i, g in enumerate(sc['growth'][region])]
        elif name == 'no_us_reset':
            sc['growth']['us'][0] = ZERO
        elif name == 'lower_current_share_claim':
            override['shares_current_option_allowance'] = 850
        elif name == 'higher_current_share_claim':
            override['shares_current_option_allowance'] = 799376
        elif name == 'lower_working_capital_condition':
            sc['nwc_ratio'] = [D('.35')] * 10
        elif name == 'joint_operating_and_claims_shock':
            sc = copy.deepcopy(inputs['scenarios']['adverse'])
            sc['growth']['us'][0] = D('-.50')
            sc['strategic_capex_floors'] = [D(900), D(600), D(500)] + [ZERO] * 7
            sc['nwc_ratio'] = [D('.46')] * 10
            sc['additional_claims'] = {'1': D(450)}
        elif name in ['inherited_hedge_settlement', 'inherited_hedge_liability_settlement', 'dated_hedge_settlement_proxy', 'inherited_hedge_claim_stress']:
            sc['additional_claims'] = {'1': D('90.92')}
        else:
            raise ValueError('Unmapped author intervention: ' + name)
        variants[name] = (sc, override)
    return variants


def compare_tree(expected, found, prefix, counters):
    """Only shared independently reconstructed fields are compared."""
    if isinstance(expected, dict):
        for key in expected.keys() & found.keys():
            compare_tree(expected[key], found[key], prefix + '/' + key, counters)
    elif isinstance(expected, list):
        if len(expected) != len(found):
            counters['mismatches'].append({'field': prefix, 'independent_length': len(expected), 'author_length': len(found)})
        for i, (left, right) in enumerate(zip(expected, found)):
            compare_tree(left, right, prefix + '/' + str(i), counters)
    elif isinstance(expected, (D, float, int)) and not isinstance(expected, bool):
        difference = abs(D(str(expected)) - D(str(found)))
        tolerance = D('1e-10') if 'irr' in prefix else D('0.000001')
        counters['numeric_comparisons'] += 1
        counters['maximum_absolute_difference'] = max(counters['maximum_absolute_difference'], difference)
        if difference > tolerance:
            counters['mismatches'].append({'field': prefix, 'independent': expected, 'author': found, 'difference': difference})
    elif expected != found:
        counters['mismatches'].append({'field': prefix, 'independent': expected, 'author': found})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--author-snapshot', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    assert platform.python_version() == '3.12.14'
    data = load(args.author_snapshot / 'inputs.json')
    author = load(args.author_snapshot / 'results.json')
    core = {name: simulate(data, sc, name) for name, sc in data['scenarios'].items()}
    variants = {name: simulate(data, sc, name, override) for name, (sc, override) in author_variants(data, author).items()}
    extra = {}
    for label, payment in [('dated_march_hedge_full_cash', D('90.92')),
                           ('gross_residual_financial_liabilities', D('366.54'))]:
        sc = copy.deepcopy(data['scenarios']['working'])
        sc['additional_claims'] = {'1': payment}
        extra[label] = simulate(data, sc, label)
    sc = copy.deepcopy(data['scenarios']['working'])
    sc['strategic_capex_floors'][0] = data['facts']['guidance_fy27_claims']['capex_total'] - data['facts']['h1_fy27']['cash_capex']
    extra['lower_first_year_floor_remaining_fiscal_budget'] = simulate(data, sc, 'lower_first_year_floor_remaining_fiscal_budget')
    sc = copy.deepcopy(data['scenarios']['working'])
    sc['strategic_capex_floors'][0] = D('340.97')
    extra['first_year_floor_timing_bridge_340_97'] = simulate(data, sc, 'first_year_floor_timing_bridge_340_97')
    checks = {'numeric_comparisons': 0, 'maximum_absolute_difference': ZERO, 'mismatches': []}
    bridge = base_bridge(data['facts'])
    compare_tree(bridge, author['bridge'], 'bridge', checks)
    compare_tree(core, author['core'], 'core', checks)
    compare_tree(variants, author['sensitivities'], 'sensitivities', checks)
    output = {'review_version': 2, 'author_version_reviewed': data['version'],
              'runtime': platform.python_version(), 'independent_market_evidence': 0,
              'method': 'Decimal cash reconstruction and direct discounted investor receipts. Author inputs and published variant names used. Author code neither imported nor executed.',
              'source_files': {name: digest(args.author_snapshot / name) for name in ['inputs.json', 'results.json']},
              'bridge': bridge, 'comparison': checks, 'core': core, 'author_sensitivity_rebuilds': variants,
              'additional_review_bounds': extra,
              'bounds_interpretation': {
                  'dated_march_hedge_full_cash': 'Extra90.92cr in year1. Full March hedge liability proxy. No offset or tax shield. Not the disclosed September obligation.',
                  'gross_residual_financial_liabilities': 'Extra425.49−53.21−5.74=366.54cr in year1. Gross bound includes rolling refunds and wages and deliberately ignores offsets. Not a forecast or identified cash obligation.',
                  'lower_first_year_floor_remaining_fiscal_budget': 'First-year floor140.97cr equals400 less already spent259.03. Retains endogenous annual maintenance and positive regional growth capex. Lower-bound timing test, not a December forward budget.',
                  'first_year_floor_timing_bridge_340_97': 'First-year floor340.97cr equals fiscal remaining140.97 plus assumed200 for the next six months. Illustrative timing only. All later assumptions unchanged.'}}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / 'review-results.json').write_text(json.dumps(output, indent=2, default=to_json) + '\n')
    all_cases = [('core', core), ('author_sensitivity', variants), ('review_bound', extra)]
    annual = []
    for family, cases in all_cases:
        for case in cases.values():
            annual.extend({'family': family, **r} for r in case['annual'])
    with (args.output_dir / 'review-annual.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(annual[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(annual)
    print(json.dumps({'author_version': data['version'], 'comparison': checks,
                      'core_rows': sum(len(x['annual']) for x in core.values()),
                      'author_sensitivity_rows': sum(len(x['annual']) for x in variants.values()),
                      'additional_review_rows': sum(len(x['annual']) for x in extra.values()),
                      'core_returns': {k: {h: {'primary': v['irr_primary'], 'retained_multiple': v['irr_retained_current_operating_multiple']} for h, v in s['horizons'].items()} for k, s in core.items()},
                      'review_bound_returns': {k: {h: v['irr_primary'] for h, v in s['horizons'].items()} for k, s in extra.items()}}, indent=2, default=to_json))


if __name__ == '__main__':
    main()
