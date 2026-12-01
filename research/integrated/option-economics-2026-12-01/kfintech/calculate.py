#!/usr/bin/env python3
"""Bounded KFin option economics, with funded Ascent payments and cash conservation."""
from pathlib import Path
import copy
import csv
import io
import json

ROOT = Path(__file__).resolve().parent


def npv(rate, flows):
    return sum(value / (1 + rate) ** year for year, value in enumerate(flows))


def irr(flows):
    if not any(value > 0 for value in flows[1:]):
        return -1.0
    lo, hi = -0.999, 10.0
    assert npv(lo, flows) > 0 and npv(hi, flows) < 0
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid, flows) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def simulate(a, scenario_name, payment_increment=0.0, buffer_ratio=None):
    s = a['scenarios'][scenario_name]
    c = a['common']
    l = a['starting_liquidity']
    shares = a['issued_shares_crore']
    cash = l['cash'] + l['other_bank'] + l['current_investments']
    option_cash_reserve = l['existing_option_count_at_march_2026'] * l['option_reserve_reference_price'] / 10000000
    cash -= l['restriction_and_claim_allowance_assumption'] + option_cash_reserve
    initial_cash = cash
    revenue = copy.deepcopy(a['starting_annualized_revenue'])
    prior_revenue = sum(revenue.values())
    payments = {year: (s['remaining_ascent_payments_nominal'] + payment_increment) * weight
                for year, weight in zip(c['payment_years'], c['payment_weights'])}
    rows = []
    failed = None
    buffer_ratio = c['buffer_revenue_ratio'] if buffer_ratio is None else buffer_ratio
    prior_buffer = prior_revenue * buffer_ratio
    for year in range(1, 11):
        growth = s['growth_first_five'] if year <= 5 else s['growth_next_five']
        revenue = {key: value * (1 + growth[key]) for key, value in revenue.items()}
        total = sum(revenue.values())
        ebitda = (total - revenue['ascent']) * s['core_ebitda_margin']
        ebitda += revenue['ascent'] * s['ascent_ebitda_margin'][year - 1]
        leases = c['initial_cash_lease'] * (1 + c['lease_growth']) ** (year - 1)
        tax_depreciation = total * c['owned_asset_tax_depreciation_ratio']
        cash_tax = max(0.0, ebitda - leases - tax_depreciation) * c['tax_rate']
        capex = total * s['cash_capex_and_software_ratio']
        working_capital = (total - prior_revenue) * s['incremental_working_capital_ratio']
        owner_cash = ebitda - leases - cash_tax - capex - working_capital
        minority_allowance = revenue['ascent'] * s['ascent_ebitda_margin'][year - 1] * (1 - c['tax_rate']) * c['minority_cash_allowance_share'][year - 1]
        owner_cash -= minority_allowance
        purchase_cash = payments.get(year, 0.0)
        future_purchase_reserve = sum(amount for due, amount in payments.items() if due > year)
        operating_buffer = total * buffer_ratio
        buffer_growth = operating_buffer - prior_buffer
        opening_cash = cash
        before_distribution = cash + owner_cash - purchase_cash
        if before_distribution < operating_buffer - 1e-8 and failed is None:
            failed = year
        distribution = max(0.0, before_distribution - operating_buffer - future_purchase_reserve)
        cash = before_distribution - distribution
        assert abs(opening_cash + owner_cash - purchase_cash - distribution - cash) < 1e-8
        rows.append({
            'year': year, 'revenue': total, **{f'revenue_{key}': value for key, value in revenue.items()},
            'ebitda_after_economic_compensation': ebitda, 'cash_lease': leases,
            'owned_asset_tax_depreciation_proxy': tax_depreciation, 'cash_tax': cash_tax,
            'cash_capex_and_software': capex, 'incremental_working_capital': working_capital,
            'precompletion_minority_cash_allowance': minority_allowance,
            'owner_cash_before_ascent_purchase': owner_cash, 'ascent_purchase_cash': purchase_cash,
            'operating_buffer_growth': buffer_growth,
            'owner_cash_after_buffer_growth': owner_cash - buffer_growth,
            'opening_cash': opening_cash, 'distribution': distribution, 'closing_cash': cash,
            'operating_buffer': operating_buffer, 'remaining_purchase_reserve': future_purchase_reserve,
            'buffer_headroom': cash - operating_buffer, 'debt': 0.0, 'new_equity': 0.0
        })
        prior_revenue = total
        prior_buffer = operating_buffer

    horizons = {}
    for years in (5, 10):
        row = rows[years - 1]
        base_flows = [0.0] + [x['distribution'] / shares for x in rows[:years]]
        terminal_excess = max(0.0, row['closing_cash'] - row['operating_buffer'] - row['remaining_purchase_reserve'])
        multiples = sorted(set(c['multiple_sensitivity'] + [s['scenario_exit_multiples'][str(years)]]))
        results = {}
        for multiple in multiples:
            terminal = max(0.0, multiple * row['owner_cash_after_buffer_growth'] + terminal_excess)
            proceeds = list(base_flows)
            proceeds[-1] += terminal * (1 - c['exit_cost']) / shares
            flows = [-a['price'] * (1 + c['entry_cost'])] + proceeds[1:]
            realized = irr(flows) if failed is None or failed > years else None
            if realized is not None:
                assert abs(npv(realized, flows)) < 1e-7
            prices = {str(h): sum(v / (1 + h) ** t for t, v in enumerate(proceeds) if t) / (1 + c['entry_cost'])
                      for h in c['hurdles']}
            results[str(multiple)] = {'irr': realized, 'terminal_equity': terminal,
                                     'hurdle_entry_prices': prices, 'per_share_cash_flows': flows}
        horizons[str(years)] = {
            'owner_cash': row['owner_cash_after_buffer_growth'],
            'revenue': row['revenue'],
            'ascent_revenue': row['revenue_ascent'],
            'cumulative_cash_capex_and_software': sum(x['cash_capex_and_software'] for x in rows[:years]),
            'cumulative_ascent_payments': sum(x['ascent_purchase_cash'] for x in rows[:years]),
            'cumulative_distributions': sum(x['distribution'] for x in rows[:years]),
            'scenario_exit_multiple': s['scenario_exit_multiples'][str(years)],
            'multiples': results
        }
    return {'scenario': scenario_name, 'initial_usable_cash_after_option_reserve': initial_cash,
            'existing_option_cash_reserve': option_cash_reserve,
            'purchase_payment_total': sum(payments.values()),
            'first_buffer_funding_failure_year': failed,
            'minimum_buffer_headroom': min(x['buffer_headroom'] for x in rows),
            'external_finance': 0.0, 'annual': rows, 'horizons': horizons}


