"""Deterministic conditional owner-cash paths. No network or portfolio actions."""

from __future__ import annotations

import copy
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def npv(rate: float, flows: list[float]) -> float:
    return math.fsum(v / (1.0 + rate) ** t for t, v in enumerate(flows))


def irr(flows: list[float]) -> float | None:
    if not any(v > 0 for v in flows[1:]):
        return None
    low, high = -0.999, 10.0
    if npv(low, flows) * npv(high, flows) > 0:
        return None
    for _ in range(180):
        mid = (low + high) / 2.0
        if npv(mid, flows) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def capex(revenue: float, delta: float, year: int, scenario: dict, shared: dict) -> float:
    floor = shared["maintenance_capex_floor_revenue_ratio"] * revenue
    program = shared["strategic_capex_floor"][year - 1] if year <= 10 else 0.0
    return max(
        scenario["capex_revenue_ratio"] * revenue,
        floor + program,
        floor + max(delta, 0.0) / shared["incremental_fixed_asset_sales_productivity"],
    )


def current_multiple(inputs: dict) -> dict:
    r, p = inputs["reference"], inputs["reported"]
    ebit = math.fsum([
        p["marine_ttm_revenue"] * p["marine_indicative_post_ifrs18_margin"],
        p["energy_ttm_revenue"] * p["energy_indicative_post_ifrs18_margin"],
    ])
    s = inputs["shared_assumptions"]
    cash_ebit = math.fsum([ebit, s["rou_depreciation_base"], -s["cash_lease_base"]])
    gross_debt_enterprise_proxy = math.fsum([
        r["price"] * r["shares_million"], p["nonlease_financial_debt_september30"]
    ])
    return {
        "post_ifrs18_indicative_ebit": ebit,
        "post_cash_rent_ebit": cash_ebit,
        "equity_value_all_issued_shares": r["price"] * r["shares_million"],
        "gross_debt_enterprise_proxy_no_surplus_cash_deducted": gross_debt_enterprise_proxy,
        "alternative_ev_to_cash_rent_ebit": gross_debt_enterprise_proxy / cash_ebit,
    }


