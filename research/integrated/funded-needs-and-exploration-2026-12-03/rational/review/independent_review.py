"""Independent, dependent-artifact review of the Rational conditional model.

Uses a Decimal excess-cash ledger and a discount-factor polynomial root.
Does not import the author's calculator. Source-table anchors were manually
checked against issuer PDF pages, not inferred from the calculator output.
The separately identified reproduction check runs author code in a temporary
directory. Neither this review nor a second implementation is a market trial.
"""
from copy import deepcopy
import csv
from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

getcontext().prec = 45
D = Decimal
ONE, ZERO = D(1), D(0)
BASE = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PINNED = sys.executable
MONEY_TOL = D("0.00000001")
RATE_TOL = D("0.00000000001")
checks = []


def read_json(path):
    return json.loads(path.read_text(), parse_float=D)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def num(value):
    return value if isinstance(value, D) else D(str(value))


def check(label, actual, expected, tolerance=MONEY_TOL):
    delta = abs(num(actual) - num(expected))
    checks.append({"check": label, "passed": delta <= tolerance,
                   "absolute_difference": delta, "tolerance": tolerance})


def flag(label, value):
    checks.append({"check": label, "passed": bool(value)})


def tree_check(label, actual, expected):
    if isinstance(expected, dict):
        for key, value in expected.items():
            tree_check(label + "." + key, actual[key], value)
    elif isinstance(expected, list):
        flag(label + ".length", len(actual) == len(expected))
        for index, value in enumerate(expected):
            tree_check(label + f"[{index}]", actual[index], value)
    elif isinstance(expected, (D, int)) and not isinstance(expected, bool):
        tolerance = RATE_TOL if "irr" in label else MONEY_TOL
        check(label, actual, expected, tolerance)
    else:
        flag(label, actual == expected)


def investor_irr(flows):
    """Positive discount-factor root, solved without the author's rate code."""
    assert flows[0] < 0 and all(x >= 0 for x in flows[1:])

    def polynomial(x):
        total = ZERO
        for flow in reversed(flows):
            total = total * x + flow
        return total

    low, high = ZERO, ONE
    while polynomial(high) < 0:
        high *= 2
    for _ in range(155):
        point = (low + high) / 2
        if polynomial(point) < 0:
            low = point
        else:
            high = point
    return ONE / ((low + high) / 2) - ONE


def pv(flows, rate):
    discount = ONE / (ONE + rate)
    return sum(value * discount ** period for period, value in enumerate(flows))


def historical(data):
    hist = data["historical"]
    result = {key: deepcopy(hist[key]) for key in ("fy2025", "nine_months2025", "nine_months2026")}
    result["ttm_september2026"] = {
        key: hist["fy2025"][key] - hist["nine_months2025"][key] + hist["nine_months2026"][key]
        for key in hist["fy2025"]}
    for row in result.values():
        row["gross_capex_cash"] = row["cfo"] - row["gross_capex"]
        row["net_disposal_capex_cash"] = row["gross_capex_cash"] + row["disposal_proceeds"]
        row["selected_after_lease_and_interest_cash"] = row["cfo"] - sum(row[key] for key in ("gross_capex", "lease_principal", "interest_paid"))
        row["including_interest_receipts"] = row["selected_after_lease_and_interest_cash"] + row["interest_received"]
    return result


def opening_cash(data):
    bridge = data["opening_cash_bridge"]
    credits = bridge["reported_cash"] + bridge["reported_current_other_financial_assets"]
    reserve_names = ("noncash_or_unverified_asset_haircut", "restricted_currency_reserve", "pension_reserve",
                     "opening_net_tax_settlement_reserve", "remaining_2026_capex_reserve")
    return credits - sum(bridge[name] for name in reserve_names)


def forward_cash(sales, scenario, common, margin, nwc_ratio):
    growth = scenario["terminal_growth"]
    next_sales = sales * (ONE + growth)
    increase = sales * growth
    cash_margin = margin * (ONE - common["tax_rate"]) + common["nonlease_da_sales_ratio"] - common["maintenance_capex_sales_ratio"]
    growth_capex = max(ZERO, increase) * common["growth_fixed_capital_per_incremental_sales"]
    funded = next_sales * cash_margin - growth_capex - increase * (nwc_ratio + common["minimum_cash_sales_ratio"])
    return {"next_sales": next_sales, "nopat": next_sales * margin * (ONE - common["tax_rate"]),
            "nonlease_da": next_sales * common["nonlease_da_sales_ratio"],
            "maintenance_capex": next_sales * common["maintenance_capex_sales_ratio"],
            "growth_capex": growth_capex, "nwc_growth": increase * nwc_ratio,
            "cash_reserve_growth": increase * common["minimum_cash_sales_ratio"], "funded_owner_cash": funded}


