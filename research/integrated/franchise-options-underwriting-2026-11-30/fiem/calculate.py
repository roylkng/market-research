#!/usr/bin/env python3
"""FIEM funded continuing-franchise and expiring-license cases. Standard library."""
from pathlib import Path
import copy
import csv
import hashlib
import json
import math
import platform

ROOT = Path(__file__).resolve().parent


def irr(flows):
    if not any(v > 0 for v in flows[1:]):
        return -1.0
    def npv(rate):
        return sum(v / (1 + rate) ** i for i, v in enumerate(flows))
    lo, hi = -0.9999, 1.0
    while npv(hi) > 0:
        hi *= 2
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def opening(a):
    f, c = a['facts'], a['common']
    ltm = lambda name: f['fy26_' + name] + f['h1fy27_' + name] - f['h1fy26_' + name]
    rev, pbt, dep = ltm('revenue'), ltm('pbt'), ltm('depreciation')
    ebit = pbt + ltm('finance_cost') - ltm('other_income')
    reverse = f['h1fy27_warranty_reversal'] + f['h1fy27_credit_loss_reversal']
    provision_reserve = f['september_noncurrent_provisions'] + f['september_current_provisions']
    cash = f['september_cash'] - provision_reserve - f['march_disputed_tax_and_vendor_guarantee']
    return {'ltm_revenue': rev, 'ltm_reported_pat': ltm('pat_after_associate'),
        'ltm_operating_ebit': ebit, 'ltm_depreciation': dep,
        'ltm_operating_ebitda': ebit + dep, 'reversals_removed': reverse,
        'normalized_operating_ebitda': ebit + dep - reverse,
        'continuing_revenue_proxy': rev - c['sensor_revenue_proxy'],
        'reported_cash': f['september_cash'], 'provision_reserve': provision_reserve,
        'contingency_reserve': f['march_disputed_tax_and_vendor_guarantee'],
        'available_cash_after_reserves': cash,
        'trade_nwc': f['september_inventories'] + f['september_trade_receivables'] - f['september_trade_payables'],
        'market_cap': a['price'] * a['issued_shares'] / 1e7,
        'ltm_reported_pe': a['price'] * a['issued_shares'] / 1e7 / ltm('pat_after_associate')}


def terminal(a, scenario, row, multiple):
    c, s = a['common'], scenario
    growth = c['terminal_growth']
    rev = row['continuing_revenue'] * (1 + growth)
    margin = s['ebitda_margin'][-1]
    rent = row['lease_cash'] * (1 + c['lease_escalation'])
    ebitda = rev * margin
    dep = rev * c['nonlease_depreciation_fraction']
    ebit = ebitda - rent - dep
    tax = max(0, ebit) * c['tax_rate']
    incentive = max(0, ebit) * c['future_incentive_cash_fraction_of_positive_ebit']
    maintenance = rev * c['maintenance_capex_fraction']
    growth_capex = (rev - row['continuing_revenue']) / s['growth_capital_turnover']
    wc = (rev - row['continuing_revenue']) * (s['trade_nwc_fraction'] + c['other_wc_increment_fraction'])
    cash_buffer_growth = (rev - row['continuing_revenue']) * c['cash_buffer_revenue_fraction']
    owner = ebitda - rent - tax - incentive - maintenance - growth_capex - wc - cash_buffer_growth
    surplus = max(0, row['closing_cash'] - row['cash_buffer'])
    value = max(0, max(0, owner) * multiple + surplus - row['closing_debt'])
    if row['failure_has_occurred']:
        value = 0
    return {'sustainable_revenue': rev, 'sustainable_owner_cash': owner,
        'cash_multiple': multiple, 'maintenance': maintenance, 'growth_capex': growth_capex,
        'growth_wc': wc, 'growth_cash_buffer': cash_buffer_growth,
        'lease_cash': rent, 'tax': tax, 'cash_surplus': surplus,
        'equity_value': value, 'price': value * 1e7 / a['issued_shares']}


