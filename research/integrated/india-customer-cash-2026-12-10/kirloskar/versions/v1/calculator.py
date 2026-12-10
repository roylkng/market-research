#!/usr/bin/env python3
"""Kirloskar annual funded owner-cash scenarios. Standard library, Python 3.12.14."""
import argparse
import copy
import csv
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path


def irr(receipts):
    def npv(rate):
        return sum(value / (1 + rate) ** year for year, value in enumerate(receipts))
    lo, hi = -0.999, 10.0
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def historical(data):
    r = data['reported']
    h = {}
    h['revenue'] = r['fy26_revenue'] + r['h1fy27_revenue'] - r['h1fy26_revenue']
    fy_ebitda = r['fy26_pbt'] + r['fy26_labour_code_exceptional_expense'] + r['fy26_finance_cost'] + r['fy26_depreciation'] - r['fy26_other_income']
    current_ebitda = r['h1fy27_pre_exceptional_pbt'] + r['h1fy27_finance_cost'] + r['h1fy27_depreciation'] - r['h1fy27_other_income']
    old_ebitda = r['h1fy26_pre_exceptional_pbt'] + r['h1fy26_finance_cost'] + r['h1fy26_depreciation'] - r['h1fy26_other_income']
    h['fy26_operating_ebitda'] = fy_ebitda
    h['h1fy27_operating_ebitda'] = current_ebitda
    h['h1fy26_operating_ebitda'] = old_ebitda
    h['operating_ebitda'] = fy_ebitda + current_ebitda - old_ebitda
    h['operating_ebitda_margin'] = h['operating_ebitda'] / h['revenue']
    for field in ['parent_pat', 'cfo', 'capex_cash', 'finance_cash', 'lease_cash', 'sbc']:
        h[field] = r['fy26_' + field] + r['h1fy27_' + field] - r['h1fy26_' + field]
    h['selected_historical_cash_residual'] = h['cfo'] - h['capex_cash'] - h['finance_cash'] - h['lease_cash'] - h['sbc']
    h['selected_historical_cash_residual_scope'] = 'Diagnostic only, before acquisitions and principal, mixed perimeter and possible land-gain cash contamination. Not normalized cash or a growth-free perpetuity.'
    h['opening_nwc'] = sum(r[key] for key in ['sept_inventory', 'sept_current_receivables', 'sept_noncurrent_receivables', 'sept_other_current_assets']) - r['sept_trade_payables'] - r['sept_other_current_liabilities']
    h['liquid_cash_before_haircut'] = r['sept_cash'] + r['sept_current_investments']
    h['claim_shares'] = r['issued_shares_oct27'] + data['assumptions']['additional_old_option_claim_shares']
    h['issued_market_cap'] = data['price']['close'] * r['issued_shares_oct27'] / 1e7
    h['claim_market_cap'] = data['price']['close'] * h['claim_shares'] / 1e7
    h['cash_after_haircut'] = h['liquid_cash_before_haircut'] - data['assumptions']['opening_cash_haircut']
    h['noncore_equity_value'] = r['sept_noncurrent_equity_investments'] * data['assumptions']['noncurrent_equity_realization_fraction']
    h['current_analytical_ev_ebitda'] = (h['claim_market_cap'] + r['sept_debt'] - h['cash_after_haircut'] - h['noncore_equity_value']) / h['operating_ebitda']
    return h