def reference(data):
    sales = historical(data)["ttm_september2026"]["sales"]
    common, working = data["common"], data["scenarios"]["working"]
    terminal = forward_cash(sales, working, common, working["cash_lease_ebit_margin"][0], working["nwc_sales_ratio"][0])
    equity = data["reference_price"]["price"] * data["shares_million"]
    reserve = sales * common["minimum_cash_sales_ratio"]
    excess = opening_cash(data) - reserve
    return {"equity_value": equity, "opening_analytical_cash": opening_cash(data),
            "opening_operating_cash_reserve": reserve, "opening_excess_cash": excess,
            "operating_value": equity - excess, "base_forward_owner_cash": terminal["funded_owner_cash"],
            "multiple": (equity - excess) / terminal["funded_owner_cash"], "base_cash_detail": terminal}


def model(data, name="working", scenario=None, retained=False, share_increment=ZERO,
          opening_haircut=ZERO, ending_cash_recovery=ONE):
    """Track excess treasury directly, with incremental capital fully paid."""
    common = data["common"]
    scenario = deepcopy(scenario if scenario is not None else data["scenarios"][name])
    sales = historical(data)["ttm_september2026"]["sales"]
    working_capital = common["initial_operating_nwc"]
    reserve = sales * common["minimum_cash_sales_ratio"]
    excess = opening_cash(data) - reserve - opening_haircut
    shares = data["shares_million"] + share_increment
    annual = []
    for index in range(10):
        old_sales, old_nwc, old_reserve = sales, working_capital, reserve
        sales = old_sales + old_sales * scenario["growth"][index]
        shares *= ONE + common["annual_dilution"]
        margin = scenario["cash_lease_ebit_margin"][index]
        operating_profit = sales * margin
        nopat = operating_profit * (ONE - common["tax_rate"])
        nonlease_da = sales * common["nonlease_da_sales_ratio"]
        maintenance = sales * common["maintenance_capex_sales_ratio"]
        growth_fixed = max(ZERO, sales - old_sales) * common["growth_fixed_capital_per_incremental_sales"]
        working_capital = sales * scenario["nwc_sales_ratio"][index]
        reserve = sales * common["minimum_cash_sales_ratio"]
        working_change, reserve_change = working_capital - old_nwc, reserve - old_reserve
        funded = nopat - (maintenance - nonlease_da) - growth_fixed - working_change - reserve_change
        requested_distribution = max(ZERO, common["dividend_nopat_payout"] * nopat)
        distribution = min(requested_distribution, max(ZERO, excess + funded))
        excess += funded - distribution
        assert excess >= -MONEY_TOL, "Cannot fund the model's stated cash floor"
        annual.append({"scenario": name, "period": index + 1, "growth": scenario["growth"][index],
                       "sales": sales, "cash_lease_ebit_margin": margin, "cash_lease_ebit": operating_profit,
                       "corporate_tax": operating_profit - nopat, "nopat": nopat, "nonlease_da": nonlease_da,
                       "maintenance_capex": maintenance, "growth_capex": growth_fixed, "total_capex": maintenance + growth_fixed,
                       "operating_nwc": working_capital, "change_operating_nwc": working_change,
                       "cash_before_reserve": funded + reserve_change, "operating_cash_reserve": reserve,
                       "change_cash_reserve": reserve_change, "funded_owner_cash": funded,
                       "funded_owner_cash_per_share": funded / shares, "desired_dividend": requested_distribution,
                       "paid_dividend": distribution, "dividend_per_share": distribution / shares,
                       "closing_cash": excess + reserve, "excess_cash": excess, "shares_million": shares,
                       "new_debt": ZERO, "new_equity_proceeds": ZERO})
    horizons = {}
    for year in (5, 10):
        end = annual[year - 1]
        terminal = forward_cash(end["sales"], scenario, common, end["cash_lease_ebit_margin"], scenario["nwc_sales_ratio"][year - 1])
        multiple = reference(data)["multiple"] if retained else ONE / (scenario["terminal_required_return"] - scenario["terminal_growth"])
        equity = terminal["funded_owner_cash"] * multiple + end["excess_cash"] * ending_cash_recovery
        exit_price = equity / end["shares_million"]
        dividends = [row["dividend_per_share"] * (ONE - common["dividend_personal_tax_fraction"]) for row in annual[:year]]
        flows = [-data["reference_price"]["price"] * (ONE + common["entry_cost_fraction"])] + dividends
        flows[-1] += exit_price * (ONE - common["exit_cost_fraction"])
        translated = {str(fx): investor_irr([flow * (ONE + fx) ** period for period, flow in enumerate(flows)])
                      for fx in (D("-0.03"), D("0.0"), D("0.03"))}
        horizons[str(year)] = {"horizon_years": year, "cashflows_per_share": flows, "irr": investor_irr(flows),
                              "terminal_growth": scenario["terminal_growth"],
                              "terminal_required_return": None if retained else scenario["terminal_required_return"],
                              "terminal_multiple_forward_funded_cash": multiple, "terminal_cash_detail": terminal,
                              "exit_equity_value": equity, "exit_price": exit_price,
                              "cash_dividends_per_share": sum(row["dividend_per_share"] for row in annual[:year]),
                              "total_capex": sum(row["total_capex"] for row in annual[:year]),
                              "total_growth_capex": sum(row["growth_capex"] for row in annual[:year]),
                              "closing_excess_cash": end["excess_cash"],
                              "minimum_excess_cash": min(row["excess_cash"] for row in annual[:year]),
                              "entry_prices_for_hurdles": {str(rate): pv([ZERO] + flows[1:], rate) / (ONE + common["entry_cost_fraction"])
                                                           for rate in (D("0.08"), D("0.1"), D("0.12"))},
                              "fx_translation_irr": translated}
    return {"scenario": name, "convention": "retained_current_multiple" if retained else "funded_gordon_terminal",
            "annual": annual, "horizons": horizons}


