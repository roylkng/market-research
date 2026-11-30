#!/usr/bin/env python3
"""Discretionary, unweighted industrial scenario comparisons. No forecast changes.

Run from any directory. Inputs are assumptions.json. Outputs are scenario_results.json,
annual_paths.csv, and scenario_comparison.csv in this directory. Currency is INR
crore except per-share prices. Periods are generic annual years after 27 Nov 2026.
"""
import csv
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def irr(cashflows):
    def npv(rate):
        return sum(v / (1 + rate) ** y for y, v in enumerate(cashflows))
    lo, hi = -0.999, 10.0
    if not (npv(lo) >= 0 and npv(hi) <= 0):
        raise ValueError("IRR bracket does not straddle a root")
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def path(company, scenario):
    """Debt bridges cash needs and is explicitly deducted at exit.

    Contract advances are reflected in the net working-capital assumption. A
    separate operating-cash reserve is not distributed or added to terminal value.
    There is no interest income on cash. Borrowing interest is an annual cash cost.
    Lease/finance cash charges are operating costs for Elecon. Lease debt is thus
    not deducted a second time from terminal equity. New machines are funded by
    growth capex. No growth capex is charged twice on the Siemens initial plant.
    """
    cash = company["opening_liquid_assets_after_known_actions_cr"]
    debt = company.get("opening_financial_debt_cr", 0)
    prev_revenue = sum(s["anchor_revenue_cr"] for s in company["segments"])
    nwc = company["opening_net_working_capital_cr"]
    prior_segment = {s["name"]: s["anchor_revenue_cr"] for s in company["segments"]}
    paid_capacity_peak = prior_segment.copy()
    shares_cr = company["model_diluted_shares"] / 10_000_000
    rows = []
    for i in range(10):
        revenues, ebitda, growth_capex = {}, 0.0, 0.0
        for seg in company["segments"]:
            name = seg["name"]
            ss = scenario["segments"][name]
            revenue = ss["revenue_path_cr"][i] if "revenue_path_cr" in ss else prior_segment[name] * (1 + ss["growth_path"][i])
            revenues[name] = revenue
            ebitda += revenue * ss["ebitda_margin_path"][i]
            capacity = ss.get("capacity_paid_by_explicit_project_cr", 0)
            increment = max(0, max(0, revenue - capacity) - max(0, paid_capacity_peak[name] - capacity))
            growth_capex += increment / ss["incremental_revenue_to_owned_growth_capex"]
            prior_segment[name] = revenue
            paid_capacity_peak[name] = max(paid_capacity_peak[name], revenue)
        revenue = sum(revenues.values())
        ebitda -= scenario["preopening_cost_cr"][i]
        cash_lease_finance = revenue * scenario["cash_lease_finance_fraction"][i]
        da_revenue = revenue - sum(revenues[name] for name in scenario.get("owned_da_excluded_segments", []))
        owned_da = da_revenue * scenario["owned_da_fraction"][i] + scenario["project_fixed_da_cr"][i]
        # Operating NOPAT excludes all treasury returns and financing debt interest.
        operating_profit = ebitda - cash_lease_finance - owned_da
        nopat = operating_profit * (1 - scenario["tax_rate"])
        funding_interest = debt * scenario["borrowing_rate"]
        after_interest_earnings = nopat - funding_interest * (1 - scenario["tax_rate"])
        target_nwc = revenue * scenario["nwc_fraction"][i]
        change_nwc = target_nwc - nwc
        nwc = target_nwc
        maintenance_capex = owned_da * scenario["maintenance_to_owned_da"]
        project_capex = scenario["explicit_project_capex_cr"][i]
        total_capex = maintenance_capex + growth_capex + project_capex
        fcf = after_interest_earnings + owned_da - total_capex - change_nwc
        dividend = max(0, after_interest_earnings) * scenario["dividend_payout"]
        cash += fcf - dividend
        reserve = revenue * scenario["operating_cash_reserve_fraction"]
        new_debt = max(0, reserve - cash)
        cash += new_debt
        debt += new_debt
        repayment = min(debt, max(0, cash - reserve))
        cash -= repayment
        debt -= repayment
        rows.append({
            "year": i + 1, "revenue_cr": revenue, "segment_revenue_cr": revenues,
            "ebitda_before_cash_lease_finance_cr": ebitda,
            "cash_lease_finance_cr": cash_lease_finance, "owned_da_cr": owned_da,
            "operating_nopat_cr": nopat, "borrowing_interest_cr": funding_interest,
            "after_interest_earnings_cr": after_interest_earnings,
            "maintenance_capex_cr": maintenance_capex, "growth_capex_cr": growth_capex,
            "explicit_project_capex_cr": project_capex, "total_capex_cr": total_capex,
            "net_working_capital_cr": nwc, "change_nwc_cr": change_nwc,
            "free_cash_after_reinvestment_cr": fcf, "dividend_cr": dividend,
            "dividend_per_share": dividend / shares_cr, "cash_cr": cash,
            "operating_cash_reserve_cr": reserve, "financial_debt_cr": debt,
            "new_debt_cr": new_debt, "debt_repaid_cr": repayment,
            "excess_cash_less_financial_debt_cr": cash - reserve - debt,
            "debt_to_ebitda": debt / ebitda if ebitda > 0 else None,
            "funding_warning": debt > 2 * max(0, ebitda),
        })
    return rows


