"""Independent fixed-receipt price review. No author implementation is imported.

This reconstructs investor IRR by discounted-cash-flow root solving, verifies the
preserved prior result bytes, and checks all output rows against their source.
It does not validate the operating assumptions or future investment outcome.
"""
import argparse
import hashlib
import json
import math
import platform
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rate_from_cash(initial, terminal, years):
    low, high = -0.99, 4.0
    for _ in range(180):
        midpoint = (low + high) / 2
        present = terminal / (1 + midpoint) ** years
        if present > initial:
            low = midpoint
        else:
            high = midpoint
    return (low + high) / 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-dir', type=Path, required=True)
    parser.add_argument('--prior-results', type=Path, required=True)
    parser.add_argument('--price-rows', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert platform.python_version() == '3.12.14'
    inputs = json.loads((args.case_dir / 'inputs.json').read_text())
    author = json.loads((args.case_dir / 'results.json').read_text())
    prior = json.loads(args.prior_results.read_text())
    local_prior = args.case_dir / inputs['inherited_results_path']
    assert local_prior.read_bytes() == args.prior_results.read_bytes()
    assert digest(args.prior_results) == inputs['inherited_sha256']
    price_packet = json.loads(args.price_rows.read_text())
    rows = [r for r in price_packet['rows'] if r['TckrSymb'] == 'RATEGAIN' and r['SctySrs'] == 'EQ']
    assert len(rows) == 1 and rows[0] == inputs['price_row']
    assert rows[0]['ISIN'] == 'INE0CLI01024'
    assert rows[0]['TradDt'] == inputs['price_date'] == '2026-12-09'
    assert float(rows[0]['ClsPric']) == inputs['price'] == author['price']
    assert price_packet['source_sha256'] == inputs['price_original_sha256']
    assert inputs['entry_cost_rate'] == prior['common']['entry_cost_rate']
    differences = []
    checks = []

    def compare(actual, expected, label):
        difference = abs(actual - expected)
        assert math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-10), label
        differences.append(difference)

    lookup = {(r['family'], r['case'], r['years']): r for r in author['horizon_rows']}
    assert len(lookup) == len(author['horizon_rows']) == 24
    for family in ('cases', 'sensitivities'):
        for name, case in prior[family].items():
            for horizon, old in case['horizons'].items():
                years = int(horizon)
                row = lookup[(family, name, years)]
                terminal = old['net_exit_cash_per_share']
                initial = float(rows[0]['ClsPric']) * (1 + prior['common']['entry_cost_rate'])
                independent_irr = rate_from_cash(initial, terminal, years)
                compare(row['new_cagr'], independent_irr, name + ' IRR')
                compare(row['old_cagr'], rate_from_cash(old['entry_cash_per_share'], terminal, years), name + ' prior IRR')
                compare(row['unchanged_net_exit_cash_per_share'], terminal, name + ' terminal receipt')
                compare(row['entry_cash_per_share'], initial, name + ' initial cost')
                compare(row['unchanged_funding_equity_cr'], old['funding_equity_total'], name + ' fixed rescue funding')
                compare(row['fixed_share_count_including_hypothetical_rescue_cr'], case['annual'][years - 1]['ending_shares_cr'], name + ' shares')
                for rate, field in ((.10, 'reverse_price_10pct'), (.12, 'reverse_price_12pct'), (.15, 'reverse_price_15pct')):
                    reference = terminal / ((1 + rate) ** years * (1 + prior['common']['entry_cost_rate']))
                    compare(row[field], reference, name + ' entry reference')
                compare(row['price_cushion_to_12pct_reference_inr'], row['reverse_price_12pct'] - inputs['price'], name + ' INR cushion')
                compare(row['price_cushion_to_12pct_reference_fraction'], (row['reverse_price_12pct'] - inputs['price']) / inputs['price'], name + ' relative cushion')
                compare(row['exit_owner_cash_multiple'], old['exit_owner_cash_multiple'], name + ' exit convention')
                checks.append({'family': family, 'case': name, 'years': years, 'independent_irr': independent_irr})
    report = {
        'status': 'PASS_INDEPENDENT_NUMERICAL_RECONSTRUCTION',
        'runtime': platform.python_version(),
        'source_prior_sha256': digest(args.prior_results),
        'author_results_sha256': digest(args.case_dir / 'results.json'),
        'inputs_sha256': digest(args.case_dir / 'inputs.json'),
        'price_rows_sha256': digest(args.price_rows),
        'horizon_rows': len(checks),
        'numeric_comparisons': len(differences),
        'maximum_absolute_difference': max(differences),
        'row_checks': checks,
        'scope': 'Independent discounted-cash-flow solve and exact inherited-source/price identity. No operating model rerun, cash roll-forward, calibrated probability or empirical investment validation.',
        'independent_market_trial_increment': 0,
        'independent_validation_evidence_increment': 0,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'row_checks'}, indent=2))


if __name__ == '__main__':
    main()