def reproduce_author(folder, expected_outputs):
    before = {name: digest(folder / name) for name in ("calculate.py", "model-inputs.json", *expected_outputs.values())}
    with tempfile.TemporaryDirectory(prefix="rational_review_") as location:
        temp = Path(location)
        for name in ("calculate.py", "model-inputs.json"):
            shutil.copyfile(folder / name, temp / name)
        process = subprocess.run([PINNED, str(temp / "calculate.py")], cwd=temp, check=True, capture_output=True, text=True)
        output_checks = {target: digest(temp / generated) == digest(folder / target) for generated, target in expected_outputs.items()}
    after = {name: digest(folder / name) for name in before}
    return {"runtime": subprocess.check_output([PINNED, "--version"], text=True).strip(),
            "exit_code": process.returncode, "byte_identical_outputs": output_checks, "original_inputs_and_outputs_unchanged": before == after}


def to_json(value):
    if isinstance(value, D):
        return float(value)
    raise TypeError(type(value).__name__)


def main():
    assert sys.version_info[:3] == (3, 12, 14), "Run this receipt with pinned Python 3.12.14"
    data, published = read_json(BASE / "model-inputs.json"), read_json(BASE / "results.json")
    selected = ["calculate.py", "model-inputs.json", "results.json", "annual-cash-paths.csv", "rational-full-case.md",
                "decision.json", "sources.json", "verification.json", "revisions/changes.md", "review/source-custody-receipt.json",
                "revisions/v1/calculate.py", "revisions/v1/model-inputs.json", "revisions/v1/model-results.json", "revisions/v1/archive-receipt.json"]
    reviewed_hashes = {name: digest(BASE / name) for name in selected if (BASE / name).exists()}
    reviewed_hashes["review/independent_review.py"] = digest(Path(__file__))
    sources = read_json(BASE / "sources.json")["sources"]
    source_custody = []
    custody_receipt = read_json(OUT / "source-custody-receipt.json")
    flag("source_ledger_matches_prepublication_custody_receipt", digest(BASE / "sources.json") == custody_receipt["source_ledger_sha256"])
    captured_records = {record["source_id"]: record for record in custody_receipt["records"]}
    for source in sources:
        if source.get("captured_original"):
            recorded = captured_records[source["source_id"]]
            match = (recorded["path"] == source["local_file"] and recorded["sha256"] == source["sha256"]
                     and recorded["bytes"] == source["bytes"] and recorded["original_bytes_verified"] is True)
            source_custody.append({"source_id": source["source_id"], "path": source["local_file"], "record_matches_prepublication_receipt": match})
            flag("source_custody_receipt_matches_ledger." + source["source_id"], match)
    # Independently transcribed anchors from the visually inspected statement pages.
    source_nwc = D("136.925") + D("200.569") - D("37.130")
    source_tax = D("25.712") + D("0.907") - D("3.255")
    check("source_anchor.opening_narrow_nwc", data["common"]["initial_operating_nwc"], source_nwc)
    check("source_anchor.opening_net_income_tax", data["opening_cash_bridge"]["opening_net_tax_settlement_reserve"], source_tax)
    source_cash = {"fy2025": ["253.079", "33.704", "11.812", "1.393", "12.177"],
                   "nine_months2025": ["186.621", "17.068", "8.815", "1.033", "10.064"],
                   "nine_months2026": ["221.695", "25.560", "9.447", "1.107", "8.193"]}
    for period, values in source_cash.items():
        for key, value in zip(("cfo", "gross_capex", "lease_principal", "interest_paid", "interest_received"), values):
            check("source_anchor." + period + "." + key, data["historical"][period][key], D(value))
    tree_check("historical", published["historical_cash_bridge"], historical(data))
    tree_check("reference", published["reference_valuation"], reference(data))
    primary, retained = {}, {}
    for name in data["scenarios"]:
        primary[name], retained[name] = model(data, name), model(data, name, retained=True)
        tree_check("primary." + name, next(row for row in published["scenarios"] if row["scenario"] == name), primary[name])
        tree_check("retained." + name, next(row for row in published["retained_current_valuation"] if row["scenario"] == name), retained[name])
    csv_rows = list(csv.DictReader((BASE / "annual-cash-paths.csv").open(newline="")))
    flag("annual_csv.row_count", len(csv_rows) == 30)
    for row in csv_rows:
        expected = primary[row["scenario"]]["annual"][int(row["period"]) - 1]
        converted = {key: value if key == "scenario" else D(value) for key, value in row.items()}
        tree_check("csv." + row["scenario"] + "." + row["period"], converted, expected)
    for item in published["working_terminal_sensitivity"]:
        scenario = deepcopy(data["scenarios"]["working"])
        scenario["terminal_growth"], scenario["terminal_required_return"] = item["terminal_growth"], item["terminal_required_return"]
        rebuilt = model(data, scenario=scenario)
        check("terminal_grid.multiple", item["multiple"], ONE / (scenario["terminal_required_return"] - scenario["terminal_growth"]))
        for year in (5, 10):
            check(f"terminal_grid.irr{year}", item[f"irr{year}"], rebuilt["horizons"][str(year)]["irr"], RATE_TOL)
    joint = deepcopy(data)
    joint["common"]["growth_fixed_capital_per_incremental_sales"] = D("0.40")
    joint["scenarios"]["working"]["cash_lease_ebit_margin"] = [D("0.23")] * 10
    joint["scenarios"]["working"]["nwc_sales_ratio"] = [D("0.28")] * 10
    tree_check("joint_stress", published["joint_margin_capital_stress"], model(joint)["horizons"])
    tree_check("option_capacity", published["unused_option_capacity_sensitivity"], model(data, share_increment=D("0.131"))["horizons"])
    for year in (5, 10):
        for haircut in (D("0.15"), D("0.25")):
            flows = deepcopy(primary["working"]["horizons"][str(year)]["cashflows_per_share"])
            for index in range(1, year + 1):
                flows[index] -= primary["working"]["annual"][index - 1]["dividend_per_share"] * haircut
            key = f"{year}_years_dividend_haircut_{haircut}"
            check("dividend_tax." + key, published["illustrative_dividend_tax_sensitivity_not_legal_rates"][key], investor_irr(flows), RATE_TOL)
        for rate_key, growth in published["reverse_growth_first_five_periods"][str(year)].items():
            scenario = deepcopy(data["scenarios"]["working"])
            scenario["growth"][:5] = [growth] * 5
            flows = model(data, scenario=scenario)["horizons"][str(year)]["cashflows_per_share"]
            check("reverse_growth.zero_pv." + str(year) + "." + rate_key, pv(flows, D(rate_key)), ZERO)
        for rate_key, multiple in published["required_terminal_multiple_working_operations"][str(year)].items():
            horizon = primary["working"]["horizons"][str(year)]
            end = primary["working"]["annual"][year - 1]
            flows = [-data["reference_price"]["price"] * (ONE + data["common"]["entry_cost_fraction"])]
            flows += [row["dividend_per_share"] for row in primary["working"]["annual"][:year]]
            exit_equity = horizon["terminal_cash_detail"]["funded_owner_cash"] * multiple + end["excess_cash"]
            flows[-1] += exit_equity / end["shares_million"] * (ONE - data["common"]["exit_cost_fraction"])
            check("required_multiple.zero_pv." + str(year) + "." + rate_key, pv(flows, D(rate_key)), ZERO)
    reproduction = reproduce_author(BASE, {"results.json": "results.json", "annual-cash-paths.csv": "annual-cash-paths.csv"})
    for name, passed in reproduction["byte_identical_outputs"].items():
        flag("author_reproduction." + name, passed)
    flag("author_reproduction.unchanged", reproduction["original_inputs_and_outputs_unchanged"])
    archive = read_json(BASE / "revisions/v1/archive-receipt.json")
    for name, expected in archive["sha256"].items():
        flag("archive_recorded_hash." + name, digest(BASE / "revisions/v1" / name) == expected)
    draft_reproduction = reproduce_author(BASE / "revisions/v1", {"model-output.json": "model-results.json"})
    flag("reconstructed_v1.reproduces_archived_result", all(draft_reproduction["byte_identical_outputs"].values()))
    flag("reconstructed_v1.unchanged", draft_reproduction["original_inputs_and_outputs_unchanged"])
    # Economic challenges. These share the case assumptions and are dependent
    # sensitivities. They are not statistically independent evidence.
    variants = {"published_working": primary["working"], "retained_current_multiple": retained["working"],
                "additional_100m_opening_cash_haircut": model(data, opening_haircut=D(100)),
                "remove_all_opening_excess_cash": model(data, opening_haircut=reference(data)["opening_excess_cash"]),
                "only_half_ending_excess_cash_recovered": model(data, ending_cash_recovery=D("0.5"))}
    higher_maintenance = deepcopy(data)
    higher_maintenance["common"]["maintenance_capex_sales_ratio"] = D("0.025")
    variants["maintenance_2_5pct_nonlease_da_2pct"] = model(higher_maintenance)
    higher_capital = deepcopy(data)
    higher_capital["common"]["growth_fixed_capital_per_incremental_sales"] = D("0.50")
    variants["growth_fixed_capital_0_50"] = model(higher_capital)
    variants["author_joint_margin_capital_stress"] = model(joint)
    old_nwc = deepcopy(data)
    old_nwc["common"]["initial_operating_nwc"] = historical(data)["ttm_september2026"]["sales"] * D("0.24")
    variants["hypothetical_omitted_opening_nwc_step"] = model(old_nwc)
    diagnostic = {}
    for label, variant in variants.items():
        diagnostic[label] = {"irr5": variant["horizons"]["5"]["irr"], "irr10": variant["horizons"]["10"]["irr"],
                             "first_period_funded_cash": variant["annual"][0]["funded_owner_cash"],
                             "first_period_dividend": variant["annual"][0]["paid_dividend"],
                             "minimum_excess_cash_ten_years": min(row["excess_cash"] for row in variant["annual"])}
    terminal_weights = {}
    for year in (5, 10):
        horizon = primary["working"]["horizons"][str(year)]
        rate = D("0.08")
        end = primary["working"]["annual"][year - 1]
        operation_exit_pv = horizon["terminal_cash_detail"]["funded_owner_cash"] * D(20) / end["shares_million"] * D("0.995") / (ONE + rate) ** year
        treasury_exit_pv = end["excess_cash"] / end["shares_million"] * D("0.995") / (ONE + rate) ** year
        dividend_pv = pv([ZERO] + [row["dividend_per_share"] for row in primary["working"]["annual"][:year]], rate)
        total = operation_exit_pv + treasury_exit_pv + dividend_pv
        terminal_weights[str(year)] = {"discount_rate": rate, "pv_per_share_before_entry_cost": total,
                                      "operating_terminal_pv_share": operation_exit_pv / total,
                                      "terminal_excess_cash_pv_share": treasury_exit_pv / total,
                                      "interim_dividend_pv_share": dividend_pv / total}
    for name, expected in reviewed_hashes.items():
        flag("reviewed_file_unchanged." + name, digest(BASE / name) == expected)
    failures = [item for item in checks if not item["passed"]]
    output = {"review_date": "2026-12-03", "review_scope": "Independent numerical implementation and bounded source/economic challenge, not a legal opinion or market forecast",
              "status": "PASS_NUMERICAL_REPRODUCTION_WITH_EXPLICIT_ECONOMIC_LIMITS" if not failures else "BLOCK_NUMERICAL_DISCREPANCY",
              "runtime": sys.version.split()[0], "runtime_contract": "Executing interpreter must be Python 3.12.14", "reviewed_file_sha256": reviewed_hashes,
              "numerical_check_count": len(checks), "failed_check_count": len(failures), "failures": failures,
              "maximum_numeric_absolute_difference": max(item.get("absolute_difference", ZERO) for item in checks),
              "comparison_tolerances": {"EUR_millions_and_other_numeric_fields": MONEY_TOL, "IRR_fraction": RATE_TOL},
              "source_custody": source_custody, "source_original_hashes_reverified_in_this_run": False,
              "source_custody_limit": "This portable numerical run verifies the static prepublication original-custody receipt against the source ledger. It does not rehash source originals.",
              "manual_source_review": [
                  {"source_id": "RAT01", "pages": [104, 123, 126, 130, 141, 144], "focus": "Cash classification, cash flow, financial assets, lease cash, depreciation and share-plan scope"},
                  {"source_id": "RAT02", "pages": [5, 6, 7, 8], "focus": "Tariff effects, reported balance, opening working capital and income-tax reserve, actual cash statement"}],
              "source_anchors": {"reported_narrow_nwc": source_nwc, "opening_net_income_tax_reserve": source_tax,
                                 "ttm_selected_after_lease_and_interest_cash": D("232.046"),
                                 "first_period_nwc_step_above_24pct_of_starting_sales": old_nwc["common"]["initial_operating_nwc"] - source_nwc,
                                 "working_first_period_nwc_increase": primary["working"]["annual"][0]["change_operating_nwc"]},
              "author_reproduction_separate_from_independent_rebuild": reproduction,
              "reconstructed_v1_reproduction": {**draft_reproduction, "custody_limit": "Input/result exact-byte retention is recorded. Reconstructed calculator reproduces them but is not an independently captured exact prior calculator."},
              "dependent_economic_sensitivities": diagnostic, "terminal_pv_decomposition": terminal_weights,
              "incremental_capital_diagnostic": {"incremental_nopat_per_euro_sales": D("0.25") * D("0.74"),
                                                 "incremental_fixed_plus_nwc_plus_cash_per_euro_sales": D("0.25") + D("0.24") + D("0.10"),
                                                 "implied_incremental_after_tax_return_proxy": D("0.25") * D("0.74") / D("0.59"),
                                                 "limit": "Assumption-derived marginal ratio, not observed project ROIC. Growth spend timing, expensed capability investment and actual maintenance are not separately estimated."},
              "economic_limits": [
                  "The retained multiple is a model-normalized forward cash convention, not an independently observed market multiple. Its denominator omits the one-time initial NWC step by design.",
                  "Narrow NWC omits other operating assets, liabilities and provisions. Future net omitted flows are assumed neutral.",
                  "Reported interim other financial assets are not all verified distributable cash. Opening haircuts and immediate tax settlement are analytical, not a dated cash verification.",
                  "Cash-lease margins and nonlease-only depreciation are internally consistent. Full lease cash must remain inside operating and terminal margins, and lease liabilities must not also be deducted.",
                  "Maintenance equals nonlease depreciation, which is a modeling choice rather than evidence that replacement spending will remain exactly equal.",
                  "The success scenario changes both operating assumptions and terminal valuation. None of the scenarios has a calibrated probability.",
                  "A 70% NOPAT dividend can exceed current-period funded cash and draw opening excess treasury. The success first period does this. Funding remains adequate in the modeled paths.",
                  "Financial reproducibility does not close independent customer economics, voting-pool governance, opportunity-cost or portfolio-fit gates."],
              "independent_market_trial_increment": 0, "independent_validation_evidence_increment": 0,
              "return_outcomes_opened": False, "checks": checks}
    (OUT / "review-results.json").write_text(json.dumps(output, indent=2, default=to_json) + "\n")
    print(json.dumps({key: output[key] for key in ("status", "numerical_check_count", "failed_check_count", "maximum_numeric_absolute_difference", "source_anchors", "dependent_economic_sensitivities", "terminal_pv_decomposition")}, indent=2, default=to_json))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
