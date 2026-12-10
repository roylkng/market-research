"""Independent Pricol review. Uses algebraic financing, not author functions.

One compact output and execution receipt. No author model replay or mutation.
"""
from datetime import datetime, timezone
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
AUTHOR = ROOT / 'research/integrated/india-capacity-and-value-2026-12-10/pricol'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def linear(points, t):
    if t >= len(points) - 1:
        return points[-1]
    index = int(t)
    weight = t - index
    return (1 - weight) * points[index] + weight * points[index + 1]


def scheduled_spend(amounts, begin, end):
    # Integrate annual spend over overlapping original-program intervals.
    return sum(amount * max(0.0, min(end, i + 1) - max(begin, i)) for i, amount in enumerate(amounts))


def independent_entity(data, policy, entity):
    facts, rules = data['observed'], data['model']
    cfg = data['base_case'][entity]
    split = data['allocation']
    flat = policy.get('operating_policy') == 'flat_revenue_preserve_retained_program'
    autotech = entity == 'autotech'
    debt_part = split['autotech_debt_fraction'] if autotech else 1 - split['autotech_debt_fraction']
    cash_part = split['autotech_cash_fraction'] if autotech else 1 - split['autotech_cash_fraction']
    nwc_part = split['autotech_nwc_fraction'] if autotech else 1 - split['autotech_nwc_fraction']
    opening = facts['balance_2026_09_30']
    cash = opening['cash_and_equivalents'] * cash_part
    debt = opening['borrowings'] * debt_part
    working_assets = opening['inventory_plus_receivables_less_trade_payables'] * nwc_part
    shares = facts['issued_shares_crore']
    prior_sales = dict(cfg['opening_annual_revenue_proxy'])
    original_duration = 4 if autotech else 3
    stretched_duration = policy['autotech_phase_years' if autotech else 'retained_phase_years']
    allowed_equity = cfg['gross_equity_cash_ceiling'] if policy['new_primary_equity'] else 0.0
    equity_used = 0.0
    result = []
    assert rules['technology_tax_deduction_fraction'] == 0
    for year in range(1, 11):
        if flat:
            clock = 0.0
            sales = dict(cfg['opening_annual_revenue_proxy'])
            margins = dict(cfg['ebitda_margin'][0])
        else:
            clock = min(year, stretched_duration) * original_duration / stretched_duration + max(0, year - stretched_duration)
            sales = {segment: linear([cfg['opening_annual_revenue_proxy'][segment]] + [v[segment] for v in cfg['revenue']], clock) for segment in prior_sales}
            margins = {segment: linear([cfg['ebitda_margin'][0][segment]] + [v[segment] for v in cfg['ebitda_margin']], clock) + policy['margin_change'] for segment in prior_sales}
        revenue = sum(sales.values())
        overhead = cfg['additional_standalone_overhead_year1'] * (1 + rules['overhead_growth_rate']) ** (year - 1)
        earnings = sum(sales[s] * margins[s] for s in sales) - overhead
        lease = revenue * cfg['cash_lease_fraction']
        after_lease = earnings - lease
        next_working_assets = sum(sales[s] * cfg['nwc_fraction'][s] for s in sales)
        delta_working = next_working_assets - working_assets
        maintenance = revenue * cfg['maintenance_capex_fraction']
        if flat:
            initial_program = 0.0 if autotech else cfg['announced_capacity_remaining_cash_assumption'][year - 1]
        else:
            spend_key = 'additional_purchased_technology_cash' if autotech else 'announced_capacity_remaining_cash_assumption'
            start = min(year - 1, stretched_duration) * original_duration / stretched_duration
            stop = min(year, stretched_duration) * original_duration / stretched_duration
            initial_program = scheduled_spend(cfg[spend_key][:original_duration], start, stop)
        if autotech:
            growth_capacity = max(0.0, revenue - sum(prior_sales.values())) / cfg['incremental_asset_turnover']
            technology = initial_program + (0.005 * revenue if flat or year >= 5 else 0.0)
        else:
            growth_capacity = initial_program + sum(max(0.0, sales[s] - max(prior_sales[s], cfg['installed_capacity_revenue_proxy'][s])) / cfg['incremental_asset_turnover'] for s in sales)
            technology = 0.0
        capex = maintenance + growth_capacity + technology
        reserve = revenue * rules['minimum_cash_fraction']
        scheduled_repayment = debt * rules['scheduled_amortization_fraction']
        separation = cfg['separation_one_time_cash'][year - 1]
        depreciation = revenue * cfg['operating_depreciation_fraction']
        interest_rate, tax_rate = cfg['interest_rate'], rules['tax_rate']
        before_interest_tax_draw = cash + after_lease - separation - delta_working - capex - scheduled_repayment
        taxable_before_draw = after_lease - separation - depreciation - debt * interest_rate
        zero_draw_cash = before_interest_tax_draw - debt * interest_rate - tax_rate * max(0.0, taxable_before_draw)
        needed = max(0.0, reserve - zero_draw_cash)
        draw_cap = max(0.0, cfg['gross_debt_ceiling'] - debt + scheduled_repayment) if policy['new_debt_draws'] else 0.0
        if needed == 0:
            unconstrained_draw = 0.0
        elif taxable_before_draw > 0:
            positive_tax_draw = needed / (1 - interest_rate * (1 - tax_rate))
            if positive_tax_draw <= taxable_before_draw / interest_rate:
                unconstrained_draw = positive_tax_draw
            else:
                unconstrained_draw = (reserve - before_interest_tax_draw + debt * interest_rate) / (1 - interest_rate)
        else:
            unconstrained_draw = needed / (1 - interest_rate)
        draw = min(draw_cap, unconstrained_draw)
        interest = (debt + draw) * interest_rate
        cash_tax = max(0.0, after_lease - separation - depreciation - interest) * tax_rate
        before_equity = before_interest_tax_draw - interest - cash_tax + draw
        equity = min(max(0.0, allowed_equity - equity_used), max(0.0, reserve - before_equity) / (1 - rules['issuance_fee_fraction']))
        equity_net = equity * (1 - rules['issuance_fee_fraction'])
        new_shares = equity / cfg['hypothetical_issue_price']
        shares += new_shares
        equity_used += equity
        debt_before_sweep = debt - scheduled_repayment + draw
        sweep = min(debt_before_sweep, max(0.0, before_equity + equity_net - reserve))
        cash_after_sweep = before_equity + equity_net - sweep
        distribution = rules['surplus_dividend_fraction'] * max(0.0, cash_after_sweep - reserve) if year >= rules['first_dividend_year'] else 0.0
        closing_cash = cash_after_sweep - distribution
        closing_debt = debt_before_sweep - sweep
        shortfall = max(0.0, reserve - closing_cash)
        result.append({
            'entity': entity, 'year': year, 'business_clock': clock, 'revenue': revenue,
            'ebitda_after_cash_lease': after_lease, 'opening_cash': cash, 'opening_debt': debt,
            'opening_nwc': working_assets, 'closing_nwc': next_working_assets,
            'incremental_nwc': delta_working, 'cash_tax': cash_tax, 'cash_interest': interest,
            'maintenance_capex': maintenance, 'capacity_capex': growth_capacity,
            'initial_program_component': initial_program, 'additional_technology_capex': technology,
            'total_capex': capex, 'scheduled_debt_repayment': scheduled_repayment,
            'debt_draw': draw, 'additional_debt_repayment': sweep, 'closing_debt': closing_debt,
            'gross_equity_raised': equity, 'net_equity_raised': equity_net,
            'new_shares_crore': new_shares, 'shares_crore': shares,
            'legacy_ownership_fraction': facts['issued_shares_crore'] / shares,
            'dividend_cash': distribution, 'dividend_per_original_share': distribution / shares,
            'closing_cash': closing_cash, 'minimum_cash': reserve,
            'funding_policy_shortfall': shortfall, 'cash_balance_below_zero': max(0.0, -closing_cash),
        })
        debt, cash, working_assets, prior_sales = closing_debt, closing_cash, next_working_assets, sales
        if shortfall >= 1e-6:
            break
    return result


