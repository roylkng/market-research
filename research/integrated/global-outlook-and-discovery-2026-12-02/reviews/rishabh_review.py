#!/usr/bin/env python3
"""Dependent independent-review arithmetic for Rishabh, standard library only.

This deliberately preserves the published entry EBITDA multiple and applies
additional hypothetical terminal claims. It is NOT a fully reconciled fair-value
correction, an observed NCI price, or a new independent market trial.

Evaluates the baseline in memory. Never writes into the author's lane.
"""

import csv
import hashlib
import io
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'rishabh'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ns = runpy.run_path(str(BASE / 'calculate.py'))
    inputs = json.loads((BASE / 'inputs.json').read_text())
    result, rows = ns['evaluate'](inputs)
    assert ns['dump'](result) == (BASE / 'results.json').read_text()
    csv_buffer = io.StringIO(newline='')
    writer = csv.DictWriter(csv_buffer, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    assert csv_buffer.getvalue() == (BASE / 'annual.csv').read_text()
    for case in result['scenarios'].values():
        for horizon in case['horizons'].values():
            for convention in horizon.values():
                if convention['funded']:
                    rate = convention['irr']
                    npv = sum(cf / (1 + rate) ** t for t, cf in enumerate(convention['cash_flows_per_share_after_costs']))
                    assert abs(npv) < 1e-6
    p = ns['path'](inputs, 'working')
    tests = []
    for horizon in (5, 10):
        terminal = ns['terminal'](inputs, p, horizon, 'entry_adjusted_ebitda_multiple')
        multiple = terminal['multiple']
        nci_multiple = inputs['common_assumptions']['terminal_owner_cash_multiple']
        # This is a terminal-only claim budget on NEXT-period recurring cash.
        # It does not redefine current EV, current EBITDA, legal minority
        # ownership, or future reported lease liabilities.
        rent_claim = multiple * terminal['terminal_cash_lease']
        nci_claim = nci_multiple * terminal['terminal_nci_cash']
        grant_divisor = 1 + multiple * terminal['post_horizon_annual_grant_fraction']
        equity_reduction = (rent_claim + nci_claim) / grant_divisor
        shares = p['rows'][horizon - 1]['ending_shares']
        per_share_reduction = equity_reduction * 1e7 / shares
        flows = terminal['cash_flows_per_share_after_costs'].copy()
        flows[-1] -= per_share_reduction * (1 - inputs['common_assumptions']['exit_cost_fraction'])
        tests.append({
            'horizon_years': horizon,
            'baseline_convention': 'entry_adjusted_ebitda_multiple',
            'baseline_irr': terminal['irr'],
            'entry_multiple_held_unchanged': multiple,
            'next_period_cash_lease': terminal['terminal_cash_lease'],
            'hypothetical_lease_claim_before_grants': rent_claim,
            'next_period_modeled_nci_cash': terminal['terminal_nci_cash'],
            'nci_claim_capitalization_multiple': nci_multiple,
            'hypothetical_nci_claim_before_grants': nci_claim,
            'continuing_grant_divisor': grant_divisor,
            'terminal_equity_reduction_cr': equity_reduction,
            'terminal_share_count': shares,
            'terminal_per_share_reduction_before_exit_cost': per_share_reduction,
            'illustrative_haircut_irr': ns['irr'](flows),
            'cash_flows_after_entry_and_exit_costs': flows,
        })
    out = {
        'classification': 'DEPENDENT_REVIEW_SENSITIVITY_NOT_BASELINE_REVISION',
        'reviewer': 'Pricol lane agent independently reviewing Rishabh lane',
        'baseline_model_version': inputs['model_version'],
        'reference_python': '3.12.14',
        'reviewed_baseline_sha256': {name: sha(BASE / name) for name in ('calculate.py', 'inputs.json', 'results.json', 'annual.csv')},
        'convention': 'Hold published entry analytical EV/adjusted-EBITDA multiple fixed. From the terminal numerator deduct that multiple times next-period lease cash and 25 times modeled next-period NCI cash, then retain the original continuing-grant divisor, shares and exit costs.',
        'limits': [
            'Hypothetical terminal-only claim budget, not independently valued legal NCI or lease claims',
            'Current entry EV and EBITDA have not been converted to the same parent cash-rent basis',
            'The principal owner-cash baseline already charges NCI and renewing leases',
            'No inference that the EBITDA sensitivity is an independently reconciled fair value',
            'No probabilities, forecasts, portfolio action or additional market trials',
        ],
        'reproduction': {'baseline_results_exact_match': True, 'annual_csv_exact_match': True, 'annual_rows': len(rows), 'irr_npvs_recomputed': True},
        'probes': tests,
        'independent_market_trials_added': 0,
        'investment_validation_evidence_added': 0,
    }
    (ROOT / 'rishabh-review-results.json').write_text(json.dumps(out, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'baseline_version': inputs['model_version'], 'rows_verified': len(rows), 'probes': [{'years': t['horizon_years'], 'baseline_irr': t['baseline_irr'], 'haircut_irr': t['illustrative_haircut_irr']} for t in tests]}, indent=2))


if __name__ == '__main__':
    main()
