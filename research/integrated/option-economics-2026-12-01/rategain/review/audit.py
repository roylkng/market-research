"""Accounting identities and return reconciliation, no author-file writes.
Originally created by an independent reviewer. Revised by the model author after
root identified terminal reserve-growth and transaction-cost convention gaps.
Independent final interpretation is recorded separately in review.md.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
spec = importlib.util.spec_from_file_location("rategain_audited_model", PARENT / "model.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
published = json.loads((PARENT / "model-results.json").read_text())
inputs = json.loads((PARENT / "model-inputs.json").read_text())
assert inputs == dict(common=model.COMMON, cases=model.CASES)
hashes = {p: hashlib.sha256((PARENT / p).read_bytes()).hexdigest()
          for p in ("model.py", "model-inputs.json", "model-results.json")}
checked_rows = 0
summaries = {}
for name in model.CASES:
    computed = model.run_case(name)
    assert computed == published["cases"][name], name
    common = model.COMMON
    cash, debt, shares = common["opening_cash"], common["opening_debt"], common["shares_cr"]
    prior_revenue = common["annualized_h1_revenue"]
    p = computed["parameters"]
    prior_buffer = max(common["minimum_cash"], prior_revenue * p["operating_cash_rate"])
    assert abs(computed["opening_operating_cash_buffer"] - prior_buffer) < 1e-7
    principal_total = 0
    for r in computed["annual"]:
        assert abs(r["ending_cash"] - (cash + r["owner_cash_before_principal"]
                   + r["funding_equity_cash"] - r["debt_principal"])) < 1e-7
        assert abs(r["ending_debt"] - (debt - r["debt_principal"])) < 1e-7
        expected_shares = shares * (1 + computed["parameters"]["annual_dilution"])
        expected_shares += r["funding_equity_cash"] / r["funding_issue_price"]
        assert abs(r["ending_shares_cr"] - expected_shares) < 1e-7
        expected_buffer = max(common["minimum_cash"], r["revenue"] * p["operating_cash_rate"])
        expected_buffer_growth = max(expected_buffer - prior_buffer, 0.)
        assert abs(r["operating_cash_buffer"] - expected_buffer) < 1e-7
        assert abs(r["operating_cash_buffer_growth"] - expected_buffer_growth) < 1e-7
        expected_terminal_cash = (r["adjusted_ebitda"] - r["capex"] - r["lease_cash"]
            - max(0., r["adjusted_ebitda"] - r["capex"] - r["lease_cash"]) * p["tax_rate"]
            - max(r["revenue"] - prior_revenue, 0.) * p["incremental_nwc_rate"]
            - expected_buffer_growth)
        assert abs(r["normalized_unlevered_owner_cash"] - expected_terminal_cash) < 1e-7
        principal_total += r["debt_principal"]
        cash, debt, shares = r["ending_cash"], r["ending_debt"], r["ending_shares_cr"]
        prior_revenue, prior_buffer = r["revenue"], expected_buffer
        checked_rows += 1
    assert abs(principal_total - common["opening_debt"]) < 1e-7
    for h, v in computed["horizons"].items():
        n = int(h)
        r = computed["annual"][n - 1]
        equity = (r["normalized_unlevered_owner_cash"] * v["exit_owner_cash_multiple"]
                  + v["excess_cash"] - r["ending_debt"])
        assert abs(v["terminal_price"] - equity / r["ending_shares_cr"]) < 1e-7
        entry_cash = common["price"] * (1 + common["entry_cost_rate"])
        exit_cash = v["terminal_price"] * (1 - common["exit_cost_rate"])
        assert abs(v["entry_cash_per_share"] - entry_cash) < 1e-7
        assert abs(v["net_exit_cash_per_share"] - exit_cash) < 1e-7
        assert abs(entry_cash * (1 + v["cagr"])**n - exit_cash) < 1e-7
        for hurdle in (10, 12, 15, 18):
            assert abs(v[f"reverse_price_{hurdle}pct"] * (1 + common["entry_cost_rate"])
                       * (1 + hurdle / 100)**n - exit_cash) < 1e-7
    summaries[name] = {
        "funding_equity_total": computed["total_equity_funding"],
        "returns": {h: v["cagr"] for h, v in computed["horizons"].items()},
        "finite_award_cash_total": sum(r["finite_employee_claim_cash"] for r in computed["annual"]),
        "principal_total": principal_total,
    }

working = published["cases"]["working"]
opening_buffer = max(common["minimum_cash"], common["annualized_h1_revenue"]
                     * working["parameters"]["operating_cash_rate"])
entry_excess_cash = max(common["opening_cash"] - opening_buffer, 0.)
entry_ev = common["price"] * common["shares_cr"] + common["opening_debt"] - entry_excess_cash
entry_multiple = entry_ev / working["annual"][0]["normalized_unlevered_owner_cash"]
assert abs(published["entry_operating_cash_buffer"] - opening_buffer) < 1e-7
assert abs(published["entry_excess_cash"] - entry_excess_cash) < 1e-7
assert abs(published["enterprise_value_before_finite_claims"] - entry_ev) < 1e-7
assert abs(published["entry_ev_to_working_year1_normalized_owner_cash"] - entry_multiple) < 1e-7
for name in ("working", "success"):
    expected = model.run_case(name, {"exit_multiple_5": entry_multiple,
                                   "exit_multiple_10": entry_multiple})["horizons"]
    assert published["sensitivities"][name + "_unchanged_entry_normalized_cash_multiple"] == expected

superseded = json.loads((PARENT / "revision_history/v1_before_terminal_buffer_review/model-results.json").read_text())
unchanged_funding_rows = 0
for name in model.CASES:
    for current, previous in zip(published["cases"][name]["annual"], superseded["cases"][name]["annual"]):
        for field in ("owner_cash_before_principal", "debt_principal", "ending_debt", "ending_cash",
                      "funding_equity_cash", "ending_shares_cr", "finite_employee_claim_cash"):
            assert abs(current[field] - previous[field]) < 1e-7
        assert abs(previous["normalized_unlevered_owner_cash"] - current["normalized_unlevered_owner_cash"]
                   - current["operating_cash_buffer_growth"]) < 1e-7
        unchanged_funding_rows += 1

bridge = published["cash_bridge"]
for prefix in ("fy25", "fy26", "h1fy26", "h1fy27"):
    expected = bridge[prefix + "_cfo"] - sum(bridge[prefix + x] for x in (
        "_capex", "_lease_principal", "_lease_interest", "_finance_interest"))
    assert abs(expected - bridge[prefix + "_selected_residual"]) < 1e-9
assert abs(bridge["ttm_selected_residual"] - (bridge["fy26_selected_residual"]
    + bridge["h1fy27_selected_residual"] - bridge["h1fy26_selected_residual"])) < 1e-9

out = {
    "review_date": "2026-12-01", "scope": "Funding identities, claims, owner-cash valuation and return arithmetic",
    "author_file_sha256": hashes, "published_cases_reproduced": len(summaries),
    "annual_cash_debt_share_rows_reconciled": checked_rows,
    "terminal_cash_buffer_growth_rows_reconciled": checked_rows,
    "entry_excess_cash_and_multiple_reconciled": True,
    "entry_exit_cost_and_reverse_price_identities_reconciled": True,
    "annual_funding_rows_unchanged_from_superseded_version": unchanged_funding_rows,
    "cash_bridges_reconciled": 5, "summaries": summaries,
    "status": "Revised terminal-buffer, opening-excess-cash and transaction-cost identities pass. Independent interpretation and source limits remain in review.md.",
    "new_independent_trials": 0,
}
(HERE / "review-results.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