def simulate(inputs: dict, scenario: dict, name: str, shared_override: dict | None = None) -> dict:
    s = copy.deepcopy(inputs["shared_assumptions"])
    if shared_override:
        s.update(shared_override)
    r, p = inputs["reference"], inputs["reported"]
    marine = p["marine_ttm_revenue"]
    energy = p["energy_ttm_revenue"]
    cash = p["cash_excluding_held_for_sale_september30"]
    shares = r["shares_million"]
    rows = []
    failure = None
    for index in range(10):
        year = index + 1
        previous_revenue = marine + energy
        marine *= 1.0 + scenario["marine_growth"][index]
        energy *= 1.0 + scenario["energy_growth"][index]
        revenue = marine + energy
        revenue_increment = revenue - previous_revenue
        ebit = math.fsum([
            marine * scenario["marine_margin"][index],
            energy * scenario["energy_margin"][index],
        ])
        rou_depreciation = s["rou_depreciation_base"] * (1.0 + s["lease_growth_rate"]) ** year
        cash_lease = s["cash_lease_base"] * (1.0 + s["lease_growth_rate"]) ** year
        cash_rent_ebit = math.fsum([ebit, rou_depreciation, -cash_lease])
        interest = p["nonlease_financial_debt_september30"] * s["debt_interest_rate_year1"] if year == 1 else 0.0
        pretax = cash_rent_ebit - interest
        taxes = max(pretax, 0.0) * s["tax_rate"]
        minority = max(pretax - taxes, 0.0) * s["noncontrolling_cash_share_rate"]
        owner_profit = math.fsum([pretax, -taxes, -minority])
        nonlease_depreciation = revenue * s["nonlease_depreciation_revenue_ratio"]
        total_capex = capex(revenue, revenue_increment, year, scenario, s)
        growth_working_capital = max(revenue_increment, 0.0) * s["incremental_working_capital_rate"]
        advance_runoff = scenario["advance_runoff"][index]
        warranty = scenario["warranty_cash_above_normal"][index]
        valo = scenario["valo_cash_support"][index]
        debt_repayment = s["all_nonlease_debt_repayment_year1"] if year == 1 else 0.0
        debt_fee = debt_repayment * s["debt_early_retirement_fee_rate"]
        recurring_owner_cash = math.fsum([owner_profit, nonlease_depreciation, -total_capex, -growth_working_capital])
        total_owner_cash_before_payout = math.fsum([
            recurring_owner_cash, -advance_runoff, -warranty, -valo, -debt_repayment, -debt_fee
        ])
        cash_before_dividend = cash + total_owner_cash_before_payout
        cash_floor = max(s["minimum_cash_floor_absolute"], s["minimum_cash_floor_revenue_ratio"] * revenue)
        desired_dividend = max(owner_profit, 0.0) * s["ordinary_payout_rate"]
        actual_dividend = min(desired_dividend, max(0.0, cash_before_dividend - cash_floor))
        closing_cash = cash_before_dividend - actual_dividend
        shares *= 1.0 + s["future_share_dilution_rate"]
        row = {
            "scenario": name, "year": year, "marine_revenue": marine, "energy_revenue": energy,
            "revenue": revenue, "revenue_increment": revenue_increment,
            "marine_ebit_margin": scenario["marine_margin"][index],
            "energy_ebit_margin": scenario["energy_margin"][index],
            "post_ifrs18_ebit": ebit, "rou_depreciation_addback": rou_depreciation,
            "cash_lease_principal_and_interest": cash_lease, "ebit_after_cash_rent": cash_rent_ebit,
            "nonlease_interest": interest, "cash_tax": taxes, "noncontrolling_cash_claim": minority,
            "normalized_owner_profit": owner_profit, "nonlease_depreciation_addback": nonlease_depreciation,
            "total_cash_capex": total_capex, "growth_working_capital": growth_working_capital,
            "advance_runoff": advance_runoff, "additional_warranty_cash": warranty,
            "valo_cash_support": valo, "nonlease_debt_repaid": debt_repayment, "debt_fee": debt_fee,
            "recurring_owner_cash_before_opening_claims": recurring_owner_cash,
            "owner_cash_after_all_modeled_uses": total_owner_cash_before_payout,
            "opening_cash": cash, "cash_before_dividend": cash_before_dividend,
            "minimum_operating_cash": cash_floor, "desired_dividend": desired_dividend,
            "dividend_paid": actual_dividend, "dividend_shortfall": desired_dividend - actual_dividend,
            "closing_cash": closing_cash, "shares_million": shares,
            "dividend_per_share": actual_dividend / shares,
            "reserve_gap_before_payout": max(0.0, cash_floor - cash_before_dividend),
            "cash_identity_residual": math.fsum([closing_cash, -cash, -total_owner_cash_before_payout, actual_dividend]),
        }
        rows.append(row)
        if cash_before_dividend < cash_floor - 1e-8:
            failure = {
                "year": year, "cash_before_dividend": cash_before_dividend, "required_operating_cash": cash_floor,
                "additional_cash_required": cash_floor - cash_before_dividend,
                "scope": "Breach of this model's operating reserve without new borrowing, payout already zero. Not legal insolvency or proof disclosed facilities cannot be used. No post-failure valuation.",
            }
            break
        cash = closing_cash
    outputs = {"name": name, "funded": failure is None, "failure": failure, "annual": rows, "horizons": {}}
    analytical_multiple = current_multiple(inputs)["alternative_ev_to_cash_rent_ebit"]
    for horizon in [5, 10]:
        if len(rows) < horizon or (failure and failure["year"] <= horizon):
            outputs["horizons"][str(horizon)] = {"cash_irr": None, "alternative_irr": None, "reason": "Unfunded operating reserve under stated no-new-debt policy"}
            continue
        last = rows[horizon - 1]
        tg = s["terminal_growth_rate"]
        next_revenue = last["revenue"] * (1.0 + tg)
        next_ebit = last["post_ifrs18_ebit"] * (1.0 + tg)
        next_rou = last["rou_depreciation_addback"] * (1.0 + s["lease_growth_rate"])
        next_rent = last["cash_lease_principal_and_interest"] * (1.0 + s["lease_growth_rate"])
        next_cash_ebit = math.fsum([next_ebit, next_rou, -next_rent])
        next_profit = next_cash_ebit * (1.0 - s["tax_rate"]) * (1.0 - s["noncontrolling_cash_share_rate"])
        next_depreciation = next_revenue * s["nonlease_depreciation_revenue_ratio"]
        next_capex = capex(next_revenue, next_revenue - last["revenue"], 11, scenario, s)
        next_growth_wc = (next_revenue - last["revenue"]) * s["incremental_working_capital_rate"]
        next_floor = max(s["minimum_cash_floor_absolute"], s["minimum_cash_floor_revenue_ratio"] * next_revenue)
        floor_increment = max(next_floor - last["minimum_operating_cash"], 0.0)
        sustainable_owner_cash = math.fsum([next_profit, next_depreciation, -next_capex, -next_growth_wc, -floor_increment])
        excess_cash = max(0.0, last["closing_cash"] - last["minimum_operating_cash"])
        enterprise_cash_value = sustainable_owner_cash * s["terminal_owner_cash_multiple"]
        alternative_enterprise_value = last["ebit_after_cash_rent"] * analytical_multiple
        terminal_equity = enterprise_cash_value + excess_cash
        alternative_terminal_equity = alternative_enterprise_value + excess_cash
        dividends = [row["dividend_per_share"] for row in rows[:horizon]]
        initial = -r["price"] * (1.0 + r["entry_cost_rate"])
        terminal_per_share_net = terminal_equity / last["shares_million"] * (1.0 - r["exit_cost_rate"])
        alternative_terminal_per_share_net = alternative_terminal_equity / last["shares_million"] * (1.0 - r["exit_cost_rate"])
        flows = [initial, *dividends]
        flows[-1] += terminal_per_share_net
        alternative_flows = [initial, *dividends]
        alternative_flows[-1] += alternative_terminal_per_share_net
        entries = {}
        for hurdle in [0.10, 0.12, 0.15]:
            entries[str(hurdle)] = npv(hurdle, [0.0, *flows[1:]]) / (1.0 + r["entry_cost_rate"])
        exit_grid = {}
        for multiple in [16.0, 20.0, 24.0]:
            grid_flows = [initial, *dividends]
            grid_flows[-1] += (sustainable_owner_cash * multiple + excess_cash) / last["shares_million"] * (1.0 - r["exit_cost_rate"])
            exit_grid[str(multiple)] = irr(grid_flows)
        cash_return = irr(flows)
        outputs["horizons"][str(horizon)] = {
            "cash_irr": cash_return, "alternative_irr": irr(alternative_flows),
            "terminal_growth": tg, "next_year_revenue": next_revenue,
            "next_year_owner_profit": next_profit, "next_year_nonlease_depreciation": next_depreciation,
            "next_year_total_cash_capex": next_capex, "next_year_growth_working_capital": next_growth_wc,
            "next_year_operating_cash_increment": floor_increment,
            "sustainable_next_year_owner_cash": sustainable_owner_cash,
            "sustainable_next_year_owner_cash_per_share": sustainable_owner_cash / last["shares_million"],
            "terminal_equity_value": terminal_equity, "terminal_excess_cash": excess_cash,
            "terminal_equity_per_share_before_cost": terminal_equity / last["shares_million"],
            "cash_receipts_per_initial_share": flows,
            "alternative_cash_receipts_per_initial_share": alternative_flows,
            "entry_references_for_illustrative_returns": entries, "cash_multiple_grid_irr": exit_grid,
            "terminal_share_of_undiscounted_receipts": terminal_per_share_net / math.fsum(flows[1:]),
            "usd_irr_constant_fx": cash_return,
            "usd_irr_if_eur_depreciates_2pct_annually": (1.0 + cash_return) * 0.98 - 1.0,
            "usd_irr_if_eur_appreciates_2pct_annually": (1.0 + cash_return) * 1.02 - 1.0,
        }
    outputs["totals"] = {
        "rows": len(rows), "capex": math.fsum(x["total_cash_capex"] for x in rows),
        "growth_working_capital": math.fsum(x["growth_working_capital"] for x in rows),
        "advance_runoff": math.fsum(x["advance_runoff"] for x in rows),
        "dividends": math.fsum(x["dividend_paid"] for x in rows),
        "debt_repayment": math.fsum(x["nonlease_debt_repaid"] for x in rows),
        "minimum_cash_buffer_after_payout": min(x["closing_cash"] - x["minimum_operating_cash"] for x in rows),
    }
    return outputs


