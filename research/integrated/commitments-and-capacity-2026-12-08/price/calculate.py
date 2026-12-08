"""Price-only dependent sensitivities. No company operating model is rerun.

Standard library only. Existing results may be reproduced byte for byte, but
changed output cannot overwrite an earlier variant without preserving it first.
"""

import copy
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(payload):
    return hashlib.sha256(payload).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def canonical_hash(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def annual_irr(cashflows):
    """One initial payment and later nonnegative receipts give a unique IRR."""
    require(cashflows[0] < 0, "Initial cash flow must be a payment")
    require(all(v >= 0 for v in cashflows[1:]), "Later flows must be nonnegative")
    require(any(v > 0 for v in cashflows[1:]), "No funded positive receipts")

    def npv(rate):
        return sum(value / (1 + rate) ** year for year, value in enumerate(cashflows))

    low, high = -0.999999, 1.0
    while npv(high) > 0:
        high *= 2
    for _ in range(160):
        middle = (low + high) / 2
        if npv(middle) > 0:
            low = middle
        else:
            high = middle
    answer = (low + high) / 2
    require(abs(npv(answer)) < 1e-8, "IRR residual exceeds tolerance")
    return answer


def verify_prices(source):
    archive = (HERE / source["archive_file"]).read_bytes()
    receipt = read_json(HERE / source["archive_receipt_file"])
    require(sha256(archive) == source["archive_sha256"] == receipt["sha256"], "Archive hash mismatch")
    require(len(archive) == source["archive_bytes"] == receipt["bytes"], "Archive byte count mismatch")
    require(receipt["status"] == 200, "Source capture did not return HTTP 200")
    require(receipt["url"] == receipt["final_url"] == source["official_url"], "Source URL mismatch")
    require(receipt["fetched_utc"] == source["fetched_utc"], "Capture time mismatch")
    with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
        members = [name for name in zipped.namelist() if name.lower().endswith(".csv")]
        require(members == [source["archive_member"]], "Unexpected CSV member")
        csv_bytes = zipped.read(members[0])
    rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
    verified = {}
    for symbol, identity in source["identities"].items():
        row_path = HERE / source["row_files"][symbol]
        row = read_json(row_path)
        matches = [candidate for candidate in rows if candidate["TckrSymb"] == symbol
                   and candidate["SctySrs"] == "EQ" and candidate["ISIN"] == identity["isin"]]
        require(len(matches) == 1 and matches[0] == row, f"Archive row mismatch: {symbol}")
        require(row["TradDt"] == row["BizDt"] == source["trade_date"], f"Date mismatch: {symbol}")
        require(row["Src"] == "NSE" and row["Sgmt"] == "CM" and row["FinInstrmTp"] == "STK", f"Market mismatch: {symbol}")
        require(float(row["ClsPric"]) == identity["close_inr"], f"Close mismatch: {symbol}")
        verified[symbol] = {"isin": row["ISIN"], "close_inr": float(row["ClsPric"]),
                            "trade_date": row["TradDt"], "series": row["SctySrs"],
                            "copied_row_sha256": sha256(row_path.read_bytes()),
                            "exact_match_to_original_csv": True}
    return {"archive_sha256": sha256(archive), "archive_bytes": len(archive),
            "csv_sha256": sha256(csv_bytes), "official_url": source["official_url"],
            "fetched_utc": source["fetched_utc"], "verified_rows": verified}


def price_only_pricol(config, source, inputs, old):
    require(inputs["observed"]["price_inr"] == config["prior_entry_price_inr"], "Prior Pricol price mismatch")
    require(inputs["observed"]["isin"] == source["identities"]["PRICOLLTD"]["isin"], "Pricol legacy ISIN mismatch")
    require(config["replacement_entry_price_inr"] == source["identities"]["PRICOLLTD"]["close_inr"], "Pricol replacement close mismatch")
    rows = []
    funding = {}
    for name in config["selected_cases"]:
        case = old["cases"][name]
        funding[name] = copy.deepcopy(case["funding"])
        for horizon in config["horizons_years"]:
            original = case["horizons"][str(horizon)][config["selected_valuation"]]
            require(original["status"] == "CONDITIONALLY_FEASIBLE", "Selected receipt path is not funded")
            require(original["years"] == horizon, "Pricol horizon mismatch")
            require(original["multiples"] == inputs["terminal_central_illustration"], "Central multiples mismatch")
            require(len(original["cashflows"]) == horizon + 1, "Cash flow index count mismatch")
            require(original["cashflows"][0] == -config["prior_entry_price_inr"], "Original payment mismatch")
            changed = copy.deepcopy(original)
            changed["cashflows"][0] = -config["replacement_entry_price_inr"]
            changed["annual_irr"] = annual_irr(changed["cashflows"])
            require(changed["cashflows"][1:] == original["cashflows"][1:], "Later cash receipts changed")
            restored = copy.deepcopy(changed)
            restored["cashflows"][0] = original["cashflows"][0]
            restored["annual_irr"] = original["annual_irr"]
            require(restored == original, "A non-price assumption or original receipt changed")
            rows.append({"case": name, "horizon_years": horizon,
                         "annual_indices": list(range(horizon + 1)),
                         "prior_annual_irr": original["annual_irr"],
                         "price_only_annual_irr": changed["annual_irr"],
                         "change_in_percentage_points": 100 * (changed["annual_irr"] - original["annual_irr"]),
                         "later_receipts_sha256_before": canonical_hash(original["cashflows"][1:]),
                         "later_receipts_sha256_after": canonical_hash(changed["cashflows"][1:]),
                         "original": original, "price_only_counterfactual": changed})
    shock = old["cases"][config["funding_failure_case"]]
    failures = {}
    for horizon in config["horizons_years"]:
        original = shock["horizons"][str(horizon)][config["selected_valuation"]]
        require(original["status"] == "FUNDING_PLAN_EXHAUSTED" and original["annual_irr"] is None, "Funding shock changed status")
        require(original["terminal_per_original_share"] is None and "cashflows" not in original, "Funding shock has invented continuation")
        failures[str(horizon)] = copy.deepcopy(original)
    return {"scope": "ONLY_T0_PAYMENT_REPLACED_NO_CALENDAR_AGING_OR_OPERATING_MODEL_RERUN",
            "prior_entry_price_inr": config["prior_entry_price_inr"],
            "replacement_entry_price_inr": config["replacement_entry_price_inr"],
            "original_model_start_date": inputs["model"]["start_date"],
            "annual_index_policy": config["annual_index_policy"],
            "original_cost_policy_verbatim": inputs["model"]["personal_tax_policy"],
            "inherited_cost_basis": config["inherited_cost_basis"],
            "hypothetical_funding_is_not_confirmed_financing": True,
            "legacy_funding_summaries_unchanged": funding, "rows": rows,
            "funding_shock_unchanged": {"funding": copy.deepcopy(shock["funding"]), "horizons": failures}}


def price_only_ccl(config, source, old):
    require(config["replacement_entry_price_inr"] == source["identities"]["CCL"]["close_inr"], "CCL replacement close mismatch")
    require(old["reference_price"] == config["prior_entry_price_inr"], "Prior CCL price mismatch")
    require(old["price_date"] == config["prior_price_date"], "Prior CCL date mismatch")
    require(old["issued_shares"] == config["carried_forward_issued_shares"], "Carried-forward CCL shares mismatch")
    shares_crore = config["carried_forward_issued_shares"] / 1e7
    price_value = config["replacement_entry_price_inr"] * shares_crore
    horizon = config["horizon_years"]
    rate = config["illustrative_annual_return"]
    multiple = config["terminal_owner_cash_multiple"]
    grid = []
    for growth in config["annual_owner_cash_growth_rates"]:
        inherited = [row for row in old["reverse_valuation"] if row["horizon"] == horizon
                     and row["preference"] == rate and row["growth"] == growth
                     and row["terminal_cash_multiple"] == multiple]
        require(len(inherited) == 1, "Missing or duplicate inherited CCL reverse row")
        factor = sum(((1 + growth) / (1 + rate)) ** year for year in range(1, horizon + 1))
        factor += multiple * ((1 + growth) / (1 + rate)) ** horizon
        prior_required = inherited[0]["required_starting_funded_owner_cash"]
        require(math.isclose(config["prior_entry_price_inr"] * shares_crore / factor,
                             prior_required, rel_tol=1e-12), "Inherited CCL equation does not reconcile")
        required = price_value / factor
        grid.append({"horizon_years": horizon, "illustrative_annual_return": rate,
                     "annual_owner_cash_growth": growth, "terminal_owner_cash_multiple": multiple,
                     "discounted_cash_factor": factor,
                     "prior_required_starting_funded_owner_cash_cr": prior_required,
                     "price_only_required_starting_funded_owner_cash_cr": required,
                     "price_only_required_year1_funded_owner_cash_cr": required * (1 + growth),
                     "change_in_required_starting_funded_owner_cash_cr": required - prior_required,
                     "reconstructed_equity_value_cr": required * factor})
    diagnostic = old["cash_reconciliation"]["H1FY27"]["maintenance_and_tax_normalized_annual_diagnostic"]
    return {"scope": "SELECTED_PRICE_ONLY_REVERSE_GRID_NOT_A_FUNDED_COMPANY_FORECAST",
            "prior_entry_price_inr": config["prior_entry_price_inr"],
            "replacement_entry_price_inr": config["replacement_entry_price_inr"],
            "carried_forward_issued_shares": config["carried_forward_issued_shares"],
            "share_count_status": config["share_count_status"],
            "equity_value_at_carried_forward_share_count_cr": price_value,
            "owner_cash_definition": config["owner_cash_definition"],
            "inherited_cost_basis": config["inherited_cost_basis"], "grid": grid,
            "separate_prior_cash_diagnostic": {"annual_inr_cr": diagnostic,
                                               "status": "CARRIED_FORWARD_UNCHANGED_NOT_RECALCULATED",
                                               "definition": config["historical_diagnostic_policy"],
                                               "comparable_to_fully_funded_reverse_requirement": False}}


def main():
    input_bytes = (HERE / "inputs.json").read_bytes()
    data = json.loads(input_bytes)
    legacy = data["legacy_sha256_before_authoring"]
    before = {path: sha256((REPO / path).read_bytes()) for path in legacy}
    require(before == legacy, "Legacy files changed since sensitivity inputs were prepared")
    source = verify_prices(data["source"])
    pricol_inputs = read_json(REPO / data["pricol"]["legacy_inputs"])
    pricol_old = read_json(REPO / data["pricol"]["legacy_results"])
    ccl_old = read_json(REPO / data["ccl"]["legacy_results"])
    pricol = price_only_pricol(data["pricol"], data["source"], pricol_inputs, pricol_old)
    ccl = price_only_ccl(data["ccl"], data["source"], ccl_old)
    after = {path: sha256((REPO / path).read_bytes()) for path in legacy}
    require(after == before, "Legacy file changed during execution")
    result = {"schema_version": 1, "scope": data["scope"],
              "status": "AUTHOR_PRICE_SENSITIVITY_PENDING_INDEPENDENT_REVIEW",
              "research_date_ist": data["research_date_ist"],
              "currency": "INR per share for Pricol receipts and entry prices, INR crore for CCL owner cash and equity value",
              "input_sha256": sha256(input_bytes), "calculator_sha256": sha256(Path(__file__).read_bytes()),
              "execution_scope": data["execution_scope"], "source_verification": source,
              "legacy_sha256_before": before, "legacy_sha256_after": after,
              "legacy_files_unchanged": before == after,
              "pricol": pricol, "ccl": ccl}
    encoded = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode()
    output = HERE / "results.json"
    if output.exists():
        require(output.read_bytes() == encoded, "Changed output would overwrite a prior variant. Preserve it first.")
    else:
        output.write_bytes(encoded)
    print(json.dumps({"result_sha256": sha256(encoded), "legacy_files_unchanged": True,
                      "pricol": [{key: row[key] for key in ("case", "horizon_years", "prior_annual_irr", "price_only_annual_irr")}
                                 for row in pricol["rows"]],
                      "ccl": ccl["grid"], "separate_ccl_diagnostic": ccl["separate_prior_cash_diagnostic"]}, indent=2))


if __name__ == "__main__":
    main()