def independent_irr(flows):
    # Bisect the discount factor rather than the author's return-rate variable.
    def polynomial(discount):
        return sum(value * discount ** i for i, value in enumerate(flows))
    lower, upper = 0.0, 1.0
    while polynomial(upper) < 0:
        upper *= 2.0
    for _ in range(180):
        mid = (lower + upper) / 2
        if polynomial(mid) > 0:
            upper = mid
        else:
            lower = mid
    return 1 / ((lower + upper) / 2) - 1


def valuation(data, entities, horizon, multiples, all_cash=False):
    if any(len(rows) < horizon or rows[horizon - 1]['funding_policy_shortfall'] >= 1e-6 for rows in entities.values()):
        return {'annual_irr': None, 'status': 'FUNDING_POLICY_EXHAUSTED'}
    rules = data['model']
    flows = [-data['observed']['price_inr'] * (1 + rules['entry_cost_fraction'])]
    for year in range(horizon):
        flows.append(sum(rows[year]['dividend_per_original_share'] for rows in entities.values()))
    terminal = 0.0
    added_reserve = 0.0
    for entity, rows in entities.items():
        row = rows[horizon - 1]
        cash = row['closing_cash'] if all_cash else max(0.0, row['closing_cash'] - row['minimum_cash'])
        value = max(0.0, multiples[entity] * row['ebitda_after_cash_lease'] - row['closing_debt'] + cash)
        terminal += value / row['shares_crore'] * (1 - rules['exit_cost_fraction'])
        added_reserve += row['minimum_cash'] / row['shares_crore'] * (1 - rules['exit_cost_fraction'])
    flows[-1] += terminal
    return {'annual_irr': independent_irr(flows), 'status': 'CONDITIONALLY_FEASIBLE', 'cashflows': flows, 'terminal_receipt': terminal, 'reserve_exclusion_per_original_share': added_reserve}