def run_scenario(data, name, specification, overrides=None):
    a = copy.deepcopy(data['assumptions'])
    if overrides:
        a.update(overrides)
    d = copy.deepcopy(data)
    d['assumptions'] = a
    h = historical(d)
    r = data['reported']
    cash, debt, revenue, nwc = h['cash_after_haircut'], r['sept_debt'], h['revenue'], h['opening_nwc']
    shares = h['claim_shares']
    rows = []
    for year in range(1, 11):
        i = year - 1
        old_revenue, old_nwc, old_cash, old_debt = revenue, nwc, cash, debt
        revenue *= 1 + specification['growth'][i]
        shares *= 1 + a['future_dilution_rate']
        ebitda = revenue * specification['ebitda_margin'][i]
        tax_da = revenue * a['tax_depreciation_to_revenue']
        lease_cash = a['base_capitalized_lease_cash'] * revenue / h['revenue']
        maintenance = revenue * specification['maintenance_to_revenue']
        growth_capex = max(0.0, revenue - old_revenue) / specification['growth_capital_productivity']
        project_capex = specification['project_tranches'][i]
        capex = maintenance + max(growth_capex, project_capex)
        nwc = revenue * specification['nwc_to_revenue'][i]
        nwc_increase = nwc - old_nwc
        labour = a['finite_labour_cash_year1'] if year == 1 else 0.0
        operating_reserve = max(a['liquidity_floor_crore'], revenue * a['liquidity_to_revenue'])
        project_reserve = specification['project_tranches'][i + 1]
        reserve = operating_reserve + project_reserve
        # Interest on beginning debt plus half of a new draw. Solve draw and tax together.
        draw = 0.0
        for _ in range(100):
            interest = (old_debt + draw / 2) * a['cash_credit_rate']
            tax = max(0.0, ebitda - tax_da - lease_cash - interest) * a['tax_rate']
            minority_cash = max(0.0, ebitda - tax - lease_cash - interest) * a['minority_cash_fraction']
            owner_cash_before_financing = ebitda - tax - lease_cash - interest - capex - nwc_increase - labour - minority_cash
            pre_finance_cash = old_cash + owner_cash_before_financing
            needed = max(0.0, reserve - pre_finance_cash)
            next_draw = min(max(0.0, a['cash_credit_limit'] - old_debt), needed)
            if abs(next_draw - draw) < 1e-11:
                draw = next_draw
                break
            draw = next_draw
        cash = pre_finance_cash + draw
        debt = old_debt + draw
        repayment = min(debt, max(0.0, cash - reserve))
        debt -= repayment
        cash -= repayment
        funding_gap = max(0.0, reserve - cash)
        distribution = max(0.0, cash - reserve) if debt < 1e-9 else 0.0
        cash -= distribution
        # No outside equity is invented to plug a gap. A gap blocks scenario returns.
        identity_error = cash - (old_cash + owner_cash_before_financing + draw - repayment - distribution)
        if abs(identity_error) > 1e-7:
            raise ArithmeticError(f'Cash identity failed for {name} year {year}')
        if debt < -1e-7 or cash < -1e-7:
            raise ArithmeticError(f'Invalid cash or debt for {name} year {year}')
        rows.append(dict(scenario=name, year=year, growth=specification['growth'][i], revenue=revenue,
                         margin=specification['ebitda_margin'][i], operating_ebitda=ebitda,
                         tax_depreciation=tax_da, cash_tax=tax, capitalized_lease_cash=lease_cash,
                         interest=interest, minority_cash_claim=minority_cash, maintenance_capex=maintenance,
                         ordinary_growth_capex=growth_capex, project_tranche=project_capex,
                         capex=capex, opening_nwc=old_nwc, closing_nwc=nwc,
                         change_nwc=nwc_increase, finite_labour_cash=labour,
                         owner_cash_before_financing=owner_cash_before_financing,
                         opening_cash=old_cash, opening_debt=old_debt, debt_draw=draw,
                         debt_repayment=repayment, operating_reserve=operating_reserve,
                         next_project_reserve=project_reserve, cash_required=reserve,
                         closing_cash=cash, closing_debt=debt, funding_gap=funding_gap,
                         distribution=distribution, shares=shares,
                         distribution_per_share=distribution * 1e7 / shares,
                         cash_identity_error=identity_error))
    outcomes = {}
    for horizon in [5, 10]:
        end = rows[horizon - 1]
        terminal_revenue = end['revenue'] * (1 + a['terminal_growth'])
        terminal_ebitda = terminal_revenue * end['margin']
        terminal_lease = a['base_capitalized_lease_cash'] * terminal_revenue / h['revenue']
        terminal_tax = max(0.0, terminal_ebitda - terminal_revenue * a['tax_depreciation_to_revenue'] - terminal_lease) * a['tax_rate']
        terminal_maintenance = terminal_revenue * specification['maintenance_to_revenue']
        terminal_growth_capex = (terminal_revenue - end['revenue']) / specification['growth_capital_productivity']
        terminal_delta_nwc = (terminal_revenue - end['revenue']) * specification['nwc_to_revenue'][horizon - 1]
        terminal_delta_reserve = max(a['liquidity_floor_crore'], terminal_revenue * a['liquidity_to_revenue']) - end['operating_reserve']
        terminal_minority_cash = max(0.0, terminal_ebitda - terminal_tax - terminal_lease) * a['minority_cash_fraction']
        terminal_cash = terminal_ebitda - terminal_tax - terminal_lease - terminal_maintenance - terminal_growth_capex - terminal_delta_nwc - terminal_delta_reserve - terminal_minority_cash
        variants = {}
        terms = [('cash_' + str(m), m * terminal_cash) for m in a['terminal_cash_multiples']]
        terms.append(('retain_current_ev_ebitda', h['current_analytical_ev_ebitda'] * end['operating_ebitda']))
        for label, enterprise_value in terms:
            terminal_equity = enterprise_value + end['closing_cash'] + h['noncore_equity_value'] - end['closing_debt'] - a['minority_opening_value_claim']
            terminal_per_share = terminal_equity * 1e7 / end['shares']
            proceeds = terminal_per_share * (1 - a['exit_cost'])
            receipts = [-data['price']['close'] * (1 + a['entry_cost'])] + [row['distribution_per_share'] for row in rows[:horizon]]
            receipts[-1] += proceeds
            funded = max(row['funding_gap'] for row in rows[:horizon]) < 1e-7
            entries = {}
            for rate in a['illustrative_discount_rates']:
                entries[str(rate)] = sum(receipts[t] / (1 + rate) ** t for t in range(1, horizon + 1)) / (1 + a['entry_cost']) if funded else None
            variants[label] = dict(terminal_equity_value=terminal_equity, terminal_value_per_share=terminal_per_share,
                                  terminal_after_cost_per_share=proceeds, irr=irr(receipts) if funded else None,
                                  receipts_per_share=receipts, illustrative_entry_prices=entries,
                                  terminal_fraction_of_undiscounted_receipts=proceeds / sum(receipts[1:]),
                                  cumulative_distribution_per_share=sum(row['distribution_per_share'] for row in rows[:horizon]))
        outcomes[str(horizon)] = dict(funded=all(row['funding_gap'] < 1e-7 for row in rows[:horizon]),
                                     terminal_next_revenue=terminal_revenue, terminal_next_ebitda=terminal_ebitda,
                                     terminal_next_tax=terminal_tax, terminal_next_lease=terminal_lease,
                                     terminal_next_maintenance=terminal_maintenance,
                                     terminal_next_growth_capex=terminal_growth_capex,
                                     terminal_next_nwc_investment=terminal_delta_nwc,
                                     terminal_next_liquidity_investment=terminal_delta_reserve,
                                     terminal_next_minority_cash=terminal_minority_cash,
                                     terminal_next_funded_cash=terminal_cash, variants=variants)
    return dict(name=name, rationale=specification['rationale'], assumptions=a, historical=h,
                max_debt=max(row['closing_debt'] for row in rows),
                max_funding_gap=max(row['funding_gap'] for row in rows), annual=rows, horizons=outcomes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', default=str(Path(__file__).with_name('inputs.json')))
    parser.add_argument('--out', default=str(Path(__file__).parent))
    args = parser.parse_args()
    if platform.python_version() != '3.12.14':
        raise RuntimeError('Use the pinned Python 3.12.14 runtime for this frozen execution')
    path = Path(args.inputs)
    data = json.loads(path.read_text())
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    scenarios = {name: run_scenario(data, name, spec) for name, spec in data['scenarios'].items()}
    working = data['scenarios']['working']
    sensitivities = {}
    for name, overrides in {
        'zero_opening_cash_haircut': {'opening_cash_haircut': 0.0},
        'no_noncurrent_equity_value': {'noncurrent_equity_realization_fraction': 0.0},
        'full_noncurrent_equity_value': {'noncurrent_equity_realization_fraction': 1.0},
        'issued_shares_only': {'additional_old_option_claim_shares': 0},
        'additional_annual_025pct_dilution': {'future_dilution_rate': 0.0025},
        'no_additional_labour_cash': {'finite_labour_cash_year1': 0.0}
    }.items():
        sensitivities[name] = run_scenario(data, name, working, overrides)
    full_project = copy.deepcopy(working)
    full_project['project_tranches'] = [80, 140, 100, 0, 0, 0, 0, 0, 0, 0, 0]
    full_project['rationale'] = 'Entire 320 crore still to be spent, despite reported prior spending. No forced immediate lump sum.'
    sensitivities['full_320_remaining'] = run_scenario(data, 'full_320_remaining', full_project)
    lower_productivity = copy.deepcopy(working)
    lower_productivity['growth_capital_productivity'] = 3.0
    lower_productivity['rationale'] = 'Same sales and margin, more investment required per incremental rupee of revenue.'
    sensitivities['growth_capital_productivity_3'] = run_scenario(data, 'growth_capital_productivity_3', lower_productivity)
    collected = copy.deepcopy(working)
    collected['nwc_to_revenue'] = [0.25, 0.25, 0.24, 0.23, 0.22, 0.22, 0.22, 0.22, 0.22, 0.22]
    collected['rationale'] = 'Same revenue and margin, slower collections and more inventory funded before returning to a 22% NWC ratio.'
    sensitivities['collection_and_inventory_stress'] = run_scenario(data, 'collection_and_inventory_stress', collected)
    result = dict(model_version=data['model_version'], executed_at_utc=datetime.now(timezone.utc).isoformat(),
                  python=platform.python_version(), inputs_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  calculator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  status='Author model, requires independent review', historical=historical(data),
                  core=scenarios, sensitivities=sensitivities)
    (out / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    rows = [row for case in list(scenarios.values()) + list(sensitivities.values()) for row in case['annual']]
    with (out / 'annual-ledger.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ['# Model results', '', 'INR per share, after 0.25% entry and exit costs, before personal taxes. Conditional owner-cash capacity, not probabilities or dividend promises.', '', '| Case | Five-year 20x IRR | Ten-year 20x IRR | Five-year retained EV/EBITDA | Ten-year retained EV/EBITDA | Maximum funding gap, crore |', '|---|---:|---:|---:|---:|---:|']
    for name, case in {**scenarios, **sensitivities}.items():
        values = []
        for horizon, variant in [(5, 'cash_20'), (10, 'cash_20'), (5, 'retain_current_ev_ebitda'), (10, 'retain_current_ev_ebitda')]:
            value = case['horizons'][str(horizon)]['variants'][variant]['irr']
            values.append('BLOCKED' if value is None else f'{100*value:.2f}%')
        lines.append('| ' + name + ' | ' + ' | '.join(values) + f" | {case['max_funding_gap']:.3f} |")
    (out / 'results.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps({'version': data['model_version'], 'core': {name: {'five': case['horizons']['5']['variants']['cash_20']['irr'], 'ten': case['horizons']['10']['variants']['cash_20']['irr'], 'gap': case['max_funding_gap']} for name, case in scenarios.items()}}, indent=2))


if __name__ == '__main__':
    main()
