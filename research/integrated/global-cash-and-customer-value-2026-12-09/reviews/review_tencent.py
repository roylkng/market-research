"""Independently reconstruct declared Tencent cash budgets without author imports.

Run with CPython 3.12.14. Scenario metadata is shared evidence, not independent
business validation. The author calculator is neither imported nor executed.
"""
import argparse
import copy
import csv
import hashlib
import json
import math
import sys
from pathlib import Path


def discount_root(flows):
    """Solve in discount-factor space, independently of the author's rate solver."""
    def present(factor):
        return sum(value * factor ** period for period, value in enumerate(flows))
    low, high = 0.0, 1.0
    while present(high) < 0:
        high *= 2
    for _ in range(180):
        middle = (low + high) / 2
        if present(middle) < 0:
            low = middle
        else:
            high = middle
    return 1 / ((low + high) / 2) - 1


def rebuild(inputs, label, modifications):
    data = copy.deepcopy(inputs)
    a = data['assumptions']
    a.update(modifications.get('assumptions', {}))
    r = data['reported']
    scenario = copy.deepcopy(a['scenarios'][label])
    scenario.update(modifications.get('path', {}))
    fx = data['reference_fx']
    hkd = fx['HKD_per_EUR'] / fx['CNY_per_EUR']
    usd = fx['CNY_per_EUR'] / fx['USD_per_EUR']
    issuance = r['october_notes_cny'] + r['october_notes_usd'] * usd
    cash = (r['september_cash_and_equivalents'] + r['september_term_deposits_and_other_treasury_assets']
            - r['september_noncurrent_term_deposits'] + issuance * (1 - a['october_issue_cost_fraction'])
            - a['post_september_net_cash_use_bridge'] - a['ring_fenced_liquidity_allowance'])
    debt = r['september_bank_debt_current'] + r['september_bank_debt_noncurrent'] + r['september_notes'] + issuance
    gross_shares = r['issued_shares_billion_20261204'] + r['november_outstanding_options_billion'] + r['september_outstanding_awards_billion']
    shares = gross_shares
    if modifications.get('share_convention') == 'issued_only':
        shares = r['issued_shares_billion_20261204']
    elif modifications.get('share_convention') == 'q3_weighted':
        shares = r['q3_diluted_weighted_shares_billion']
    sales_base = r['revenue_fy2025'] - r['revenue_9m2025'] + r['revenue_9m2026']
    ebitda_base = r['adjusted_ebitda_fy2025'] - r['adjusted_ebitda_9m2025'] + r['adjusted_ebitda_9m2026']
    portfolio = r['september_listed_investments_attributable_fair_value'] * a['listed_portfolio_residual_fraction'] + r['september_unlisted_investments_attributable_book_value'] * a['unlisted_portfolio_residual_fraction']
    floor = max(a['operating_cash_reserve_minimum'], sales_base * a['operating_cash_reserve_fraction_of_revenue'])
    equity = gross_shares * data['price_hkd'] / hkd
    multiple = ((equity + debt - max(0, cash - floor) - portfolio) /
                (1 - a['nci_terminal_fraction_of_operating_enterprise_value']) /
                (ebitda_base - sales_base * .01))
    repayments = list(a['older_bond_principal_by_year'])
    repayments[9] = ((r['june_notes_usd_due2036'] + r['tencent_music_notes_usd_due2036'] + r['october_notes_usd_due2036']) * usd
                     + r['june_notes_cny_due2036'] + r['october_notes_cny_due2036'])
    repayments[0] += r['september_bank_debt_current']
    for i in range(1, 5):
        repayments[i] += a['bank_noncurrent_principal_years_2_5_each']
    opening_repayments = repayments[:]
    if modifications.get('accelerate_bank'):
        for i in (2, 3, 4):
            repayments[1] += a['bank_noncurrent_principal_years_2_5_each']
            repayments[i] -= a['bank_noncurrent_principal_years_2_5_each']
    opening = dict(hkd_per_cny=hkd, cny_per_usd=usd, october_debt=issuance,
                   opening_current_available_cash=cash, opening_noncurrent_term_deposit=r['september_noncurrent_term_deposits'],
                   opening_debt=debt, opening_shares=gross_shares, ttm_revenue=sales_base,
                   ttm_adjusted_ebitda=ebitda_base, principal=opening_repayments, portfolio=portfolio,
                   current_analytical_cash_ebitda_multiple=multiple, opening_equity_proxy=equity)
    refinancing = modifications.get('refinancing')
    refi_balance = 0.0
    draws, fees = [0.0] * 10, [0.0] * 10
    refi_end = None
    if refinancing:
        start = refinancing['year'] - 1
        draws[start] = refinancing['principal']
        fees[start] = refinancing['principal'] * refinancing['issue_fee']
        refi_end = refinancing['year'] + refinancing['term_years']
        if refi_end <= 10:
            repayments[refi_end - 1] += refinancing['principal']
    previous_sales = sales_base
    records = []
    failure = None
    for year in range(1, 11):
        i = year - 1
        sales = previous_sales * (1 + scenario['growth_by_year'][i])
        end_shares = shares * (1 + a['future_equity_award_dilution'])
        eb = sales * scenario['cash_ebitda_margin_by_year'][i]
        tax = sales * scenario['cash_operating_tax_fraction']
        capital = max(scenario['cash_capex_budget_by_year'][i], sales * scenario['cash_capex_floor_fraction'])
        content = sales * scenario['media_content_cash_fraction']
        lease = sales * scenario['lease_cash_fraction']
        wc = (sales - previous_sales) * scenario['incremental_working_capital_fraction']
        prep = scenario['net_compute_prepayment_by_year'][i]
        investments = scenario['discretionary_investment_cash_by_year'][i]
        unlevered = eb - tax - capital - content - lease - wc - prep - investments
        spread = refi_balance * (refinancing['coupon'] - a['cash_interest_on_debt']) if refinancing else 0.0
        interest_out = debt * a['cash_interest_on_debt'] + spread
        interest_in = max(0, cash) * a['cash_interest_on_liquidity']
        interest = (interest_in - interest_out) * (1 - a['cash_interest_tax_rate'])
        nci = a['minority_cash_dividend_start'] * sales / sales_base
        owner = unlevered + interest - nci
        deposit = r['september_noncurrent_term_deposits'] if year == a['noncurrent_term_deposit_release_year'] else 0.0
        principal = min(debt, repayments[i])
        other = a['opening_other_claims_payment'] if year == a['other_claims_payment_year'] else 0.0
        available = cash + owner + deposit + draws[i] - fees[i] - principal - other
        reserve = max(a['operating_cash_reserve_minimum'], sales * a['operating_cash_reserve_fraction_of_revenue'])
        next_debt = max(0, repayments[year] - draws[year]) if year < 10 else 0.0
        required = reserve + next_debt
        target = max(a['desired_ordinary_dps_hkd_start'] * (1 + a['desired_dps_growth']) ** i * end_shares / hkd,
                     max(0, owner) * a['desired_payout_fraction_of_positive_owner_cash'])
        distribution = min(target, max(0, available - required))
        closing = available - distribution
        row = dict(scenario=label, year=year, planning_year=2026+year, revenue=sales,
                   growth=scenario['growth_by_year'][i], cash_ebitda_margin=scenario['cash_ebitda_margin_by_year'][i],
                   cash_ebitda=eb, cash_operating_tax=tax, cash_capex=capital, media_content_cash=content,
                   lease_cash=lease, incremental_working_capital=wc, net_new_compute_prepayments=prep,
                   discretionary_investment_cash=investments, unlevered_cash_after_investment=unlevered,
                   cash_interest_paid=interest_out, cash_interest_received=interest_in, net_interest_after_tax=interest,
                   minority_cash_dividends=nci, common_owner_cash_before_principal=owner, cash_begin=cash,
                   noncurrent_deposit_release=deposit, principal_payment=principal, new_borrowing=draws[i],
                   refinancing_issue_fee=fees[i], refinancing_interest_spread=spread, opening_other_claims_payment=other,
                   debt_begin=debt, debt_end=debt-principal+draws[i], shares_begin=shares, shares_end=end_shares,
                   desired_ordinary_distribution=target, ordinary_distribution=distribution,
                   ordinary_hkd_per_share=distribution / end_shares * hkd, cash_end=closing,
                   operating_reserve=reserve, next_year_principal_reserve=next_debt,
                   total_required_reserve=required, reserve_headroom=closing-required)
        records.append(row)
        if available < required - 1e-9:
            failure = dict(year=year, planning_year=2026+year, additional_cash_required=required-available,
                           cash_before_distribution=available, operating_reserve=reserve, next_year_principal_reserve=next_debt)
            break
        cash, debt, shares, previous_sales = closing, row['debt_end'], end_shares, sales
        refi_balance += draws[i]
        if year == refi_end:
            refi_balance -= refinancing['principal']
    horizons = {}
    for horizon in (5, 10):
        if failure and failure['year'] <= horizon:
            horizons[str(horizon)] = dict(status='FUNDING_POLICY_FAILURE', irr=None, reason=failure)
            continue
        end = records[horizon-1]
        g = scenario['terminal_cash_growth']
        revenue = end['revenue'] * (1+g)
        eb = revenue * end['cash_ebitda_margin']
        tax = revenue * scenario['cash_operating_tax_fraction']
        lease = revenue * scenario['lease_cash_fraction']
        content = revenue * scenario['media_content_cash_fraction']
        budget = scenario['cash_capex_budget_by_year'][horizon] if horizon < 10 else 0
        capital = max(end['cash_capex']*(1+g), budget, revenue*scenario['cash_capex_floor_fraction'])
        wc = (revenue-end['revenue']) * scenario['incremental_working_capital_fraction']
        prep = end['net_new_compute_prepayments']*(1+g)
        investment = end['discretionary_investment_cash']*(1+g)
        reserve = max(a['operating_cash_reserve_minimum'], revenue*a['operating_cash_reserve_fraction_of_revenue'])
        reserve_delta = max(0, reserve-end['operating_reserve'])
        fcff = eb-tax-lease-content-capital-wc-prep-investment-reserve_delta
        variants = {}
        for mode in ('funded_cash', 'scenario_cash_ebitda', 'current_analytical_cash_ebitda'):
            terminal_multiple = {'funded_cash': scenario['terminal_cash_multiple'],
                                 'scenario_cash_ebitda': scenario['terminal_core_cash_ebitda_multiple'],
                                 'current_analytical_cash_ebitda': multiple}[mode]
            ev = max(0, fcff)*terminal_multiple if mode == 'funded_cash' else (eb-lease)*terminal_multiple
            nci = ev*a['nci_terminal_fraction_of_operating_enterprise_value']
            surplus = max(0, end['cash_end']-end['operating_reserve'])
            eq = max(0, ev-nci-end['debt_end']+surplus+portfolio)
            per_share = eq/end['shares_end']*hkd
            sale = per_share*(1-data['conventions']['exit_cost'])
            flows = [-data['price_hkd']*(1+data['conventions']['entry_cost'])] + [x['ordinary_hkd_per_share'] for x in records[:horizon]]
            flows[-1] += sale
            term = dict(mode=mode, forward_revenue=revenue, forward_cash_ebitda=eb, forward_cash_tax=tax,
                        forward_content_cash=content, forward_lease_cash=lease, forward_cash_capex=capital,
                        forward_net_compute_prepayment=prep, forward_incremental_working_capital=wc,
                        forward_operating_reserve=reserve, incremental_operating_cash_reserve=reserve_delta,
                        forward_discretionary_investment_cash=investment, forward_funded_unlevered_cash=fcff,
                        terminal_multiple=terminal_multiple, operating_enterprise_value=ev, nci_value_claim=nci,
                        remaining_debt=end['debt_end'], retained_cash_above_reserve=surplus,
                        discounted_investment_portfolio=portfolio, common_equity=eq, terminal_hkd_per_share=per_share)
            variants[mode] = dict(irr=discount_root(flows), terminal=term, cash_flows_hkd_per_share=flows,
                                  net_terminal_receipt_share_of_undiscounted_positive_receipts=sale/sum(flows[1:]),
                                  conditional_max_entry_hkd={str(rate): sum(value/(1+rate)**year for year, value in enumerate(flows[1:], 1))/(1+data['conventions']['entry_cost']) for rate in a['return_sensitivities']})
        horizons[str(horizon)] = dict(status='FUNDED_UNDER_ASSUMPTIONS', variants=variants)
    return dict(opening=opening, rows=records, horizons=horizons, funding_failure=failure,
                completed_annual_rows=len(records)-(failure is not None), partial_failure_row_included=failure is not None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if sys.version_info[:3] != (3, 12, 14):
        raise RuntimeError('Exact CPython3.12.14 required')
    inputs = json.loads((args.case_dir/'inputs.json').read_text())
    author = json.loads((args.case_dir/'results.json').read_text())
    count, largest = 0, 0.0
    def compare(expected, actual, location):
        nonlocal count, largest
        if isinstance(expected, dict):
            for key, value in expected.items():
                compare(value, actual[key], location+'/'+key)
        elif isinstance(expected, list):
            assert len(expected) == len(actual), location
            for index, (left, right) in enumerate(zip(expected, actual)):
                compare(left, right, location+'/'+str(index))
        elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
            difference = abs(expected-actual)
            assert math.isclose(expected, actual, rel_tol=1e-10, abs_tol=1e-8), (location, expected, actual)
            largest = max(largest, difference)
            count += 1
        else:
            assert expected == actual, (location, expected, actual)
    review = {}
    for group in ('paths', 'sensitivities'):
        for name, recorded in author[group].items():
            recovered = rebuild(inputs, recorded['name'], recorded['modifications'])
            compare(recovered, recorded, group+'/'+name)
            review[group+'/'+name] = dict(annual_rows=len(recovered['rows']),
                completed_annual_rows=recovered['completed_annual_rows'], funding_failure=recovered['funding_failure'],
                horizons={h: {mode: variant['irr'] for mode, variant in item.get('variants', {}).items()}
                          for h, item in recovered['horizons'].items()})
    csv_rows = list(csv.DictReader((args.case_dir/'annual-ledger.csv').open()))
    core_rows = [row for path in author['paths'].values() for row in path['rows']]
    assert len(csv_rows) == len(core_rows)
    for i, (saved, modeled) in enumerate(zip(csv_rows, core_rows)):
        assert set(saved) == set(modeled)
        for key, value in modeled.items():
            compare(value, float(saved[key]) if isinstance(value, (int, float)) else saved[key], 'csv/'+str(i)+'/'+key)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    report = dict(status='PASS_WITH_EXPLICIT_SCOPE', runtime=sys.version.split()[0],
        scope='Independent arithmetic reconstruction of shared declared conditions. No author calculator execution, independent market trial or validation of future economics.',
        input_sha256=digest(args.case_dir/'inputs.json'), author_result_sha256=digest(args.case_dir/'results.json'),
        author_calculator_sha256=digest(args.case_dir/'calculate.py'), review_script_sha256=digest(Path(__file__)),
        numerical_comparisons=count, maximum_absolute_difference=largest, csv_rows_checked=len(csv_rows), cases=review,
        semantic_boundaries=['Funding-policy failure is not legal default.', 'Portfolio marks, capex budgets and equity claims remain assumptions.',
        'The fixed current analytical multiple is held constant in the share-denominator-only conditions.',
        'Future new borrowing is charged stated fees and interest, repaid at its modeled maturity and retained in terminal debt until repayment.',
        'Cash, capex payables, compute prepayments, content, leases, NCI and dilution have separate modeled treatments.'],
        independent_market_trial_increment=0, independent_validation_evidence_increment=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n')
    print(json.dumps({k: report[k] for k in ('status','numerical_comparisons','maximum_absolute_difference','csv_rows_checked')}, indent=2))


if __name__ == '__main__':
    main()
