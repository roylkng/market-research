"""CMS cash and renewal extension. Standard library, no network or mutation.

Run with Python3.12.14 and --inputs PATH. JSON goes to stdout.
All model alternatives and reverse solves are dependent scenario calculations.
They are not independent market-return experiments.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys


def npv(rate, flows):
    return sum(v / (1 + rate) ** i for i, v in enumerate(flows))


def irr(flows):
    low, high = -0.999, 10.0
    if npv(low, flows) * npv(high, flows) > 0:
        return None
    for _ in range(160):
        mid = (low + high) / 2
        if npv(mid, flows) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def historical(data):
    facts = data['reported']
    rows = {}
    for name in ('fy26', 'h1fy26', 'h1fy27'):
        r = facts[name]
        rows[name] = {
            'revenue': r['revenue'],
            'cash_ebitda_before_future_sbc_and_exceptional': r['pbt_before_exceptional'] + r['finance_cost'] + r['depreciation'] - r['other_income'] + r['sbc_cashflow_adjustment'],
            'cfo': r['cfo'],
            'cash_capex': r['cash_capex'],
            'full_leases_and_other_finance': r['full_lease_cash'] + r['other_finance_cash'],
            'net_customer_financing': r['net_customer_financing'],
            'acquisition_cash': r['acquisition_cash'],
            'owner_pat': r['owner_pat'],
        }
    rows['ttm_sep2026'] = {k: rows['fy26'][k] - rows['h1fy26'][k] + rows['h1fy27'][k] for k in rows['fy26']}
    for r in rows.values():
        r['cash_earnings_after_full_leases_and_other_finance'] = r['cash_ebitda_before_future_sbc_and_exceptional'] - r['full_leases_and_other_finance']
        r['cash_after_selected_uses'] = r['cfo'] - r['cash_capex'] - r['full_leases_and_other_finance'] - r['net_customer_financing']
        r['cash_after_acquisitions'] = r['cash_after_selected_uses'] - r['acquisition_cash']
    return rows


def annual_path(data, params):
    p = deepcopy(params)
    c = data['common']
    f = data['reported']
    reserve = p.get('operating_reserve', c['opening_operating_reserve_cr'])
    treasury = f['cash_cr'] + f['current_investments_cr'] + f['noncurrent_investments_cr']
    retained = treasury - reserve - p.get('opening_risk_reserve', 0.0)
    opening = retained
    rev = p['revenue_y1']
    capex = p['capex_y1']
    shares = f['issued_shares'] / 1e7
    rows = []
    max_shortfall = max(0.0, -retained)
    for year in range(1, 11):
        previous_rev = rev
        if year > 1:
            rev *= 1 + p['growth_years2to5' if year <= 5 else 'growth_years6to10']
            capex *= 1 + p['capex_growth_early' if year <= 5 else 'capex_growth_late']
        margin = p['cash_margin'] + (p.get('margin_reset_year6', 0.0) if year >= 6 else 0.0)
        earnings = rev * margin
        lease = p['lease_y1'] * (1 + c['lease_growth']) ** (year - 1)
        dep = p.get('tax_depreciation_y1', c['cash_tax_depreciation_y1_cr']) * (1 + c['tax_depreciation_growth']) ** (year - 1)
        tax = max(0.0, earnings - lease - dep) * c['tax_rate']
        actual_capex = capex
        if year == 1 and 'year1_only_capex' in p:
            actual_capex = p['year1_only_capex']
        if year == 6:
            actual_capex += p.get('extra_refresh_year6', 0.0)
        maintenance = p['maintenance_y1'] * (1 + c['maintenance_growth']) ** (year - 1)
        wc = p['wc_y1'] if year == 1 else (rev - previous_rev) * p['incremental_wc_ratio']
        wc += p.get('extra_annual_wc', 0.0)
        reserve_delta = reserve * p.get('reserve_growth', c['reserve_growth']) if year > 1 else 0.0
        reserve += reserve_delta
        owner = earnings - lease - tax - actual_capex - wc - reserve_delta
        intended_dividend = p['dividend_y1'] * (1 + p['dividend_growth']) ** (year - 1)
        before_dividend = retained + owner
        dividend = min(max(0.0, before_dividend), intended_dividend)
        retained = before_dividend - dividend
        max_shortfall = max(max_shortfall, -before_dividend)
        shares *= 1 + p['dilution']
        rows.append({
            'year': year, 'revenue': rev, 'cash_margin': margin, 'cash_ebitda': earnings,
            'full_leases_and_other_finance': lease, 'nonlease_tax_depreciation_proxy': dep,
            'cash_tax': tax, 'cash_capex': actual_capex, 'maintenance_classification_assumption': maintenance,
            'growth_or_lumpiness_residual': actual_capex - maintenance,
            'incremental_operating_working_capital_including_customer_finance': wc,
            'incremental_cash_reserve': reserve_delta, 'owner_cash': owner,
            'intended_dividend': intended_dividend, 'dividend': dividend,
            'retained_surplus': retained, 'operating_cash_reserve': reserve,
            'shares_crore': shares, 'dividend_per_share': dividend / shares,
            'max_cumulative_funding_shortfall': max_shortfall,
        })
    return {'parameters': p, 'opening_selected_treasury': treasury, 'opening_surplus': opening, 'years': rows}


def value(data, path, horizon, multiple, basis='funded_cash'):
    c = data['common']
    p = path['parameters']
    rows = path['years'][:horizon]
    final = rows[-1]
    flows = [-data['price']['close'] * (1 + c['entry_cost'])] + [r['dividend_per_share'] for r in rows]
    metric = final['owner_cash'] if basis == 'funded_cash' else final['cash_ebitda'] - final['full_leases_and_other_finance']
    operating_value = max(0.0, metric) * multiple
    cash_value = max(0.0, final['retained_surplus']) * p.get('terminal_cash_realization', c['terminal_cash_realization'])
    gross_exit = (operating_value + cash_value) / final['shares_crore']
    flows[-1] += gross_exit * (1 - c['exit_cost'])
    funded = final['max_cumulative_funding_shortfall'] < 1e-8
    preferences = {str(int(rate * 100)): npv(rate, [0.0] + flows[1:]) / (1 + c['entry_cost']) for rate in (0.08, 0.10, 0.12)}
    return {
        'horizon': horizon, 'basis': basis, 'multiple': multiple, 'terminal_operating_metric': metric,
        'terminal_business_value': operating_value, 'terminal_surplus_cash_value': cash_value,
        'gross_exit_price': gross_exit, 'cash_flows_per_share_after_dealing_costs': flows,
        'funded_without_new_external_capital': funded,
        'maximum_funding_shortfall': final['max_cumulative_funding_shortfall'],
        'all_intended_dividends_funded': all(abs(r['dividend'] - r['intended_dividend']) < 1e-8 for r in rows),
        'irr': irr(flows) if funded else None,
        'entry_price_at_return_preferences': preferences if funded else None,
        'terminal_business_share_of_pv_at10pct': (operating_value / final['shares_crore'] * (1 - c['exit_cost']) / 1.1 ** horizon) / npv(0.10, [0.0] + flows[1:]) if funded else None,
    }


def reverse_capex(data, horizon, rate):
    base = data['scenarios']['working']
    def gap(capex):
        p = dict(base, capex_y1=capex)
        r = value(data, annual_path(data, p), horizon, p['terminal_multiple'])
        return npv(rate, r['cash_flows_per_share_after_dealing_costs'])
    low, high = 0.0, 500.0
    if gap(low) * gap(high) > 0:
        return None
    for _ in range(120):
        mid = (low + high) / 2
        if gap(mid) > 0:
            low = mid
        else:
            high = mid
    capex = (low + high) / 2
    p = dict(base, capex_y1=capex)
    r = value(data, annual_path(data, p), horizon, p['terminal_multiple'])
    return {'maximum_initial_cash_capex': capex, 'npv_residual': npv(rate, r['cash_flows_per_share_after_dealing_costs']), 'funded': r['funded_without_new_external_capital']}


def calculate(data):
    h = historical(data)
    f = data['reported']
    c = data['common']
    treasury = f['cash_cr'] + f['current_investments_cr'] + f['noncurrent_investments_cr']
    market_cap = data['price']['close'] * f['issued_shares'] / 1e7
    selected_ev = market_cap - (treasury - c['opening_operating_reserve_cr'])
    operating_multiple = selected_ev / h['ttm_sep2026']['cash_earnings_after_full_leases_and_other_finance']
    cases = {}
    for name, p in data['scenarios'].items():
        path = annual_path(data, p)
        path['values'] = {str(t): value(data, path, t, p['terminal_multiple']) for t in (5, 10)}
        path['retained_operating_valuation'] = {str(t): value(data, path, t, operating_multiple, 'after_full_leases_and_finance') for t in (5, 10)}
        cases[name] = path
    b = data['scenarios']['working']
    variants = {
        'capex250_recurring': dict(b, capex_y1=250.0),
        'low_capex125_recurring_unverified': dict(b, capex_y1=125.0),
        'year1_capex125_then_normal_budget': dict(b, year1_only_capex=125.0),
        'year1_capex125_with55_fss_reserve': dict(b, year1_only_capex=125.0, opening_risk_reserve=55.0),
        'renewal_margin_reset2pp_and100_refresh_year6': dict(b, margin_reset_year6=-0.02, extra_refresh_year6=100.0),
        'joint_margin245_capex250_extra25finance_exit10': dict(b, cash_margin=0.245, capex_y1=250.0, extra_annual_wc=25.0, terminal_multiple=10.0),
        'cash_reserve_grows_with_late_sales4pct': dict(b, reserve_growth=0.04),
        'tax_depreciation150': dict(b, tax_depreciation_y1=150.0),
        'full_fss55_reserve': dict(b, opening_risk_reserve=55.0),
        'labour9244_reserve_if_fully_unpaid': dict(b, opening_risk_reserve=9.244),
        'terminal_surplus_cash75pct': dict(b, terminal_cash_realization=0.75),
    }
    challenges = {}
    for name, p in variants.items():
        path = annual_path(data, p)
        horizons = (10,) if 'year6' in name else (5, 10)
        path['values'] = {str(t): value(data, path, t, p['terminal_multiple']) for t in horizons}
        challenges[name] = path
    old, new = f['rbi_oct2025'], f['rbi_oct2026']
    rbi = {
        'scope': f['rbi_source_scope'],
        'oct2025_bank_atms_and_crms': old['onsite_atms_crms'] + old['offsite_atms_crms'],
        'oct2026_bank_atms_and_crms': new['onsite_atms_crms'] + new['offsite_atms_crms'],
        'atm_count_yoy': (new['onsite_atms_crms'] + new['offsite_atms_crms']) / (old['onsite_atms_crms'] + old['offsite_atms_crms']) - 1,
        'debit_atm_cash_volume_yoy': new['debit_atm_cash_volume'] / old['debit_atm_cash_volume'] - 1,
        'debit_atm_cash_value_yoy': new['debit_atm_cash_value_inr_thousand'] / old['debit_atm_cash_value_inr_thousand'] - 1,
        'oct2025_debit_atm_value_cr': old['debit_atm_cash_value_inr_thousand'] / 10000,
        'oct2026_debit_atm_value_cr': new['debit_atm_cash_value_inr_thousand'] / 10000,
    }
    out = {
        'version': data['version'], 'units': 'INR crore except per-share prices, share counts, rates and ratios',
        'price': data['price'], 'market_cap': market_cap, 'selected_ev': selected_ev,
        'current_selected_ev_to_after_lease_cash_earnings': operating_multiple,
        'current_reported_pat_multiple': market_cap / h['ttm_sep2026']['owner_pat'],
        'share_count_bridge': f['march_shares'] - f['june_buyback_shares'] + f['net_esop_shares_in_bridge'],
        'historical_cash_and_operating_bridge': h, 'rbi': rbi,
        'main_scenarios': cases, 'challenges': challenges,
        'reverse_cash_budget': {str(t): {str(int(r * 100)): reverse_capex(data, t, r) for r in (0.08, 0.10, 0.12)} for t in (5, 10)},
        'limitations': ['No assigned probabilities', 'No independent validation of future capital sufficiency', 'Forecast growth and renewal margins are assumptions', 'No new issuer cash or collection bridge found in bounded latest filing query', 'Current valuation alternative is an analytical operating denominator, not an exchange quoted multiple', 'Research only, no portfolio weights or trades'],
    }
    assert abs(h['ttm_sep2026']['cash_after_selected_uses'] - 143.802) < 1e-8
    assert out['share_count_bridge'] == f['issued_shares']
    for name, case in list(cases.items()) + list(challenges.items()):
        previous = case['opening_surplus']
        for row in case['years']:
            owner = row['cash_ebitda'] - row['full_leases_and_other_finance'] - row['cash_tax'] - row['cash_capex'] - row['incremental_operating_working_capital_including_customer_finance'] - row['incremental_cash_reserve']
            assert abs(row['owner_cash'] - owner) < 1e-8, name
            assert abs(row['retained_surplus'] - (previous + owner - row['dividend'])) < 1e-8, name
            previous = row['retained_surplus']
        for r in case['values'].values():
            if r['irr'] is not None:
                assert abs(npv(r['irr'], r['cash_flows_per_share_after_dealing_costs'])) < 1e-7, name
    for horizon in out['reverse_cash_budget'].values():
        for r in horizon.values():
            assert r is None or abs(r['npv_residual']) < 1e-7
    out['verification'] = {'status': 'PASS', 'scope': 'Cash, share and funding bridges, IRR roots and reverse cash-budget equations. Not source adjudication or investment validation.'}
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', type=Path, default=Path(__file__).with_name('inputs.json'))
    args = parser.parse_args()
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    print(json.dumps(calculate(json.loads(args.inputs.read_text())), indent=2, sort_keys=True))
