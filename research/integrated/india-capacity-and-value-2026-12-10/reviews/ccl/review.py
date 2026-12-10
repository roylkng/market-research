"""Independent Decimal reconstruction of CCL's matched project choices.

Does not import or invoke the author calculator. Output contains comparisons,
not an extra original-author result copy. Original source verification is an
optional local custody check, recorded in the execution receipt.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import platform
import sys
import traceback

getcontext().prec = 42
ROOT = Path(__file__).resolve().parent
PACKET = ROOT.parent.parent
REPO = ROOT.parents[4]
AUTHOR = PACKET / 'ccl/execution/v1'
D = lambda value: Decimal(str(value))


def money(tonnes, rupees_per_kg):
    return D(tonnes) * D(1000) * D(rupees_per_kg) / D(10000000)


def discount(cash, rate):
    return sum((amount / (1 + D(rate)) ** time for time, amount in enumerate(cash)), D(0))


def solve(function, upper=1000):
    lo, hi = D(0), D(upper)
    assert function(lo) <= 0 <= function(hi)
    for _ in range(135):
        mid = (lo + hi) / 2
        if function(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def reconstruct(inp, *, bridge=False, finance='cash_only', owned_spread=None, bridge_spread=None):
    p, f = inp['project_assumptions'], inp['financing_assumptions']
    years = int(p['horizon_years'])
    owned_spread = D(p['owned_mature_ebitda_per_kg_inr'] if owned_spread is None else owned_spread)
    bridge_spread = D(p['contract_retained_spread_before_fixed_qa_per_kg_inr'] if bridge_spread is None else bridge_spread)
    # Construct the common customer schedule directly, independently of the
    # author's operating_path indexing.
    target = [D(0), D(0), D(1800), D(3600)] + [D(5100)] * (years - 3)
    owned = list(target)
    contracted = [D(0)] * (years + 1)
    start = 2
    if bridge:
        start = 3
        owned = [D(0), D(0), D(0), D(1800), D(3600)] + [D(5100)] * (years - 4)
        for year in (2, 3, 4):
            contracted[year] = target[year] - owned[year]
    assert all(owned[y] + contracted[y] == target[y] for y in range(years + 1))
    raw_rate = D(p['raw_material_per_finished_kg_inr'])
    process_rate = D(p['variable_processing_per_kg_inr'])
    fixed = D(p['owned_fixed_cash_cost_cr'])
    contribution_rate = owned_spread + fixed / money(5100, 1)
    selling_rate = raw_rate + process_rate + contribution_rate
    purchase_rate = selling_rate - bridge_spread
    assert purchase_rate > 0
    cost = D(p['plant_initial_cost_cr']) * (1 + D(p['delayed_plant_cost_inflation_one_year']) if bridge else D(1))
    wc_parts, deposits = [], []
    for year in range(years + 1):
        raw_cash = money(owned[year], raw_rate)
        conversion_cash = money(owned[year], process_rate) + (fixed if owned[year] else 0)
        contract_cash = money(contracted[year], purchase_rate)
        parts = {
            'owned_raw_inventory_cr': raw_cash * D(p['owned_raw_inventory_days']) / 365,
            'owned_finished_wip_inventory_cr': (raw_cash + conversion_cash) * D(p['owned_wip_and_finished_days']) / 365,
            'owned_supplier_advances_cr': raw_cash * D(p['owned_supplier_advance_days']) / 365,
            'owned_receivables_cr': money(owned[year], selling_rate) * D(p['customer_credit_days']) / 365,
            'owned_supplier_payables_cr': raw_cash * D(p['owned_raw_supplier_credit_days']) / 365,
            'contract_inventory_cr': contract_cash * D(p['contract_finished_inventory_days']) / 365,
            'contract_receivables_cr': money(contracted[year], selling_rate) * D(p['customer_credit_days']) / 365,
            'contract_payables_cr': contract_cash * D(p['contract_supplier_credit_days']) / 365}
        parts['working_capital_cr'] = sum((v for k, v in parts.items() if k not in ('owned_supplier_payables_cr', 'contract_payables_cr')), D(0)) - parts['owned_supplier_payables_cr'] - parts['contract_payables_cr']
        wc_parts.append(parts)
        deposits.append(D(p['contract_refundable_deposit_cr']) if contracted[year] else D(0))
    balances = [row['working_capital_cr'] for row in wc_parts] + [D(0)]
    deposits.append(D(0))
    wc_ratio = D(f['conditional_wc_draw_fraction']) if finance != 'cash_only' else D(0)
    term_ratio = D(f['conditional_plant_loan_fraction']) if finance == 'conditional_wc_and_plant' else D(0)
    term_loan_total = cost * term_ratio
    term_installment = term_loan_total / D(f['plant_principal_equal_instalments'])
    term_debt = D(0)
    wc_debt = D(0)
    rows, cash = [], []
    for time in range(years + 1):
        cash_owner = money(owned[time], contribution_rate) - (fixed if owned[time] else 0)
        cash_contract = money(contracted[time], bridge_spread) - (D(p['contract_fixed_qa_cash_cost_cr']) if contracted[time] else 0)
        qualification = D(p['contract_qualification_cash_cost_cr']) if bridge and time == 1 else D(0)
        depreciation = cost / D(p['depreciation_years']) if owned[time] else D(0)
        sustaining = cost * D(p['annual_sustaining_capex_fraction']) if owned[time] else D(0)
        if owned[time] and time == 12:
            sustaining += D(p['additional_replacement_cash_year12_cr'])
        payment = cost / 2 if time in ((1, 2) if bridge else (0, 1)) else D(0)
        interest = (term_debt + wc_debt) * D(f['interest_rate'])
        taxable = cash_owner + cash_contract - qualification - depreciation - interest
        tax = max(D(0), taxable) * D(p['tax_rate'])
        wc_change = balances[time + 1] - balances[time]
        deposit_change = deposits[time + 1] - deposits[time]
        if time == years:
            wc_change = -balances[time] * D(p['working_capital_recovery_fraction'])
            deposit_change = -deposits[time] * D(p['working_capital_recovery_fraction'])
        term_draw = payment * term_ratio
        principal = term_installment if start <= time < start + int(f['plant_principal_equal_instalments']) else D(0)
        wc_target = balances[time + 1] * wc_ratio
        wc_change_debt = wc_target - wc_debt
        term_debt += term_draw - principal
        wc_debt = wc_target
        salvage = D(p['plant_cash_salvage_at_common_horizon_cr']) if time == years else D(0)
        decommission = D(p['cash_decommissioning_cost_cr']) if time == years else D(0)
        equity = cash_owner + cash_contract - qualification - tax - interest - sustaining - payment - wc_change - deposit_change + term_draw + wc_change_debt - principal + salvage - decommission
        row = {'time': time, 'customer_target_tonnes': target[time], 'owned_tonnes': owned[time], 'contract_tonnes': contracted[time],
               'owned_ebitda_cr': cash_owner, 'contract_ebitda_cr': cash_contract, 'qualification_cost_cr': qualification,
               'depreciation_cr': depreciation, 'tax_cr': tax, 'interest_cr': interest, 'sustaining_capex_cr': sustaining,
               'plant_capex_cr': payment, 'working_capital_change_for_next_year_cr': wc_change,
               'deposit_change_for_next_year_cr': deposit_change, 'new_term_loan_cr': term_draw,
               'working_capital_debt_change_cr': wc_change_debt, 'term_principal_paid_cr': principal,
               'closing_term_debt_cr': term_debt, 'closing_wc_debt_cr': wc_debt, 'equity_cash_cr': equity}
        if time:
            row.update(wc_parts[time])
        rows.append(row)
        cash.append(equity)
    assert abs(term_debt) < D('1e-30') and wc_debt == 0
    assert abs(sum((row['working_capital_change_for_next_year_cr'] for row in rows), D(0))) < D('1e-30')
    cumulative = D(0)
    peak = D(0)
    for amount in cash:
        cumulative += amount
        peak = max(peak, -cumulative)
    return {'rows': rows, 'cash': cash, 'npv': {str(rate): discount(cash, rate) for rate in p['discount_rates']},
            'peak_parent_need': peak, 'mature_wc': balances[4 if not bridge else 5], 'delivered_tonnes': sum(target),
            'gross_term_advances': sum((row['new_term_loan_cr'] for row in rows), D(0)),
            'term_principal_paid': sum((row['term_principal_paid_cr'] for row in rows), D(0)),
            'gross_wc_advances': sum((max(D(0), row['working_capital_debt_change_cr']) for row in rows), D(0)),
            'wc_principal_paid': -sum((min(D(0), row['working_capital_debt_change_cr']) for row in rows), D(0)),
            'total_interest': sum((row['interest_cr'] for row in rows), D(0))}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def numeric(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, list):
        return [numeric(x) for x in value]
    if isinstance(value, dict):
        return {k: numeric(v) for k, v in value.items()}
    return value


def perform_review():
    inp = json.loads((AUTHOR / 'input.json').read_text())
    result = json.loads((AUTHOR / 'results.json').read_text())
    csv_rows = list(csv.DictReader((AUTHOR / 'annual-paths.csv').open()))
    mismatches, deltas, checks, summaries = [], [], 0, []

    def compare(label, actual, expected, tolerance=D('0.00000001')):
        nonlocal checks
        checks += 1
        difference = abs(D(actual) - D(expected))
        deltas.append(difference)
        if difference > tolerance:
            mismatches.append({'field': label, 'review': str(actual), 'author': str(expected), 'difference': str(difference)})

    for bridge in (False, True):
        name = 'bridge_three_years_then_own' if bridge else 'build_now'
        for financing in ('cash_only', 'conditional_wc_only', 'conditional_wc_and_plant'):
            own = reconstruct(inp, bridge=bridge, finance=financing)
            pool = result['strategies'] if financing == 'cash_only' else result['conditional_financing']
            published = next(x for x in pool if x['strategy'] == name and x['financing'] == financing)
            for rate, amount in own['npv'].items():
                compare(name + '/' + financing + '/npv/' + rate, amount, published['npv_cr'][rate])
            compare(name + '/' + financing + '/peak_parent', own['peak_parent_need'], published['peak_cumulative_parent_cash_need_cr'])
            compare(name + '/' + financing + '/wc', own['mature_wc'], published['max_wc_balance_cr'])
            compare(name + '/' + financing + '/term_principal', own['term_principal_paid'], published['total_principal_cr'])
            compare(name + '/' + financing + '/interest', own['total_interest'], published['total_interest_cr'])
            compare(name + '/' + financing + '/WC_principal_repaid', own['wc_principal_paid'], own['gross_wc_advances'])
            compare(name + '/' + financing + '/term_principal_repaid', own['term_principal_paid'], own['gross_term_advances'])
            for row in own['rows']:
                published_row = next(x for x in csv_rows if x['strategy'] == name and x['financing'] == financing and int(x['time']) == row['time'])
                for field, value in row.items():
                    compare(name + '/' + financing + '/' + str(row['time']) + '/' + field, value, published_row[field])
            summaries.append({'strategy': name, 'financing': financing, **{k: v for k, v in own.items() if k not in ('rows', 'cash')}})

    thresholds = []
    for published in result['bridge_indifference_thresholds']:
        rate, spread = published['discount_rate'], published['owner_ebitda_per_kg_inr']
        immediate = reconstruct(inp, owned_spread=spread)['npv'][str(rate)]
        threshold = solve(lambda fee: reconstruct(inp, bridge=True, owned_spread=spread, bridge_spread=fee)['npv'][str(rate)] - immediate, upper=500)
        compare('bridge_threshold/' + str(rate) + '/' + str(spread), threshold, published['bridge_spread_needed_to_match_build_now_inr'])
        thresholds.append({'discount_rate': rate, 'owned_spread': spread, 'contract_spread_at_indifference': threshold})
    zero_npv = []
    for published in result['owned_zero_npv_thresholds']:
        rate = published['discount_rate']
        value = solve(lambda spread: reconstruct(inp, owned_spread=spread)['npv'][str(rate)])
        compare('owned_zero_npv/' + str(rate), value, published['owned_ebitda_per_kg_for_zero_npv_inr'])
        zero_npv.append({'discount_rate': rate, 'owned_spread_for_zero_npv': value})

    # An independent positive countercase is checked rather than relying only
    # on the two negative central project values.
    favorable = {}
    for bridge in (False, True):
        name = 'bridge_three_years_then_own' if bridge else 'build_now'
        value = reconstruct(inp, bridge=bridge, owned_spread=300)['npv']['0.1']
        expected = next(x for x in result['margin_grid'] if x['strategy'] == name and x['owner_mature_ebitda_per_kg_inr'] == 300 and x['contract_spread_before_fixed_qa_inr'] == 60)
        compare('favorable/' + name, value, expected['npv_cr']['0.1'])
        favorable[name] = value

    group = inp['reported_group']
    policy = inp['diagnostic_assumptions']
    diagnostic = 2 * (D(group['h1_cfo_cr']) - D(group['h1_wc_release_cr']) + D(group['h1_cash_tax_cr']) - (D(group['h1_pbt_cr']) - D(group['h1_fx_gain_cr'])) * D(policy['tax_rate']) - D(group['h1_cash_finance_cr']) - D(group['h1_lease_principal_cr']) - D(group['h1_employee_award_charge_cr'])) - D(policy['annual_sustaining_capex_cr'])
    compare('group_pre_growth_pre_principal_diagnostic', diagnostic, result['group_diagnostic_pre_growth_pre_principal_cash_cr'])
    price = inp['price']
    equity_value = D(price['close_inr']) * D(price['issued_shares']) / D(10000000)
    compare('market_cap', equity_value, result['market_cap_cr'])
    reverse = []
    for costs in (False, True):
        # At growth=discount=10%, ten annual dividends have a PV factor10.
        # Terminal20x adds20, or19.9 after0.5%exitcost. Entrycost is separate.
        numerator = equity_value * (D('1.005') if costs else D(1))
        denominator = D(10) + D(20) * (D('.995') if costs else D(1))
        required = numerator / denominator
        expected = next(x for x in result['group_reverse_cash'] if x['horizon'] == 10 and x['cash_growth'] == .1 and x['investor_return'] == .1 and x['terminal_multiple'] == 20 and x['dealing_costs_included'] == costs)
        compare('reverse_owner_cash/' + str(costs), required, expected['required_starting_fully_funded_owner_cash_cr'])
        reverse.append({'costs': costs, 'starting_fully_funded_owner_cash': required})
    return numeric({'status': 'PASS' if not mismatches else 'FAIL', 'independent_method': 'Decimal cash and balance reconstruction, no author calculator import or replay',
                    'comparison_count': checks, 'maximum_absolute_difference': max(deltas), 'mismatches': mismatches,
                    'reviewed_paths': summaries, 'bridge_thresholds': thresholds, 'owned_zero_npv': zero_npv,
                    'favorable_owned_300_per_kg_npv_at_10pct': favorable,
                    'group_cash_diagnostic_before_growth_and_principal': diagnostic, 'group_reverse_cash': reverse,
                    'source_input_hashes': {str(path.relative_to(REPO)): sha(path) for path in (AUTHOR / 'input.json', AUTHOR / 'calculate.py', AUTHOR / 'results.json', AUTHOR / 'annual-paths.csv', PACKET / 'ccl/capture-receipts.json')},
                    'semantic_findings': [
                        'The two core strategies each deliver92100tonnes on a common20year calendar. Three contract years are needed to preserve that delivery under the delayed owned ramp.',
                        'Tonnes multiplied by1000kg and rupees perkg divided by10millionrupees per crore is the correct unit conversion. Mature owned workingcapital160.8106849cr includes raw, WIP/finished goods, supplier advances and full receivables less raw payables.',
                        'Funding workingcapital one period before use is applied consistently. Full recovery at the final horizon and full repayment of both debt types are included.',
                        'total_principal_cr means term principal only. Separate negative WC debt changes fully repay WC advances. Schema note resolves the label without changing historical output.',
                        'Financing cases retain comparison discount rates despite leverage. Their higher equity NPVs are not a standalone risk-adjusted demonstration that borrowing creates enterprise value.',
                        'Owned-spread sensitivity changes selling price with raw and processing costs fixed. It is not a pure manufacturing-efficiency change, and receivables move accordingly.',
                        'The two-year stop option is a smaller finite opportunity and cannot substitute for matching92100tonnes. Zero salvage, tax rules, preproduction costs and100percentWC recovery remain scenario assumptions.',
                        'At300rupees perkg the owned project is positive. A negative working project does not establish that all CCL capacity or the stock is unattractive.',
                        'No primary source establishes the hypothetical project price, margins or finance terms. Rating credit headroom does not establish plant-loan permission.',
                        'The408.729crgroup diagnostic is before growth and principal. It is not equivalent to the445.7171cr fully funded starting cash required by the specified priced illustration.'
                    ]})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'execution/v1')
    parser.add_argument('--check-originals', action='store_true')
    args = parser.parse_args()
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    args.output_dir.mkdir(parents=True, exist_ok=False)
    started = dt.datetime.now(dt.UTC).isoformat()
    source_checks = []
    if args.check_originals:
        for source in json.loads((PACKET / 'ccl/capture-receipts.json').read_text()):
            path = REPO / source['source_path']
            source_checks.append({'path': source['source_path'], 'matches': path.exists() and sha(path) == source['sha256'], 'expected_sha256': source['sha256']})
    error = None
    try:
        result = perform_review()
    except Exception:
        error = traceback.format_exc()
        result = {'status': 'REVIEW_EXECUTION_FAILED', 'error': error}
    out = args.output_dir / 'review-results.json'
    out.write_text(json.dumps(result, indent=2) + '\n')
    (args.output_dir / 'stderr.txt').write_text(error or '')
    receipt = {'started_at_utc': started, 'finished_at_utc': dt.datetime.now(dt.UTC).isoformat(),
               'runtime': sys.version, 'platform': platform.platform(), 'argv': sys.argv,
               'calculator_path': str(Path(__file__).resolve().relative_to(REPO)), 'calculator_sha256': sha(Path(__file__)),
               'review_result_sha256': sha(out), 'original_source_checks': source_checks,
               'return_code': 0 if result['status'] == 'PASS' and all(x['matches'] for x in source_checks) else 1,
               'scope': 'One independent dependent-scenario review invocation. No author replay. No additional market observation or FDR test.'}
    (args.output_dir / 'run-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'comparisons': result.get('comparison_count'), 'maximum_difference': result.get('maximum_absolute_difference'), 'source_files_checked': len(source_checks)}))
    raise SystemExit(receipt['return_code'])


if __name__ == '__main__':
    main()
