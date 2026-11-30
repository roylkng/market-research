#!/usr/bin/env python3
"""Control Print funded scenarios. Python 3.12.14, standard library only.

Run from any working directory. Inputs and outputs sit beside this file.
All company amounts are INR crore, shares are exact counts, price INR/share.
No probabilities, market data downloads, or hidden valuation inputs.
"""
from pathlib import Path
import copy
import csv
import hashlib
import json
import math
import platform

ROOT = Path(__file__).resolve().parent


def irr(cashflows):
    def npv(rate):
        return sum(cf / ((1.0 + rate) ** t) for t, cf in enumerate(cashflows))
    lo, hi = -0.999, 1.0
    while npv(hi) > 0 and hi < 1e6:
        hi *= 2
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(180):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def opening(a):
    b, c = a['base'], a['common']
    treasury = b['current_listed_equity_investments'] * (
        1 - c['treasury_price_haircut'] - c['treasury_tax_reserve_fraction_of_book'])
    liquidity = b['cash'] + treasury - b['bank_debt']
    unavailable = b['unfunded_gratuity_reserve_proxy'] + c['legal_dispute_cash_reserve']
    cash = liquidity - unavailable
    operating_reserve = b['group_revenue'] * c['operating_cash_fraction']
    surplus = cash - operating_reserve
    equity_value = a['price'] * a['issued_shares'] / 1e7
    core_economic_ebit = (b['core_operating_ebit'] + b['annual_rou_da_proxy']
        - b['annual_cash_rent_proxy']
        - c['future_cash_award_cost_fraction_core_revenue'] * b['core_revenue'] / (1 - c['core_tax_rate']))
    return {'market_cap': equity_value, 'treasury_realizable_scenario': treasury,
            'opening_spendable_cash': cash, 'opening_operating_cash_reserve': operating_reserve,
            'opening_excess_cash': surplus, 'opening_core_economic_ebit': core_economic_ebit,
            'starting_core_multiple_with_zero_value_for_options': (equity_value - surplus) / core_economic_ebit,
            'starting_group_multiple': (equity_value - surplus) / (core_economic_ebit + b['incremental_subsidiary_ebit'])}