def simulate(a, name):
    c, s, start = a['common'], a['scenarios'][name], opening(a)
    revenue = start['continuing_revenue_proxy']
    cash, debt, nwc = start['available_cash_after_reserves'], 0.0, start['trade_nwc']
    opening_row = {'continuing_revenue': revenue,
        'lease_cash': c['lease_cash_year1'] / (1 + c['lease_escalation']),
        'closing_cash': cash, 'cash_buffer': start['ltm_revenue'] * c['cash_buffer_revenue_fraction'],
        'closing_debt': 0, 'failure_has_occurred': False}
    reference_terminal = terminal(a, a['scenarios']['working_adoption'], opening_row, 1)
    starting_multiple = (start['market_cap'] - reference_terminal['cash_surplus']) / reference_terminal['sustainable_owner_cash']
    failure = breach = None
    rows = []
    for i in range(10):
        year = i + 1
        if failure is not None:
            rows.append({'year': year, 'continuing_revenue': 0, 'sensor_revenue': 0,
                'total_revenue': 0, 'ebitda': 0, 'lease_cash': 0, 'economic_ebit': 0,
                'tax': 0, 'incentive_cash': 0, 'maintenance_capex': 0, 'growth_capex': 0,
                'trade_nwc': nwc, 'change_in_trade_nwc': 0, 'other_wc': 0, 'sensor_exit_cash': 0,
                'opening_cash': cash, 'cash_interest': 0, 'debt_interest': 0,
                'owner_cash_before_financing': 0, 'new_debt': 0, 'repaid_debt': 0,
                'closing_debt': debt, 'cash_buffer': 0, 'dividend': 0, 'dividend_per_share': 0,
                'closing_cash': cash, 'unperformed_plan_uses': 0, 'cash_identity_error': 0,
                'failure_has_occurred': True, 'status': 'POST_FAILURE_NO_GOING_CONCERN'})
            continue
        old_revenue, opening_cash, old_nwc, old_debt = revenue, cash, nwc, debt
        revenue *= (1 + s['growth'][i])
        sensor = c['sensor_revenue_proxy'] * c['sensor_fraction_of_year'][i]
        total = revenue + sensor
        ebitda = revenue * s['ebitda_margin'][i] + sensor * s['sensor_ebitda_margin']
        lease = c['lease_cash_year1'] * (1 + c['lease_escalation']) ** i
        dep = total * c['nonlease_depreciation_fraction']
        ebit = ebitda - lease - dep
        tax = max(0, ebit) * c['tax_rate']
        incentive = max(0, ebit) * c['future_incentive_cash_fraction_of_positive_ebit']
        maintenance = total * c['maintenance_capex_fraction']
        grow_capex = max(0, revenue - old_revenue) / s['growth_capital_turnover']
        if i == 0:
            grow_capex = max(grow_capex, c['year1_additional_committed_growth_cash'])
        # Sensor run-off produces no assumed liquidation cash or working-capital release.
        nwc = max(old_nwc, total * s['trade_nwc_fraction'])
        wc_change = nwc - old_nwc
        other_wc = max(0, revenue - old_revenue) * c['other_wc_increment_fraction']
        exit_cash = c['sensor_exit_cash_year2'] if year == 2 else 0
        cash_yield = max(0, opening_cash) * c['cash_yield'] * (1 - c['tax_rate'])
        interest = debt * c['interest_rate']
        operating_cash = ebitda - lease - tax - incentive - maintenance - grow_capex - wc_change - other_wc - exit_cash
        cash += operating_cash + cash_yield - interest
        buffer = total * c['cash_buffer_revenue_fraction']
        new_debt = repaid = 0.0
        if cash < buffer:
            rate = c['interest_rate'] * c['new_draw_interest_fraction']
            new_debt = min(max(0, c['debt_cap'] - debt), (buffer - cash) / (1 - rate))
            debt += new_debt
            interest += new_debt * rate
            cash += new_debt * (1 - rate)
        if cash < buffer - 1e-9 and breach is None:
            breach = year
        gap = max(0, -cash)
        if gap > 1e-9:
            failure = year
            cash = 0
        if failure is None and cash > buffer and debt > 0:
            repaid = min(cash - buffer, debt)
            debt -= repaid
            cash -= repaid
        dividend = 0.0
        net_cash = operating_cash + cash_yield - interest
        if failure is None:
            dividend = min(max(0, cash - buffer), max(0, net_cash) * c['dividend_fraction_of_positive_owner_cash'])
            cash -= dividend
        error = cash - (opening_cash + net_cash + new_debt - repaid - dividend + gap)
        assert abs(error) < 1e-8
        assert abs(debt - old_debt - new_debt + repaid) < 1e-8
        assert debt <= c['debt_cap'] + 1e-8
        row = {'year': year, 'continuing_revenue': revenue, 'sensor_revenue': sensor,
            'total_revenue': total, 'ebitda': ebitda, 'lease_cash': lease, 'economic_ebit': ebit,
            'tax': tax, 'incentive_cash': incentive, 'maintenance_capex': maintenance,
            'growth_capex': grow_capex, 'trade_nwc': nwc, 'change_in_trade_nwc': wc_change,
            'other_wc': other_wc, 'sensor_exit_cash': exit_cash, 'opening_cash': opening_cash,
            'cash_interest': cash_yield, 'debt_interest': interest,
            'owner_cash_before_financing': net_cash, 'new_debt': new_debt,
            'repaid_debt': repaid, 'closing_debt': debt, 'cash_buffer': buffer,
            'dividend': dividend, 'dividend_per_share': dividend * 1e7 / a['issued_shares'],
            'closing_cash': cash, 'unperformed_plan_uses': gap, 'cash_identity_error': error,
            'failure_has_occurred': failure is not None,
            'status': 'FAILED_FINANCING_PLAN' if failure else 'OPERATING'}
        assert all(not isinstance(v, (float, int)) or math.isfinite(v) for v in row.values())
        rows.append(row)
    horizons = {}
    for n in [5, 10]:
        divs = [r['dividend_per_share'] for r in rows[:n]]
        endings = {}
        for mult in [18, 22, 26]:
            term = terminal(a, s, rows[n - 1], mult)
            net_exit = term['price'] * (1 - c['transaction_cost_fraction'])
            flows = [-a['price'] * (1 + c['transaction_cost_fraction'])] + divs
            flows[-1] += net_exit
            endings[str(mult)] = {'terminal': term, 'irr': irr(flows),
                'entry_prices': {str(rate): (sum(v / (1 + rate) ** (j + 1) for j, v in enumerate(divs)) + net_exit / (1 + rate) ** n) / (1 + c['transaction_cost_fraction']) for rate in c['purchase_return_views']}}
        horizons[str(n)] = {'irr': endings[str(c['terminal_cash_multiple'])]['irr'],
            'dividends_per_share': sum(divs), 'exit_multiple_sensitivity': endings,
            'cumulative_maintenance': sum(r['maintenance_capex'] for r in rows[:n]),
            'cumulative_growth_capex': sum(r['growth_capex'] for r in rows[:n])}
        constant_terminal = terminal(a, s, rows[n - 1], starting_multiple)
        constant_flows = [-a['price'] * (1 + c['transaction_cost_fraction'])] + divs
        constant_flows[-1] += constant_terminal['price'] * (1 - c['transaction_cost_fraction'])
        horizons[str(n)]['constant_starting_multiple'] = {
            'starting_multiple': starting_multiple,
            'initial_working_sustainable_owner_cash': reference_terminal['sustainable_owner_cash'],
            'irr': irr(constant_flows), 'terminal': constant_terminal,
            'scope': 'Preserves current price-implied working owner-cash multiple. Not a promise that the market maintains it.'}
    return {'definition': s, 'failure_year': failure, 'first_buffer_breach_year': breach,
        'peak_debt': max(r['closing_debt'] for r in rows), 'annual': rows, 'horizons': horizons}