def compare(company, scenario, rows, horizon, multiple):
    shares_cr = company["model_diluted_shares"] / 10_000_000
    final = rows[horizon - 1]
    operating_value = max(0, final["operating_nopat_cr"]) * multiple
    terminal_value = max(0, operating_value + final["excess_cash_less_financial_debt_cr"])
    terminal_price = terminal_value / shares_cr
    cashflows = [-company["reference_price"]] + [r["dividend_per_share"] for r in rows[:horizon]]
    cashflows[-1] += terminal_price
    entry_prices = {
        str(round(rate * 100)): sum(v / (1 + rate) ** year for year, v in enumerate(cashflows[1:], 1))
        for rate in (0.08, 0.10, 0.12)
    }
    achieved = {rate: irr([-price] + cashflows[1:]) for rate, price in entry_prices.items()}
    for rate, value in achieved.items():
        assert abs(value - float(rate) / 100) < 1e-9, "Reverse-entry price misses target IRR"
    return {
        "horizon_years": horizon, "exit_ev_to_operating_nopat": multiple,
        "revenue_cr": final["revenue_cr"], "operating_nopat_cr": final["operating_nopat_cr"],
        "excess_cash_less_financial_debt_cr": final["excess_cash_less_financial_debt_cr"],
        "terminal_operating_value_cr": operating_value,
        "terminal_equity_value_cr": terminal_value, "terminal_price": terminal_price,
        "cumulative_dividend_per_share": sum(r["dividend_per_share"] for r in rows[:horizon]),
        "annualized_total_return": irr(cashflows), "entry_price_for_return_sensitivity": entry_prices,
        "achieved_irr_at_reverse_entry_prices": achieved,
        "cumulative_capex_cr": sum(r["total_capex_cr"] for r in rows[:horizon]),
        "minimum_cash_above_reserve_cr": min(r["cash_cr"] - r["operating_cash_reserve_cr"] for r in rows[:horizon]),
        "maximum_financial_debt_cr": max(r["financial_debt_cr"] for r in rows[:horizon]),
        "funding_warning": any(r["funding_warning"] for r in rows[:horizon]),
    }