def run_scenario(a, name):
    b, c, s = a['base'], a['common'], a['scenarios'][name]
    start = opening(a)
    cash, debt, shares = start['opening_spendable_cash'], 0.0, float(a['issued_shares'])
    core_rev, nwc = b['core_revenue'], b['reported_nwc_proxy']
    cumulative_raise = cumulative_dividends = cumulative_option_capex = 0.0
    rows = []
    for i in range(10):
        prior_core = core_rev
        core_rev *= 1 + s['core_growth'][i]
        opt_rev, opt_ebit = s['incremental_revenue'][i], s['incremental_ebit'][i]
        group_rev = core_rev + opt_rev
        core_reported_ebit = core_rev * s['core_ebit_margin'][i]
        rou_da = b['annual_rou_da_proxy'] * core_rev / b['core_revenue']
        cash_rent = b['annual_cash_rent_proxy'] * core_rev / b['core_revenue']
        cash_awards = c['future_cash_award_cost_fraction_core_revenue'] * core_rev
        core_ebit_before_awards = core_reported_ebit + rou_da - cash_rent
        core_ebit = core_ebit_before_awards - cash_awards / (1 - c['core_tax_rate'])
        core_tax = max(0, core_ebit_before_awards) * c['core_tax_rate']
        option_tax = max(0, opt_ebit) * c['incremental_positive_tax_rate']
        core_da = core_rev * c['core_da_fraction_excluding_rou']
        opt_da = opt_rev * c['incremental_da_fraction']
        replacement = core_rev * c['core_replacement_capex_fraction']
        growth_capex = max(0, core_rev - prior_core) * c['core_growth_capex_per_incremental_sales']
        opt_capex = s['incremental_capex'][i]
        core_cash = core_ebit_before_awards - core_tax - cash_awards + core_da - replacement - growth_capex
        opt_cash_before_nci = opt_ebit - option_tax + opt_da - opt_capex
        nci_cash = max(0, opt_cash_before_nci) * (1 - c['owner_capture_of_positive_incremental_earnings'])
        opt_cash = opt_cash_before_nci - nci_cash
        new_nwc = group_rev * s['nwc_fraction'][i]
        nwc_change = new_nwc - nwc
        nwc = new_nwc
        beginning_debt = debt
        interest = beginning_debt * c['interest_rate']
        fcf = core_cash + opt_cash - nwc_change - interest
        cash += fcf
        reserve = group_rev * c['operating_cash_fraction']
        borrowed = repaid = equity_proceeds = new_shares = equity_fees = 0.0
        if cash < reserve:
            borrowed = min(reserve - cash, max(0, c['debt_ceiling'] - debt))
            debt += borrowed
            cash += borrowed
        if cash < reserve:
            net_needed = reserve - cash
            equity_proceeds = net_needed / (1 - c['equity_raise_fees_fraction'])
            equity_fees = equity_proceeds - net_needed
            issue_price = a['price'] * c['equity_issue_price_fraction_of_initial_price']
            new_shares = equity_proceeds * 1e7 / issue_price
            shares += new_shares
            cash += net_needed
            cumulative_raise += equity_proceeds
        if cash > reserve and debt > 0:
            repaid = min(cash - reserve, debt)
            cash -= repaid
            debt -= repaid
        dividend = min(max(0, cash - reserve), max(0, fcf) * c['dividend_fraction_of_distributable_cash'])
        cash -= dividend
        cumulative_dividends += dividend
        cumulative_option_capex += opt_capex
        owner_opt_ebit = max(0, opt_ebit) * c['owner_capture_of_positive_incremental_earnings']
        loss_reserve = s.get('unresolved_future_loss_years_at_exit', 0) * max(0, -opt_cash)
        core_ev = max(0, core_ebit) * s['core_exit_ebit_multiple']
        option_ev = owner_opt_ebit * s['incremental_exit_ebit_multiple']
        terminal_equity = max(0, core_ev + option_ev + cash - reserve - debt - loss_reserve)
        constant_ev = (max(0, core_ebit) + owner_opt_ebit) * start['starting_core_multiple_with_zero_value_for_options']
        constant_equity = max(0, constant_ev + cash - reserve - debt - loss_reserve)
        row = {'scenario': name, 'year': i + 1, 'core_revenue': core_rev, 'incremental_revenue': opt_rev,
            'group_revenue': group_rev, 'core_reported_ebit': core_reported_ebit,
            'rou_depreciation_removed': rou_da, 'cash_rent': cash_rent, 'cash_award_funding': cash_awards,
            'core_ebit_before_incremental_cash_awards': core_ebit_before_awards,
            'core_economic_ebit': core_ebit, 'incremental_ebit': opt_ebit,
            'core_cash_tax': core_tax, 'incremental_cash_tax': option_tax,
            'core_nonlease_da': core_da, 'incremental_da': opt_da,
            'core_replacement_capex': replacement, 'core_growth_capex': growth_capex,
            'incremental_capex': opt_capex, 'cumulative_incremental_capex': cumulative_option_capex,
            'incremental_cash_before_nci_and_wc': opt_cash_before_nci, 'nci_cash_withheld': nci_cash,
            'nwc': nwc, 'nwc_change': nwc_change, 'beginning_bank_debt': beginning_debt,
            'debt_interest': interest, 'owner_fcf_before_funding': fcf,
            'new_bank_debt': borrowed, 'bank_debt_repaid': repaid, 'closing_bank_debt': debt,
            'new_equity_gross': equity_proceeds, 'equity_issue_fees': equity_fees,
            'cumulative_new_equity_gross': cumulative_raise, 'new_shares': new_shares, 'closing_shares': shares,
            'dividend_total': dividend, 'cumulative_dividend_total': cumulative_dividends,
            'dividend_per_share': dividend * 1e7 / shares, 'closing_cash': cash,
            'operating_cash_reserve': reserve, 'future_loss_reserve_at_exit': loss_reserve,
            'core_exit_ev': core_ev, 'incremental_exit_ev': option_ev, 'terminal_equity_value': terminal_equity,
            'terminal_price': terminal_equity * 1e7 / shares,
            'constant_starting_multiple_price': constant_equity * 1e7 / shares}
        assert cash + 1e-8 >= reserve
        assert debt <= c['debt_ceiling'] + 1e-8
        assert shares >= a['issued_shares']
        assert all(not isinstance(v, (float, int)) or math.isfinite(v) for v in row.values())
        rows.append(row)
    horizons = {}
    for horizon in [5, 10]:
        selected, final = rows[:horizon], rows[horizon - 1]
        dividends = [r['dividend_per_share'] for r in selected]
        cf = [-a['price']] + dividends
        cf[-1] += final['terminal_price']
        const_cf = [-a['price']] + dividends
        const_cf[-1] += final['constant_starting_multiple_price']
        fair_prices, implied_multiples = {}, {}
        for hurdle in [.08, .10, .12]:
            dividend_pv = sum(v / (1 + hurdle) ** (i + 1) for i, v in enumerate(dividends))
            fair_prices[str(hurdle)] = dividend_pv + final['terminal_price'] / (1 + hurdle) ** horizon
            required_terminal_price = max(0, (a['price'] - dividend_pv) * (1 + hurdle) ** horizon)
            required_equity = required_terminal_price * final['closing_shares'] / 1e7
            required_ev = (required_equity - final['closing_cash'] + final['operating_cash_reserve']
                + final['closing_bank_debt'] + final['future_loss_reserve_at_exit'])
            owner_ebit = final['core_economic_ebit'] + max(0, final['incremental_ebit']) * c['owner_capture_of_positive_incremental_earnings']
            implied_multiples[str(hurdle)] = required_ev / owner_ebit
        horizons[str(horizon)] = {'terminal_price': final['terminal_price'], 'dividends_per_share_total': sum(dividends),
            'irr': irr(cf), 'constant_starting_multiple_irr': irr(const_cf),
            'fair_price_by_required_return': fair_prices, 'required_terminal_owner_ebit_multiple_at_current_price': implied_multiples,
            'terminal_core_revenue': final['core_revenue'], 'terminal_group_revenue': final['group_revenue'],
            'terminal_core_economic_ebit': final['core_economic_ebit'], 'terminal_incremental_ebit': final['incremental_ebit'],
            'closing_debt': final['closing_bank_debt'], 'cumulative_equity_raised': final['cumulative_new_equity_gross'],
            'share_count_increase_percent': (final['closing_shares'] / a['issued_shares'] - 1) * 100,
            'cumulative_core_replacement_capex': sum(r['core_replacement_capex'] for r in selected),
            'cumulative_core_growth_capex': sum(r['core_growth_capex'] for r in selected),
            'cumulative_incremental_capex': final['cumulative_incremental_capex'],
            'cumulative_incremental_operating_losses': sum(max(0, -r['incremental_ebit']) for r in selected),
            'cumulative_total_nwc_investment': final['nwc'] - b['reported_nwc_proxy']}
    return {'annual': rows, 'horizons': horizons}