def main():
    raw = (ROOT / 'assumptions.json').read_bytes()
    a = json.loads(raw)
    assert platform.python_version() == '3.12.14'
    cases = {name: simulate(a, name) for name in a['scenarios']}
    sensitivity = []
    for field, value in [('debt_cap', 0), ('sensor_exit_cash_year2', 20),
                         ('lease_cash_year1', 13), ('maintenance_capex_fraction', 0.03)]:
        b = copy.deepcopy(a)
        b['common'][field] = value
        r = simulate(b, 'working_adoption')
        sensitivity.append({'field': field, 'value': value, 'failure_year': r['failure_year'],
            'first_buffer_breach_year': r['first_buffer_breach_year'],
            'peak_debt': r['peak_debt'], 'horizons': r['horizons']})
    for margin in [0.1, 0.3]:
        b = copy.deepcopy(a)
        b['scenarios']['working_adoption']['sensor_ebitda_margin'] = margin
        # Preserve aggregate historical earnings when assigning more or less profit
        # to the expiring product. Otherwise a high sensor margin would create
        # additional group profit and fail to test the profit that disappears.
        adjustment = (a['scenarios']['working_adoption']['sensor_ebitda_margin'] - margin) * a['common']['sensor_revenue_proxy'] / opening(a)['continuing_revenue_proxy']
        b['scenarios']['working_adoption']['ebitda_margin'] = [m + adjustment for m in a['scenarios']['working_adoption']['ebitda_margin']]
        r = simulate(b, 'working_adoption')
        sensitivity.append({'field': 'sensor_ebitda_margin', 'value': margin,
            'continuing_margin_adjustment_preserving_historical_ebitda': adjustment,
            'failure_year': r['failure_year'], 'horizons': r['horizons']})
    result = {'classification': a['classification'], 'as_of': a['as_of'],
        'price': a['price'], 'price_scope': a['price_scope'],
        'python_runtime': platform.python_version(), 'assumptions_sha256': hashlib.sha256(raw).hexdigest(),
        'opening': opening(a), 'scenarios': cases, 'sensitivities': sensitivity,
        'limitations': a['conventions']}
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    allrows = [dict(scenario=name, **row) for name, case in cases.items() for row in case['annual']]
    with (ROOT / 'annual.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(allrows[0]))
        writer.writeheader()
        writer.writerows(allrows)
    print(json.dumps({'opening': result['opening'], 'cases': {k: {'failure_year': v['failure_year'], 'buffer_breach': v['first_buffer_breach_year'], 'irr5': v['horizons']['5']['irr'], 'irr10': v['horizons']['10']['irr'], 'peak_debt': v['peak_debt']} for k, v in cases.items()}}, indent=2))


if __name__ == '__main__':
    main()