def main():
    inputs = json.loads((ROOT / "assumptions.json").read_text())
    out = {"classification": "DISCRETIONARY_SCENARIO_COMPARISON", "validation_evidence_units": 0,
           "independent_experiments": 0, "scenario_probabilities": None,
           "timing": inputs["timing"], "companies": {}}
    csv_rows, annual_rows = [], []
    for symbol, company in inputs["companies"].items():
        anchor_nopat = company["anchor_operating_nopat_cr"]
        marketcap = company["reference_price"] * company["model_diluted_shares"] / 10_000_000
        anchor_reserve = sum(s["anchor_revenue_cr"] for s in company["segments"]) * company["scenarios"]["working"]["operating_cash_reserve_fraction"]
        initial_excess_cash = company["opening_liquid_assets_after_known_actions_cr"] - anchor_reserve - company.get("opening_financial_debt_cr", 0)
        constant_multiple = (marketcap - initial_excess_cash) / anchor_nopat
        co = {"reference_price": company["reference_price"], "model_market_cap_cr": marketcap,
              "anchor_operating_nopat_cr": anchor_nopat, "constant_operating_multiple": constant_multiple,
              "anchor_excess_cash_cr": initial_excess_cash, "scenarios": {}}
        for name, scenario in company["scenarios"].items():
            rows = path(company, scenario)
            comparisons = []
            for horizon in (5, 10):
                base = compare(company, scenario, rows, horizon, scenario["exit_multiples"][str(horizon)])
                unchanged = compare(company, scenario, rows, horizon, constant_multiple)
                base["no_multiple_compression"] = unchanged
                comparisons.append(base)
                csv_rows.append({"symbol": symbol, "scenario": name, "years": horizon,
                                 "revenue_cr": round(base["revenue_cr"], 2),
                                 "operating_nopat_cr": round(base["operating_nopat_cr"], 2),
                                 "exit_multiple": base["exit_ev_to_operating_nopat"],
                                 "annualized_total_return_pct": round(100 * base["annualized_total_return"], 2),
                                 "no_compression_return_pct": round(100 * unchanged["annualized_total_return"], 2),
                                 "entry_at_8pct": round(base["entry_price_for_return_sensitivity"]["8"], 2),
                                 "entry_at_10pct": round(base["entry_price_for_return_sensitivity"]["10"], 2),
                                 "entry_at_12pct": round(base["entry_price_for_return_sensitivity"]["12"], 2)})
            frontier = []
            if name == "working":
                for horizon in (5, 10):
                    for mult in company["frontier_multiples"]:
                        frontier.append(compare(company, scenario, rows, horizon, mult))
            co["scenarios"][name] = {"annual_paths": rows, "comparisons": comparisons, "multiple_frontier": frontier}
            for row in rows:
                annual_rows.append({"symbol": symbol, "scenario": name, **{k: v for k, v in row.items() if k != "segment_revenue_cr"}})
        if company.get("excluded_other_bank_balances_cr", 0):
            optimistic_cash = copy.deepcopy(company)
            optimistic_cash["opening_liquid_assets_after_known_actions_cr"] += company["excluded_other_bank_balances_cr"]
            working = optimistic_cash["scenarios"]["working"]
            alternative_path = path(optimistic_cash, working)
            co["all_other_bank_balances_available_sensitivity"] = [
                compare(optimistic_cash, working, alternative_path, horizon, working["exit_multiples"][str(horizon)])
                for horizon in (5, 10)
            ]
            co["base_cash_convention"] = "All September other-bank balances excluded as unavailable. They are neither funding nor terminal cash. Alternative restores all, not a claim they are unrestricted."
        out["companies"][symbol] = co
    if "bounded_comparator" in inputs:
        comparator = inputs["bounded_comparator"]
        issued = comparator["rounded_issued_shares"]
        cap = comparator["reference_price"] * issued / 10_000_000
        out["bounded_comparator"] = {
            **comparator,
            "approximate_market_cap_cr": cap,
            "equity_value_to_guided_exit_sales_runrate": cap / comparator["issuer_guided_FY28_exit_annual_sales_runrate_cr"],
            "scope_warning": "Not a sixth full underwriting. Paid-up capital is rounded and complete option dilution is not verified. Market capitalization divided by issuer-guided exit run-rate is only a scale comparison, not an FY28 sales multiple, target price, or fair-value model.",
        }
    (ROOT / "scenario_results.json").write_text(json.dumps(out, indent=2) + "\n")
    for filename, records in (("scenario_comparison.csv", csv_rows), ("annual_paths.csv", annual_rows)):
        with (ROOT / filename).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    print(json.dumps({s: {"reference_price": c["reference_price"], "constant_operating_multiple": c["constant_operating_multiple"]} for s, c in out["companies"].items()}, indent=2))
    print((ROOT / "scenario_comparison.csv").read_text())


if __name__ == "__main__":
    main()