def main():
    raw = (ROOT / 'assumptions.json').read_bytes()
    a = json.loads(raw)
    results = {k: run_scenario(a, k) for k in a['scenarios']}
    sensitivities = []
    for field, values in [('owner_capture_of_positive_incremental_earnings', [.5049, 1.0]),
                          ('treasury_price_haircut', [0, .40]),
                          ('core_replacement_capex_fraction', [.045]),
                          ('future_cash_award_cost_fraction_core_revenue', [.015])]:
        for value in values:
            alternate = copy.deepcopy(a)
            alternate['common'][field] = value
            out = run_scenario(alternate, 'working')
            sensitivities.append({'field': field, 'value': value, 'working_horizons': out['horizons']})
    reverse_growth = []
    for option_path in ['working', 'failure']:
        for hurdle in [.08, .10, .12]:
            alternate = copy.deepcopy(a)
            if option_path == 'failure':
                for key in ['incremental_revenue', 'incremental_ebit', 'incremental_capex']:
                    alternate['scenarios']['working'][key] = a['scenarios']['failure'][key]
            lo, hi = -.05, .25
            def evaluate_growth(growth):
                alternate['scenarios']['working']['core_growth'] = [growth] * 10
                value = run_scenario(alternate, 'working')['horizons']['10']['irr']
                assert value is not None, 'Reverse-valuation IRR is undefined'
                return value
            low_irr, high_irr = evaluate_growth(lo), evaluate_growth(hi)
            assert low_irr < hurdle < high_irr, 'Reverse-growth target is not bracketed'
            for _ in range(90):
                mid = (lo + hi) / 2
                test = evaluate_growth(mid)
                if test < hurdle:
                    lo = mid
                else:
                    hi = mid
            solved_growth = (lo + hi) / 2
            achieved_irr = evaluate_growth(solved_growth)
            assert abs(achieved_irr - hurdle) < 1e-10, 'Reverse-growth target was not achieved'
            reverse_growth.append({'option_cash_path': option_path, 'hurdle': hurdle,
                'required_constant_core_revenue_cagr': solved_growth, 'achieved_irr': achieved_irr,
                'bracket_endpoint_irrs': [low_irr, high_irr],
                'conditions': 'Working core margin, rent, award, replacement and WC conventions, 12x terminal EBIT. This is conditional reverse valuation, not forecast probability.'})
    output = {'classification': 'UNWEIGHTED_FUNDED_SCENARIOS_NOT_FORECASTS', 'as_of': a['as_of'],
        'assumptions_sha256': hashlib.sha256(raw).hexdigest(), 'python_runtime': platform.python_version(),
        'opening_bridge': opening(a), 'scenarios': results, 'sensitivities': sensitivities,
        'reverse_core_growth_conditions': reverse_growth}
    (ROOT / 'results.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n')
    rows = [r for case in results.values() for r in case['annual']]
    with (ROOT / 'annual_paths.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({'opening': output['opening_bridge'], 'horizons': {k: v['horizons'] for k, v in results.items()}}, indent=2))


if __name__ == '__main__':
    main()
