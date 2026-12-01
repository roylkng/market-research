"""CarTrade funded owner-cash scenarios. Python 3.12.14, standard library only.

Forecasts are unweighted assumptions. Neither execution nor reproducibility validates
the forecasts. All monetary amounts are INR crore unless a name says otherwise.
"""

from __future__ import annotations

import copy
import csv
import io
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def irr(flows):
    if not any(x > 0 for x in flows[1:]):
        return None
    lo, hi = -0.999999, 5.0
    def npv(rate):
        return sum(x / ((1 + rate) ** i) for i, x in enumerate(flows))
    while npv(hi) > 0 and hi < 1e6:
        hi *= 2
    for _ in range(160):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def model(inputs, scenario_name, overrides=None):
    j = copy.deepcopy(inputs)
    c, r = j['common'], j['raw']
    s = j['scenarios'][scenario_name]
    for scope, values in (overrides or {}).items():
        j[scope].update(values) if scope != 'scenario' else s.update(values)
    stakes = [1.0,
              r['samil_ownership'] * r['samil_issued_shares'] /
              (r['samil_issued_shares'] + r['samil_options']),
              r['sobek_issued_shares'] /
              (r['sobek_issued_shares'] + r['sobek_options'])]
    # Unexercised employee options are value claims, not cash commitments.
    # No employee-option or minority-holder funding commitment is available.
    # The parent is assumed to backstop all negative segment cash. This is a
    # conservative funding scenario, not a claim about legal guarantees.
    funding_stakes = [1.0, 1.0, 1.0]
    base_rev = [2 * r['h1_consumer_revenue_cr'],
                2 * r['h1_remarketing_revenue_cr'],
                2 * r['h1_classifieds_revenue_cr']]
    elimination_ratio = 2 * r['h1_revenue_elimination_cr'] / sum(base_rev)
    initial_prefunding = sum(r[k] for k in [
        'other_financial_liabilities_cr', 'employee_provisions_cr',
        'current_tax_liability_cr', 'noncurrent_other_liabilities_cr'])
    initial_prefunding += c['opening_contingency_prefunding_cr'] + c['nci_cash_reserve_cr']
    cash = c['opening_treasury_cr'] - initial_prefunding
    opening_cash = cash
    shares = r['fully_diluted_shares']
    debt, equity_used = 0.0, 0.0
    prev_rev = base_rev
    prev_nwc = r['selected_nwc_cr']
    prev_inventory = prev_receivables = 0.0
    prev_required = c['starting_operating_cash_cr']
    rows = []
    failure = None

    def economics(year, previous, normalized=False):
        if normalized:
            rev = [x * (1 + c['terminal_growth']) for x in previous['rev']]
            margins = previous['margins']
            lease = previous['lease'] * (1 + c['terminal_growth'])
            gmv = previous['gmv'] * (1 + c['terminal_growth'])
            units = previous['units'] * (1 + c['terminal_growth'])
            fixed = previous['fixed'] * (1 + c['terminal_growth'])
        else:
            rev = [previous['rev'][k] * (1 + s['segment_growth'][k][year - 1]) for k in range(3)]
            phase = min(1.0, (year - 1) / 4)
            margins = [s['margins_year1'][k] + phase *
                       (s['margins_year5'][k] - s['margins_year1'][k]) for k in range(3)]
            lease = c['lease_base_cr'] * ((1 + s['lease_growth']) ** year)
            units = s['transaction_units'][year - 1]
            car_price = s['vehicle_price_initial_rupees'] * ((1 + s['vehicle_price_growth']) ** (year - 1))
            gmv = units * car_price / 1e7
            fixed = s['transaction_fixed_spend_cr'][year - 1]
        core_revenue = sum(rev) * (1 - elimination_ratio)
        sbc = core_revenue * s['sbc_revenue_ratio']
        capex = core_revenue * s['capex_revenue_ratio']
        depreciation = core_revenue * s['nonlease_depreciation_ratio']
        nwc = core_revenue * s['nwc_revenue_ratio']
        delta_nwc = nwc - previous['nwc']
        owner_core = group_core = cash_tax = owner_tax = 0.0
        option_funding_correction = 0.0
        segment_cash = []
        before_sbc = sum(rev[k] * margins[k] for k in range(3))
        for k in range(3):
            segment_sbc = sbc * rev[k] / sum(rev)
            segment_lease = lease * c['lease_allocation'][k]
            taxable = rev[k] * margins[k] - segment_sbc - segment_lease - depreciation * c['capex_allocation'][k]
            taxrate = c['tax_rate']
            if k == 0 and not normalized:
                taxrate = c['consumer_cash_tax_rates'][year - 1]
            tax = max(0.0, taxable) * taxrate
            cf = (rev[k] * margins[k] - segment_sbc - segment_lease - tax
                  - capex * c['capex_allocation'][k] - delta_nwc * c['nwc_allocation'][k])
            group_core += cf
            segment_cash.append(cf)
            applied_stake = funding_stakes[k] if cf < 0 else stakes[k]
            owner_core += applied_stake * cf
            option_funding_correction += (applied_stake - stakes[k]) * cf
            cash_tax += tax
            owner_tax += stakes[k] * tax
        fee = gmv * s['transaction_retained_fee']
        txn_loss = gmv * s['inventory_loss_ratio_gmv']
        contribution = fee * s['transaction_contribution_margin'] - fixed - txn_loss
        txn_tax = max(0.0, contribution) * c['tax_rate']
        inventory = gmv * s['inventory_cost_ratio'] * s['inventory_funding_share'] * s['inventory_days'] / 365
        receivables = fee * s['transaction_receivable_days'] / 365
        delta_inventory = inventory - previous['inventory']
        delta_receivables = receivables - previous['receivables']
        transaction_cash = contribution - txn_tax - delta_inventory - delta_receivables
        transaction_stake = funding_stakes[2] if transaction_cash < 0 else stakes[2]
        owner_txn = transaction_stake * transaction_cash
        option_funding_correction += (transaction_stake - stakes[2]) * transaction_cash
        revenue = core_revenue + fee
        required = max(c['starting_operating_cash_cr'], revenue * c['operating_cash_ratio'])
        return dict(rev=rev, margins=margins, lease=lease, units=units, gmv=gmv,
                    fixed=fixed, core_revenue=core_revenue, fee=fee,
                    revenue=revenue, before_sbc=before_sbc, sbc=sbc, capex=capex,
                    nwc=nwc, delta_nwc=delta_nwc, inventory=inventory,
                    segment_cash=segment_cash,
                    delta_inventory=delta_inventory, receivables=receivables,
                    delta_receivables=delta_receivables, owner_core=owner_core,
                    group_core=group_core, owner_txn=owner_txn,
                    transaction_contribution=contribution, transaction_loss=txn_loss,
                    option_funding_correction=option_funding_correction,
                    cash_tax=cash_tax + txn_tax, owner_tax=owner_tax + stakes[2] * txn_tax,
                    owner_cash_before_finance=owner_core + owner_txn,
                    required=required)

    previous = dict(rev=prev_rev, nwc=prev_nwc, inventory=prev_inventory,
                    receivables=prev_receivables)
    economic_states = {}
    for year in range(1, c['years'] + 1):
        e = economics(year, previous)
        economic_states[year] = e
        cash_start = cash
        debt_start = debt
        interest = debt * c['debt_rate']
        # Interest deductibility is not credited. Treasury yield is already after tax.
        treasury_income = max(0.0, cash - c['starting_operating_cash_cr']) * c['treasury_aftertax_yield']
        funding_cf = e['owner_cash_before_finance'] + treasury_income - interest
        cash += funding_cf
        debt_draw = equity_draw = debt_repaid = 0.0
        if cash < e['required']:
            debt_draw = min(c['max_debt_cr'] - debt, e['required'] - cash)
            debt += debt_draw
            cash += debt_draw
        if cash < e['required']:
            equity_draw = min(c['max_rescue_equity_cr'] - equity_used, e['required'] - cash)
            equity_used += equity_draw
            cash += equity_draw
            shares += equity_draw * 1e7 / c['rescue_issue_price']
        if cash < e['required'] - 1e-8:
            failure = year
        if failure is None and cash > e['required'] and debt > 0:
            debt_repaid = min(debt, cash - e['required'])
            debt -= debt_repaid
            cash -= debt_repaid
        dividend = 0.0
        if failure is None and year >= c['dividend_start_year']:
            dividend = min(max(0.0, funding_cf) * c['payout_ratio'], max(0.0, cash - e['required']))
            cash -= dividend
        row = {
            'scenario': scenario_name, 'year': year,
            'period_end': f"{int(r['price_date'][:4]) + year}{r['price_date'][4:]}",
            'consumer_revenue_cr': e['rev'][0], 'remarketing_revenue_cr': e['rev'][1],
            'classifieds_revenue_cr': e['rev'][2], 'core_net_revenue_cr': e['core_revenue'],
            'transaction_units': e['units'], 'transaction_gmv_cr': e['gmv'],
            'transaction_net_fee_cr': e['fee'], 'total_net_revenue_cr': e['revenue'],
            'segment_ebitda_before_sbc_cr': e['before_sbc'], 'economic_compensation_cr': e['sbc'],
            'full_lease_cash_cr': e['lease'], 'cash_tax_cr': e['cash_tax'],
            'capex_cr': e['capex'], 'core_nwc_cr': e['nwc'], 'change_core_nwc_cr': e['delta_nwc'],
            'inventory_cr': e['inventory'], 'change_inventory_cr': e['delta_inventory'],
            'transaction_receivables_cr': e['receivables'], 'transaction_loss_cr': e['transaction_loss'],
            'owner_core_cash_cr': e['owner_core'], 'owner_transaction_cash_cr': e['owner_txn'],
            'consumer_cash_before_owner_allocation_cr': e['segment_cash'][0],
            'remarketing_cash_before_owner_allocation_cr': e['segment_cash'][1],
            'classifieds_cash_before_owner_allocation_cr': e['segment_cash'][2],
            'owner_cash_before_finance_cr': e['owner_cash_before_finance'],
            'cash_cost_of_full_parent_loss_funding_cr': -e['option_funding_correction'],
            'cash_open_cr': cash_start, 'treasury_income_aftertax_cr': treasury_income,
            'debt_open_cr': debt_start, 'debt_interest_cr': interest, 'debt_draw_cr': debt_draw,
            'equity_draw_cr': equity_draw, 'debt_repayment_cr': debt_repaid,
            'dividend_cr': dividend, 'dividend_per_share': dividend * 1e7 / shares,
            'cash_close_cr': cash, 'operating_reserve_cr': e['required'],
            'debt_close_cr': debt, 'diluted_shares': shares,
            'unfunded_operating_reserve_cr': max(0.0, e['required'] - cash),
            'funding_survives': failure is None,
        }
        rows.append(row)
        previous = e
        if failure is not None:
            break

    # Entry multiple is an analytical forward owner-cash multiple, not reported P/E.
    first = economic_states[1]
    normalized_first = economics(2, first, normalized=True)
    first_terminal_cash = (normalized_first['owner_cash_before_finance']
                           - (normalized_first['required'] - first['required'])
                           + max(0.0, first['required'] - c['starting_operating_cash_cr']) * c['treasury_aftertax_yield'])
    entry_equity_cr = r['price'] * r['fully_diluted_shares'] / 1e7
    entry_surplus = max(0.0, opening_cash - c['starting_operating_cash_cr'])
    entry_multiple = (entry_equity_cr - entry_surplus) / first_terminal_cash if first_terminal_cash > 0 else None

    def valuation(horizon, multiple):
        if failure is not None and failure <= horizon:
            return {'horizon': horizon, 'funded': False, 'failure_year': failure,
                    'irr': None, 'reason': 'Finite debt/equity exhausted before required operating cash. No viable going-concern exit assumed.'}
        q = rows[horizon - 1]
        e = economic_states[horizon]
        nxt = economics(horizon + 1, e, normalized=True)
        reserve_growth = nxt['required'] - e['required']
        terminal_owner_cash = (nxt['owner_cash_before_finance'] - reserve_growth
                               + max(0.0, e['required'] - c['starting_operating_cash_cr']) * c['treasury_aftertax_yield'])
        surplus = max(0.0, q['cash_close_cr'] - q['operating_reserve_cr'])
        operating_value = max(0.0, terminal_owner_cash) * multiple
        equity_value = max(0.0, operating_value + surplus - q['debt_close_cr'])
        exit_per_share = equity_value * 1e7 / q['diluted_shares'] * (1 - c['exit_cost'])
        flows = [-r['price'] * (1 + c['entry_cost'])]
        flows += [rows[k]['dividend_per_share'] for k in range(horizon)]
        flows[-1] += exit_per_share
        reverse = {str(int(rate * 100)): sum(flows[t] / ((1 + rate) ** t) for t in range(1, len(flows))) / (1 + c['entry_cost'])
                   for rate in [.10, .12, .15]}
        # Kept separate to expose sensitivity to continued high reinvestment.
        if horizon + 1 in economic_states:
            going = economic_states[horizon + 1]
            continuing_cash = (going['owner_cash_before_finance'] - (going['required'] - e['required'])
                               + max(0.0, e['required'] - c['starting_operating_cash_cr']) * c['treasury_aftertax_yield'])
        else:
            continuing_cash = None
        return {'horizon': horizon, 'funded': True, 'terminal_multiple': multiple,
                'irr': irr(flows), 'cashflows_per_share': flows,
                'reverse_entry_rupees': reverse, 'terminal_owner_cash_cr': terminal_owner_cash,
                'continued_growth_owner_cash_cr': continuing_cash,
                'terminal_reserve_growth_cr': reserve_growth, 'terminal_surplus_cash_cr': surplus,
                'terminal_operating_value_cr': operating_value, 'terminal_equity_value_cr': equity_value,
                'ending_debt_cr': q['debt_close_cr'], 'exit_per_share_after_cost': exit_per_share}

    result = {'scenario': scenario_name, 'opening_cash_after_prefunding_cr': opening_cash,
              'opening_excess_cash_cr': entry_surplus, 'ownership_fractions': stakes,
              'negative_cash_funding_fractions': funding_stakes,
              'entry_analytical_forward_cash_multiple': entry_multiple,
              'failure_year': failure, 'max_debt_drawn_cr': max(x['debt_close_cr'] for x in rows),
              'rescue_equity_cr': sum(x['equity_draw_cr'] for x in rows),
              'minimum_cash_cr': min(x['cash_close_cr'] for x in rows),
              'years': {str(h): valuation(h, c['terminal_multiple']) for h in c['horizons']}}
    if entry_multiple is not None:
        result['constant_entry_multiple'] = {str(h): valuation(h, entry_multiple) for h in c['horizons']}
    return result, rows