def main() -> None:
    inputs = json.loads((HERE / "inputs.json").read_text())
    core = {name: simulate(inputs, scenario, name) for name, scenario in inputs["scenarios"].items()}
    working = inputs["scenarios"]["working"]
    flat = copy.deepcopy(working)
    flat["marine_margin"] = [inputs["reported"]["marine_indicative_post_ifrs18_margin"]] * 10
    flat["energy_margin"] = [inputs["reported"]["energy_indicative_post_ifrs18_margin"]] * 10
    capital = copy.deepcopy(working)
    capital["capex_revenue_ratio"] = 0.05
    unwind = copy.deepcopy(working)
    unwind["advance_runoff"] = [700.0, 400.0, 300.0] + [0.0] * 7
    shock = copy.deepcopy(inputs["scenarios"]["adverse"])
    shock["advance_runoff"] = [1900.0] + [0.0] * 9
    shock["warranty_cash_above_normal"] = [300.0] + [0.0] * 9
    shock["valo_cash_support"] = [150.0] + [0.0] * 9
    probes = {
        "working_flat_margins": simulate(inputs, flat, "working_flat_margins"),
        "working_capex_5pct_and_productivity_4": simulate(inputs, capital, "working_capex_5pct_and_productivity_4", {"incremental_fixed_asset_sales_productivity": 4.0}),
        "working_full_280m_program_remaining": simulate(inputs, working, "working_full_280m_program_remaining", {"strategic_capex_floor": [130.0, 100.0, 50.0] + [0.0] * 7}),
        "working_additional_uncompensated_dilution_025pct": simulate(inputs, working, "working_additional_uncompensated_dilution_025pct", {"future_share_dilution_rate": 0.0025}),
        "working_advance_runoff_1400m": simulate(inputs, unwind, "working_advance_runoff_1400m"),
        "capital_cycle_funding_shock": simulate(inputs, shock, "capital_cycle_funding_shock"),
    }
    p = inputs["reported"]
    results = {
        "schema_version": "wartsila-funded-cash-results-v1", "assessment_date": inputs["assessment_date"],
        "reference": inputs["reference"], "current_analytical_valuation": current_multiple(inputs),
        "historical_cash_bridge": {
            "consolidated_cfo_less_capex": p["nine_month_cfo_consolidated"] - p["nine_month_cash_capex_consolidated"],
            "continuing_cfo": p["nine_month_cfo_consolidated"] - p["nine_month_cfo_storage"],
            "continuing_cash_capex": p["nine_month_cash_capex_consolidated"] - p["nine_month_cash_capex_storage"],
            "continuing_cfo_less_capex_before_lease_and_other_owner_claims": math.fsum([p["nine_month_cfo_consolidated"], -p["nine_month_cfo_storage"], -p["nine_month_cash_capex_consolidated"], p["nine_month_cash_capex_storage"]]),
            "consolidated_timing_residual_not_normalized_cash": math.fsum([p["nine_month_cfo_consolidated"], -p["nine_month_working_capital_source_consolidated"], -p["nine_month_cash_capex_consolidated"]]),
        },
        "core": core, "dependent_sensitivities": probes,
        "checks": {
            "scenario_weights": None, "independent_market_trials": 0,
            "cash_identity_max_absolute_residual": max(abs(r["cash_identity_residual"]) for case in [*core.values(), *probes.values()] for r in case["annual"]),
            "core_annual_rows": math.fsum(len(x["annual"]) for x in core.values()),
            "dependent_annual_rows_including_failure": math.fsum(len(x["annual"]) for x in probes.values()),
            "scope": "Conditional funded scenarios and dependent arithmetic sensitivities, not calibrated investment forecasts.",
        },
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n")
    rows = [r for case in [*core.values(), *probes.values()] for r in case["annual"]]
    with (HERE / "annual_ledger.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"core": {n: {"funded": x["funded"], "horizons": {h: {k: v for k, v in y.items() if k in ["cash_irr", "alternative_irr"]} for h, y in x["horizons"].items()}} for n, x in core.items()}, "checks": results["checks"]}, indent=2))


if __name__ == "__main__":
    main()