def build(a):
    h = a['observed_h1']
    selected = h['cfo'] - h['cash_ppe'] - h['cash_intangibles'] - h['lease_principal'] - h['lease_interest']
    tax_and_sbc_diagnostic = selected - (h['book_tax'] - h['cash_tax']) - h['sbc_addback']
    assert abs(selected - 161.372) < 1e-8
    assert abs(sum(a['starting_annualized_revenue'].values()) - 2 * h['revenue']) < 1e-8
    result = {
        'as_of': a['as_of'], 'units': a['units'], 'price': a['price'],
        'economic_contract': 'Distributions withheld toward future Ascent payments until a reserve target is met. Modeled payments funded from opening cash and future cash generation when due. No assumed new finance. Operating cash buffer never counted in terminal value. Capex, software, cash leases, working capital, tax, minority cash allowance and economic compensation paid. Terminal cash also funds operating-buffer growth.',
        'historical_bridge': {
            'h1_selected_cash_after_all_ppe_software_and_leases': selected,
            'ttm_selected_cash_before_purchase_and_sbc': a['historical_selected_cash']['fy26'] + selected - a['historical_selected_cash']['h1_fy26'],
            'h1_book_tax_and_sbc_normalized_diagnostic': tax_and_sbc_diagnostic,
            'diagnostic_scope': 'Book tax substituted for cash tax and SBC treated as cash. Not a precise sustainable owner-earnings estimate or forecast.'
        },
        'scenarios': {name: simulate(a, name) for name in a['scenarios']},
        'working_payment_stress_plus_500': simulate(a, 'working', 500),
        'working_zero_payment_diagnostic_not_contractual': simulate(a, 'working', -a['scenarios']['working']['remaining_ascent_payments_nominal']),
        'working_double_operating_buffer': simulate(a, 'working', buffer_ratio=0.10),
        'independent_market_trial_increment': 0,
        'independent_validation_evidence_increment': 0
    }
    # Paying more for the same operations cannot improve investor return.
    for horizon in ('5', '10'):
        base = result['scenarios']['working']['horizons'][horizon]['multiples']['30.0']['irr']
        paid = result['working_payment_stress_plus_500']['horizons'][horizon]['multiples']['30.0']['irr']
        assert paid is None or paid < base
    return result


def main():
    a = json.loads((ROOT / 'assumptions.json').read_text())
    result = build(a)
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    target = io.StringIO(newline='')
    fields = ['scenario'] + list(next(iter(result['scenarios'].values()))['annual'][0])
    writer = csv.DictWriter(target, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for name, case in result['scenarios'].items():
        writer.writerows({'scenario': name, **row} for row in case['annual'])
    (ROOT / 'annual.csv').write_text(target.getvalue())
    print(json.dumps({name: {h: {'irr_at_common_30x': case['horizons'][h]['multiples']['30.0']['irr'],
                                'price_for_15pct': case['horizons'][h]['multiples']['30.0']['hurdle_entry_prices']['0.15']}
                             for h in ('5', '10')}
                      for name, case in result['scenarios'].items()}, indent=2))


if __name__ == '__main__':
    main()