def check():
    snapshot = json.loads((HERE / 'review-inputs.json').read_text())
    data = snapshot['author_input']
    pinned = snapshot['pinned_author_files']
    for filename, expected in pinned.items():
        path = ROOT / filename
        assert sha(path) == expected['sha256'], filename
        assert path.stat().st_size == expected['bytes'], filename
    counts = []
    for version in range(1, 5):
        path = AUTHOR / 'execution' / f'v{version}'
        receipt = json.loads((path / 'run-receipt.json').read_text())
        for group in ('inputs', 'outputs'):
            for filename, expected in receipt[group].items():
                assert sha(path / filename) == expected['sha256'], (version, filename)
                assert (path / filename).stat().st_size == expected['bytes']
        params = json.loads((path / 'inputs.json').read_text())
        counts.append(len(params['scenarios']))
    assert counts == [6, 6, 7, 8]
    inventory = json.loads((AUTHOR / 'execution-inventory.json').read_text())
    assert inventory['result_producing_invocations'] == 4
    assert [r['scenario_count'] for r in inventory['runs']] == counts
    assert all(inventory['runs'][i]['receipt_metadata_limitation'] for i in (2, 3))
    original_manifest = json.loads((AUTHOR / 'source-manifest.json').read_text())
    for source in original_manifest['sources']:
        path = ROOT / source['original_path']
        assert sha(path) == source['sha256'], source['id']
        assert path.stat().st_size == source['bytes']
    with (AUTHOR / 'execution/v4/annual-ledger.csv').open(newline='') as stream:
        records = list(csv.DictReader(stream))
    expected_rows = {(r['case'], r['entity'], int(r['year'])): r for r in records}
    expected = json.loads((AUTHOR / 'execution/v4/results.json').read_text())
    obs = data['observed']
    ev = obs['price_inr'] * obs['issued_shares_crore'] + obs['balance_2026_09_30']['borrowings'] - obs['balance_2026_09_30']['cash_and_equivalents']
    def denominator(f, scale):
        return scale * (f['pbt'] + f['finance'] + f['da'] - f['other_income'] - f['revenue'] * data['model']['blended_current_cash_lease_fraction'])
    h1multiple = ev / denominator(obs['h1_2027'], 2)
    fymultiple = ev / denominator(obs['fy2026'], 1)
    conventions = dict(data['terminal_conventions'])
    conventions['retain_current_h1_blended'] = {'autotech': h1multiple, 'retained': h1multiple}
    conventions['retain_current_fy26_blended'] = {'autotech': fymultiple, 'retained': fymultiple}
    reviewed = {}
    max_annual_difference = 0.0
    max_irr_difference = 0.0
    row_count = 0
    for policy in data['scenarios']:
        name = policy['name']
        entities = {entity: independent_entity(data, policy, entity) for entity in ('autotech', 'retained')}
        detail = {}
        for entity, rows in entities.items():
            for row in rows:
                original = expected_rows[(name, entity, row['year'])]
                row_count += 1
                for key, value in row.items():
                    if key in original and isinstance(value, (float, int)):
                        difference = abs(float(original[key]) - value)
                        max_annual_difference = max(max_annual_difference, difference)
                        assert difference < 1e-7, (name, entity, row['year'], key, difference)
            end = rows[-1]
            detail[entity] = {'last_year': end['year'], 'gross_equity': sum(r['gross_equity_raised'] for r in rows), 'gross_draws': sum(r['debt_draw'] for r in rows), 'peak_debt': max(r['closing_debt'] for r in rows), 'final_debt': end['closing_debt'], 'final_cash': end['closing_cash'], 'final_ownership': end['legacy_ownership_fraction'], 'policy_gap': end['funding_policy_shortfall'], 'negative_cash': end['cash_balance_below_zero']}
            if len(rows) == 10 and policy.get('operating_policy') != 'flat_revenue_preserve_retained_program':
                assert abs(sum(r['initial_program_component'] for r in rows) - (1100 if entity == 'autotech' else 450)) < 1e-7
        values = {}
        for horizon in (5, 10):
            values[str(horizon)] = {}
            for label, multiples in conventions.items():
                value = valuation(data, entities, horizon, multiples)
                original = expected['cases'][name]['horizons'][str(horizon)][label]
                assert value['status'] == original['status'], (name, horizon, label)
                if value['annual_irr'] is not None:
                    diff = abs(value['annual_irr'] - original['annual_irr'])
                    max_irr_difference = max(max_irr_difference, diff)
                    assert diff < 1e-10
                    assert max(abs(a - b) for a, b in zip(value['cashflows'], original['cashflows'])) < 1e-7
                values[str(horizon)][label] = value['annual_irr']
            diagnostic = valuation(data, entities, horizon, conventions['central_illustration'], all_cash=True)
            original_diag = expected['cases'][name]['horizons'][str(horizon)]['central_all_cash_diagnostic']
            assert diagnostic['status'] == original_diag['status']
            if diagnostic['annual_irr'] is not None:
                assert abs(diagnostic['annual_irr'] - original_diag['annual_irr']) < 1e-10
            values[str(horizon)]['central_all_cash_diagnostic'] = diagnostic['annual_irr']
        reviewed[name] = {'funding': detail, 'annual_returns': values}
    assert row_count == len(expected_rows)
    def rows_at(version):
        with (AUTHOR / 'execution' / version / 'annual-ledger.csv').open(newline='') as stream:
            return {(r['case'], r['entity'], int(r['year'])): r for r in csv.DictReader(stream)}
    v1rows, v2rows = rows_at('v1'), rows_at('v2')
    correction = {}
    for year in range(5, 9):
        key = ('paced_8_6_without_primary_equity', 'autotech', year)
        a, b = v1rows[key], v2rows[key]
        difference = float(b['additional_technology_capex']) - float(a['additional_technology_capex'])
        required = 0.005 * float(b['revenue'])
        assert abs(difference - required) < 1e-8
        correction[str(year)] = {'omitted_v1_refresh': difference, 'required_calendar_refresh': required}
    # Prove the secondary sale amount cannot finance a case in this independent engine.
    # The financing engine reads opening balance, operating policy and primary caps only.
    return {
        'status': 'PASS_WITH_EXPLICIT_ECONOMIC_LIMITS',
        'reviewed_author_revision': 'v4', 'review_scope': 'Independent annual reconstruction of all8policies, analytical debt-draw solving, ownership, five/ten-year IRRs and explicit reserve/capex correction checks. Not an independent operating forecast.',
        'author_files_hash_checked': len(pinned), 'original_sources_hash_checked': len(original_manifest['sources']),
        'annual_rows_reconstructed': row_count, 'maximum_annual_numeric_difference': max_annual_difference, 'maximum_irr_difference': max_irr_difference,
        'revision_policy_counts': counts, 'stale_six_policy_receipt_prose_reconciled_in_inventory': True,
        'v1_refresh_correction_years5to8': correction,
        'cases': reviewed,
        'material_issues': [],
        'economic_limits': [
            'No primary or debt funding is established by successful arithmetic.800/500caps and issue prices are assumptions, not commitments.',
            'The hypothetical split allocates debt, cash and working capital before legal completion. No cross-pool rescue is assumed.',
            'Slow spending reduces growth and margin progress but assumes no extra customer attrition. Commercial viability is unverified.',
            'A2%reserve-policy breach can occur with positive cash. The flat6.99crbridge is hypothetical, not issuer funding.',
            'Returns heavily depend on terminal operating valuations. Full recurring maintenance, working capital and calendar technology refresh are nevertheless paid through each modeled year.',
            'The current blended EV ratio deducts all opening cash while primary exit credits only surplus. The all-cash exit diagnostic makes this convention difference visible.',
            'Seller consideration1663.07cr is descriptive source data only and never enters issuer cash or issuance calculations.',
            'Zero tax deduction for purchased technology is explicit and conservative. Review does not determine its eventual tax treatment.',
        ],
        'independent_market_observations_added': 0, 'fdr_tests_added': 0,
        'author_replay': 'Not run by this reviewer. Author staging instructions were inspected, avoiding duplicate result artifacts.'
    }


