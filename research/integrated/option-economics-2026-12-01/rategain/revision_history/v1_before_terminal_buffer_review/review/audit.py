"""Independent accounting identities and return reconciliation, no author-file writes."""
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
    principal_total = 0
    for r in computed["annual"]:
        assert abs(r["ending_cash"] - (cash + r["owner_cash_before_principal"]
                   + r["funding_equity_cash"] - r["debt_principal"])) < 1e-7
        assert abs(r["ending_debt"] - (debt - r["debt_principal"])) < 1e-7
        expected_shares = shares * (1 + computed["parameters"]["annual_dilution"])
        expected_shares += r["funding_equity_cash"] / r["funding_issue_price"]
        assert abs(r["ending_shares_cr"] - expected_shares) < 1e-7
        principal_total += r["debt_principal"]
        cash, debt, shares = r["ending_cash"], r["ending_debt"], r["ending_shares_cr"]
        checked_rows += 1
    assert abs(principal_total - common["opening_debt"]) < 1e-7
    for h, v in computed["horizons"].items():
        n = int(h)
        r = computed["annual"][n - 1]
        equity = (r["normalized_unlevered_owner_cash"] * v["exit_owner_cash_multiple"]
                  + v["excess_cash"] - r["ending_debt"])
        assert abs(v["terminal_price"] - equity / r["ending_shares_cr"]) < 1e-7
        assert abs(common["price"] * (1 + v["cagr"])**n - v["terminal_price"]) < 1e-7
        for hurdle in (12, 15, 18):
            assert abs(v[f"reverse_price_{hurdle}pct"] * (1 + hurdle / 100)**n
                       - v["terminal_price"]) < 1e-7
    summaries[name] = {
        "funding_equity_total": computed["total_equity_funding"],
        "returns": {h: v["cagr"] for h, v in computed["horizons"].items()},
        "finite_award_cash_total": sum(r["finite_employee_claim_cash"] for r in computed["annual"]),
        "principal_total": principal_total,
    }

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
    "cash_bridges_reconciled": 5, "summaries": summaries,
    "status": "No arithmetic blocker found. Assumption and source limits remain in review.md.",
    "new_independent_trials": 0,
}
(HERE / "review-results.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