def main():
    inputs = json.loads((HERE / 'inputs.json').read_text())
    results = {}
    annual = []
    for name in inputs['scenarios']:
        result, rows = model(inputs, name)
        results[name] = result
        annual += rows
    variants = {
        'working_20x': {'common': {'terminal_multiple': 20}},
        'working_30x': {'common': {'terminal_multiple': 30}},
        'working_40x': {'common': {'terminal_multiple': 40}},
        'working_cash_and_current_investments_only': {'common': {'opening_treasury_cr': 1082.9287}},
        'working_full_reported_treasury': {'common': {'opening_treasury_cr': 1401}},
        'working_upper_cash_ownership_diagnostic': {'common': {'opening_treasury_cr': 1401, 'nci_cash_reserve_cr': 0}},
        'working_no_distributions': {'common': {'payout_ratio': 0}},
        'working_zero_treasury_yield': {'common': {'treasury_aftertax_yield': 0}},
        'working_full_tax_from_year1': {'common': {'consumer_cash_tax_rates': [.26] * 11}},
        'working_no_new_transaction': {'scenario': {'transaction_units': [0]*11, 'transaction_fixed_spend_cr': [0]*11}},
        'working_funded_inventory_60days': {'scenario': {'transaction_retained_fee': .03, 'inventory_funding_share': .5, 'inventory_days': 60}},
        'working_funded_inventory_30days': {'scenario': {'transaction_retained_fee': .03, 'inventory_funding_share': .5, 'inventory_days': 30}},
        'working_funded_inventory_60days_with_loss': {'scenario': {'transaction_retained_fee': .03, 'inventory_funding_share': .5, 'inventory_days': 60, 'inventory_loss_ratio_gmv': .0025}},
        'working_compensation_2percent': {'scenario': {'sbc_revenue_ratio': .02}},
        'working_capex_1percent': {'scenario': {'capex_revenue_ratio': .01}},
    }
    sensitivity = {name: model(inputs, 'working', override)[0] for name, override in variants.items()}
    # Preserve one common opening valuation yardstick across all scenarios.
    working_entry_multiple = results['working']['entry_analytical_forward_cash_multiple']
    preserved_multiple = {
        name: model(inputs, name, {'common': {'terminal_multiple': working_entry_multiple}})[0]['years']
        for name in inputs['scenarios']
    }
    r, c = inputs['raw'], inputs['common']
    rawcash = r['h1_cfo_cr'] - r['h1_capex_cr'] - r['h1_lease_principal_cr'] - r['h1_lease_interest_cr'] - r['h1_sbc_cr']
    unit_gmv = 20000 * 600000 / 1e7
    incremental_contribution = unit_gmv * (.03 - .015) * .45 * (1 - .26)
    inventory = unit_gmv * .95 * .5 * 60 / 365
    unit = {'annual_vehicles': 20000, 'average_price_rupees': 600000, 'gmv_cr': unit_gmv,
            'agency_retained_fee_rate': .015, 'funding_retained_fee_rate': .03,
            'incremental_aftertax_contribution_cr': incremental_contribution,
            'inventory_cash_cr_at_60days': inventory,
            'incremental_return_on_inventory': incremental_contribution / inventory,
            'incremental_return_after_25bp_gmv_losses': (incremental_contribution - unit_gmv * .0025 * .74) / inventory,
            'maximum_days_for_12percent_incremental_return': (.015 * .45 * .74) / (.95 * .5 * .12) * 365,
            'status': 'Analyst illustration only. Executed partnership fees, margins, ownership and days are not disclosed.'}
    out = {'as_of_ist': inputs['as_of_ist'], 'price_date': r['price_date'], 'price': r['price'],
           'historical_bridge': {'h1_group_cash_after_ppe_full_leases_and_economic_sbc_cr': rawcash,
                                'same_excluding_wc_source_cr': rawcash - r['h1_wc_source_cr'],
                                'cash_plus_current_investments_cr': r['cash_cr'] + r['current_investments_cr'],
                                'broad_financial_asset_upper_bound_cr': sum(r[k] for k in ['cash_cr','current_investments_cr','other_bank_cr','noncurrent_investments_cr','current_other_financial_assets_cr','noncurrent_other_financial_assets_cr'])},
           'scenarios': results, 'sensitivities': sensitivity, 'inventory_illustration': unit,
           'common_working_entry_multiple': working_entry_multiple,
           'all_scenarios_at_common_working_entry_multiple': preserved_multiple,
           'limitations': ['Unweighted assumptions, not expected returns.', 'Exit multiple is a convention and the quoted price is not an executable fill.',
                           'Opening treasury and minority cash separation retain explicit scope limitations.', 'No personal tax or portfolio allocation modeled.']}
    (HERE / 'results.json').write_text(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(annual[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(annual)
    (HERE / 'annual.csv').write_text(output.getvalue())
    for name, result in results.items():
        print(name, 'failure', result['failure_year'],
              {h: q['irr'] for h, q in result['years'].items()})


if __name__ == '__main__':
    main()