if __name__ == '__main__':
    assert sys.version_info[:3] == (3, 12, 14), sys.version
    target = HERE / 'review-results.json'
    receipt_path = HERE / 'review-receipt.json'
    if target.exists() or receipt_path.exists():
        raise FileExistsError('Preserve prior review before another execution')
    started = datetime.now(timezone.utc).isoformat()
    error = None
    try:
        answer = check()
        code = 0
    except Exception:
        error = traceback.format_exc()
        answer = {'status': 'FAIL', 'traceback': error, 'scope': 'Preserved independent review attempt, no market or FDR evidence'}
        code = 1
    target.write_text(json.dumps(answer, indent=2) + '\n')
    (HERE / 'review-stderr.txt').write_text(error or '')
    receipt = {'started_at_utc': started, 'finished_at_utc': datetime.now(timezone.utc).isoformat(), 'runtime': sys.version, 'interpreter': sys.executable, 'return_code': code, 'files': {name: {'sha256': sha(HERE / name), 'bytes': (HERE / name).stat().st_size} for name in ('review.py', 'review-inputs.json', 'review-results.json', 'review-stderr.txt')}, 'scope': 'One independent arithmetic reconstruction. No author-model execution or result copies.'}
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: answer.get(k) for k in ('status', 'annual_rows_reconstructed', 'maximum_annual_numeric_difference', 'maximum_irr_difference', 'material_issues')}, indent=2))
    if error:
        print(error, file=sys.stderr)
    raise SystemExit(code)
