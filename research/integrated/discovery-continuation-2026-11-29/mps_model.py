#!/usr/bin/env python3
"""MPS funded owner-cash scenarios, prepared 29 November 2026.

Amounts are INR crore, shares are crore, prices are INR per share.
Forward years are twelve-month periods after the valuation date, not fiscal
year earnings forecasts. Scenarios have no probabilities. Standard library only.
Run: python mps_model.py [--output model-output.json]
"""
from __future__ import annotations
import argparse
from copy import deepcopy
import json

PRICE = 2097.50
ISSUED_SHARES_CR = 1.7105816
# Deliberately retains 134,258 trust-held issued shares and adds all 43,087
# granted options, with no exercise proceeds. This is a conservative claim
# count, not an assertion that every claim is currently externally held.
STARTING_DILUTED_SHARES_CR = 1.7148903
PREFERENCES = (0.08, 0.10, 0.12)
BENCHMARK_ANNUAL_EFFECTIVE = 0.07413014200624968
START_REVENUE = {
    "research_ex_aje": 104.00 * 4,
    "aje": (129.82 - 104.00) * 4,
    "education_ex_unbound": (68.68 - 21.07) * 4,
    "unbound": 21.07 * 4,
    "corporate_learning": 25.79 * 4,
}
H1_ANNUALIZED_REVENUE = {
    "research_ex_aje": 201.46 * 2,
    "aje": (253.05 - 201.46) * 2,
    "education_ex_unbound": (142.09 - 41.64) * 2,
    "unbound": 41.64 * 2,
    "corporate_learning": 53.39 * 2,
}
# Reported TTM omits Unbound before the February 2026 acquisition. Replace
# only its included 11.8292+41.64 with H1 annualized 83.28 for a full-scope
# diagnostic. Keep current Q2 segment mix. This is not exact pro-forma TTM.
TTM_REVENUE_CR = 768.3638 + 448.53 - 380.72
TTM_FULL_SCOPE_DIAGNOSTIC_CR = TTM_REVENUE_CR - (11.8292 + 41.64) + 83.28

# Each growth tuple is year 1, years 2-5, years 6-10.
# Each margin tuple is year 1 and year 10, linearly interpolated.
SCENARIOS = {
    "adverse": {
        "growth": {
            "research_ex_aje": (-0.05, 0.02, 0.00),
            "aje": (-0.20, -0.12, -0.10),
            "education_ex_unbound": (-0.08, 0.00, 0.00),
            "unbound": (0.03, 0.03, 0.02),
            "corporate_learning": (-0.05, 0.01, 0.00),
        },
        "margins": {
            "research_ex_aje": (0.40, 0.35), "aje": (0.25, 0.20),
            "education_ex_unbound": (0.28, 0.25), "unbound": (0.17, 0.18),
            "corporate_learning": (0.16, 0.18),
        },
        "overhead_ratio": 0.065, "tax_rate": 0.30, "capex_ratio": 0.032,
        "lease_cash_ratio": 0.010, "ordinary_tax_depreciation_ratio": 0.012,
        "equity_sbc_addback_ratio": 0.002, "working_capital_ratio": 0.15,
        "year1_collection_loss_cr": 25.0, "dilution": 0.005,
        "acquisition_spend_cr": [100, 40, 40, 40, 40, 25, 25, 25, 25, 25],
        "acquisition_owner_cash_yield": 0.04, "acquisition_cash_growth": 0.00,
        "payout_after_year1": 0.25, "terminal_cash_multiple": 10.0,
        "opening_operating_liquidity_cr": 80.0, "liquidity_growth": 0.03,
        "legacy_claim_reserve_cr": 25.0,
    },
    "base": {
        "growth": {
            "research_ex_aje": (0.10, 0.10, 0.06),
            "aje": (-0.05, -0.05, -0.03),
            "education_ex_unbound": (0.02, 0.03, 0.02),
            "unbound": (0.10, 0.10, 0.06),
            "corporate_learning": (0.08, 0.06, 0.04),
        },
        "margins": {
            "research_ex_aje": (0.475, 0.43), "aje": (0.35, 0.30),
            "education_ex_unbound": (0.35, 0.32), "unbound": (0.21, 0.24),
            "corporate_learning": (0.24, 0.23),
        },
        "overhead_ratio": 0.058, "tax_rate": 0.275, "capex_ratio": 0.025,
        "lease_cash_ratio": 0.0085, "ordinary_tax_depreciation_ratio": 0.012,
        "equity_sbc_addback_ratio": 0.002, "working_capital_ratio": 0.10,
        "year1_collection_loss_cr": 0.0, "dilution": 0.003,
        "acquisition_spend_cr": [100, 50, 50, 50, 50, 40, 40, 40, 40, 40],
        "acquisition_owner_cash_yield": 0.08, "acquisition_cash_growth": 0.03,
        "payout_after_year1": 0.40, "terminal_cash_multiple": 14.0,
        "opening_operating_liquidity_cr": 80.0, "liquidity_growth": 0.05,
        "legacy_claim_reserve_cr": 25.0,
    },
    "favorable": {
        "growth": {
            "research_ex_aje": (0.15, 0.15, 0.08),
            "aje": (0.00, 0.03, 0.03),
            "education_ex_unbound": (0.07, 0.07, 0.04),
            "unbound": (0.15, 0.15, 0.10),
            "corporate_learning": (0.10, 0.10, 0.06),
        },
        "margins": {
            "research_ex_aje": (0.485, 0.47), "aje": (0.38, 0.35),
            "education_ex_unbound": (0.37, 0.35), "unbound": (0.25, 0.28),
            "corporate_learning": (0.26, 0.26),
        },
        "overhead_ratio": 0.055, "tax_rate": 0.26, "capex_ratio": 0.025,
        "lease_cash_ratio": 0.0085, "ordinary_tax_depreciation_ratio": 0.012,
        "equity_sbc_addback_ratio": 0.002, "working_capital_ratio": 0.08,
        "year1_collection_loss_cr": 0.0, "dilution": 0.002,
        "acquisition_spend_cr": [100, 60, 60, 60, 60, 50, 50, 50, 50, 50],
        "acquisition_owner_cash_yield": 0.12, "acquisition_cash_growth": 0.05,
        "payout_after_year1": 0.60, "terminal_cash_multiple": 18.0,
        "opening_operating_liquidity_cr": 80.0, "liquidity_growth": 0.06,
        "legacy_claim_reserve_cr": 25.0,
    },
}


def historical_bridge():
    inputs = {
        "fy25": {"cfo": 100.8986, "ppe": 6.2247, "intangibles": 0.6062,
                 "development": 1.7891, "lease_principal": 4.2853,
                 "finance_interest": 0.4936, "lease_interest": 0.6610,
                 "acquisition_cash": 0.0},
        "fy26": {"cfo": 196.7953, "ppe": 7.7379, "intangibles": 0.5208,
                 "development": 0.2117, "lease_principal": 3.5781,
                 "finance_interest": 0.6137, "lease_interest": 1.1863,
                 "acquisition_cash": 130.0579},
        "h1fy26": {"cfo": 104.77, "ppe": 3.81, "intangibles": 0.13,
                   "development": 0.32, "lease_principal": 1.05,
                   "finance_interest": 0.57, "lease_interest": 0.50,
                   "acquisition_cash": 0.0},
        "h1fy27": {"cfo": 113.15, "ppe": 7.29, "intangibles": 2.95,
                   "development": 0.11, "lease_principal": 3.06,
                   "finance_interest": 1.26, "lease_interest": 0.70,
                   "acquisition_cash": 11.30},
    }
    costs = ("ppe", "intangibles", "development", "lease_principal",
             "finance_interest", "lease_interest")
    for v in inputs.values():
        v["selected_cash_before_acquisitions"] = v["cfo"] - sum(v[k] for k in costs)
        v["selected_cash_after_acquisitions"] = v["selected_cash_before_acquisitions"] - v["acquisition_cash"]
    inputs["ttm"] = {
        k: inputs["fy26"][k] + inputs["h1fy27"][k] - inputs["h1fy26"][k]
        for k in inputs["fy26"]
    }
    # H1FY26 separately disclosed 0.15cr upfront right-of-use acquisition cash.
    # The published bridge above preserves the old selected-cash definition.
    inputs["h1fy26"]["additional_upfront_rou_cash"] = 0.15
    inputs["h1fy26"]["cash_after_upfront_rou"] = inputs["h1fy26"]["selected_cash_before_acquisitions"] - 0.15
    inputs["ttm"]["note"] = "FY26 annual ROU cash is not a separate line. Do not invent a TTM ROU adjustment. Forecast deducts full recurring lease cash and capex."
    return inputs


def present_value(cashflows, rate):
    return sum(c / ((1 + rate) ** i) for i, c in enumerate(cashflows, 1))


def irr(price, receipts):
    lo, hi = -0.95, 2.0
    for _ in range(180):
        mid = (lo + hi) / 2
        if present_value(receipts, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def run_model(params, horizon=10, price=PRICE, terminal_multiple=None,
              extra_annual_cost_cr=0.0, opening_cash_shock_cr=0.0,
              terminal_retained_cash_recovery=1.0, starting_revenue=None):
    """Cash is retained once. No treasury earnings or free unfunded deals.

    Acquisition cohorts generate cash one full year after purchase. Both the
    initial yield and every later year's growth are NET of their own taxes,
    maintenance AND growth reinvestment, working capital, operating liquidity,
    leases and minority claims. These are explicit assumed NET cash outcomes,
    not measured historical acquisition ROIC or free acquired revenue growth.
    Terminal operations include acquired cohorts, no
    future acquisitions. Year-N deal earns its first cash in N+1. Terminal cash
    excludes treasury yield, acquisition spending and new deals after the exit.
    """
    p = params
    revenue = deepcopy(START_REVENUE if starting_revenue is None else starting_revenue)
    prev_total = sum(revenue.values())
    # Exclude all other bank balances (11.85cr), including customer and earmarked
    # cash. Deduct operating liquidity and legacy claims before valuing excess.
    opening_verified_liquid = 95.18 + 57.96
    reserve = p["opening_operating_liquidity_cr"]
    retained = opening_verified_liquid - reserve - p["legacy_claim_reserve_cr"] - opening_cash_shock_cr
    shares = STARTING_DILUTED_SHARES_CR
    rows = []
    cohorts = []
    receipts = []
    min_retained = retained
    for year in range(1, horizon + 2):
        stage = 0 if year == 1 else (1 if year <= 5 else 2)
        for k in revenue:
            revenue[k] *= 1 + p["growth"][k][stage]
        total = sum(revenue.values())
        fraction = min(year - 1, 9) / 9
        margins = {k: a + (b - a) * fraction for k, (a, b) in p["margins"].items()}
        gross_segment_ebitda = sum(revenue[k] * margins[k] for k in revenue)
        overhead = total * p["overhead_ratio"]
        ebitda = gross_segment_ebitda - overhead
        equity_sbc_addback = total * p["equity_sbc_addback_ratio"]
        lease_cash = total * p["lease_cash_ratio"]
        ordinary_tax_depreciation = total * p["ordinary_tax_depreciation_ratio"]
        cash_tax = max(0, ebitda - lease_cash - ordinary_tax_depreciation) * p["tax_rate"]
        capex = total * p["capex_ratio"]
        wc = max(0, total - prev_total) * p["working_capital_ratio"]
        collection_loss = p["year1_collection_loss_cr"] if year == 1 else 0.0
        organic_owner_cash = ebitda + equity_sbc_addback - lease_cash - cash_tax - capex - wc - collection_loss - extra_annual_cost_cr
        acquired_owner_cash = sum(cost * p["acquisition_owner_cash_yield"] * (1 + p["acquisition_cash_growth"]) ** (year - bought - 1)
                                  for bought, cost in cohorts if bought < year)
        reserve_next = reserve * (1 + p["liquidity_growth"])
        reserve_addition = reserve_next - reserve
        owner_cash_before_deals = organic_owner_cash + acquired_owner_cash - reserve_addition
        # Forward cash used solely for the terminal multiple. No extra share
        # issue after the exit or extra future purchase is assumed.
        if year == horizon + 1:
            terminal_cash = owner_cash_before_deals
            break
        purchase = p["acquisition_spend_cr"][year - 1]
        available = owner_cash_before_deals - purchase
        payout = 0.0 if year == 1 else max(0.0, available) * p["payout_after_year1"]
        retained += available - payout
        shares *= 1 + p["dilution"]
        min_retained = min(min_retained, retained)
        rows.append({
            "year": year, "revenue_by_segment_cr": deepcopy(revenue),
            "total_existing_business_revenue_cr": total,
            "segment_ebitda_margin": margins, "segment_ebitda_sum_cr": gross_segment_ebitda,
            "unallocated_operating_cost_cr": overhead, "operating_ebitda_cr": ebitda,
            "operating_ebitda_margin": ebitda / total,
            "equity_sbc_addback_cr": equity_sbc_addback, "cash_lease_principal_and_interest_cr": lease_cash,
            "ordinary_tax_depreciation_cr": ordinary_tax_depreciation, "cash_tax_cr": cash_tax,
            "all_ppe_software_development_capex_cr": capex, "working_capital_funding_cr": wc,
            "collection_loss_cr": collection_loss, "organic_owner_cash_cr": organic_owner_cash,
            "prior_acquisition_cohorts_owner_cash_cr": acquired_owner_cash,
            "operating_liquidity_addition_cr": reserve_addition,
            "owner_cash_before_new_acquisitions_cr": owner_cash_before_deals,
            "new_acquisition_cash_cr": purchase, "cash_available_after_acquisitions_cr": available,
            "dividend_cr": payout, "retained_excess_cash_cr": retained,
            "operating_liquidity_cr": reserve_next, "shares_cr": shares,
            "dividend_per_share": payout / shares,
        })
        receipts.append(payout / shares)
        cohorts.append((year, purchase))
        prev_total = total
        reserve = reserve_next
    multiple = p["terminal_cash_multiple"] if terminal_multiple is None else terminal_multiple
    exit_business_value = terminal_cash * multiple
    exit_equity_value = exit_business_value + retained * terminal_retained_cash_recovery
    exit_per_share = exit_equity_value / shares
    receipts[-1] += exit_per_share
    values = {f"{r:.0%}": present_value(receipts, r) for r in PREFERENCES}
    return {
        "horizon_years": horizon, "entry_price": price, "rows": rows,
        "terminal_next_year_owner_cash_cr": terminal_cash, "terminal_cash_multiple": multiple,
        "terminal_business_value_cr": exit_business_value, "terminal_retained_cash_cr": retained,
        "terminal_retained_cash_recovery": terminal_retained_cash_recovery,
        "terminal_equity_value_cr": exit_equity_value, "terminal_shares_cr": shares,
        "exit_value_per_share": exit_per_share, "cash_receipts_per_share": receipts,
        "modeled_irr": irr(price, receipts), "values_per_share": values,
        "minimum_retained_excess_cash_cr": min_retained,
        "funded_without_external_borrowing": min_retained >= -1e-8,
        "cumulative_acquisition_cash_cr": sum(p["acquisition_spend_cr"][:horizon]),
        "terminal_share_of_pv_at_10pct": (exit_per_share / 1.10 ** horizon) / values["10%"],
    }


def reverse_multiple(params, horizon, preference, price=PRICE):
    m0 = run_model(params, horizon, price, terminal_multiple=0.0)
    needed_terminal_price = (price - present_value(m0["cash_receipts_per_share"], preference)) * (1 + preference) ** horizon
    return needed_terminal_price * m0["terminal_shares_cr"] / m0["terminal_next_year_owner_cash_cr"]


def solve_scalar(fn, target, lo, hi):
    """Monotonic increasing function bisection for explicit reverse assumptions."""
    for _ in range(120):
        mid = (lo + hi) / 2
        if fn(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def build_output():
    results = {name: {str(h): run_model(p, h) for h in (5, 10)} for name, p in SCENARIOS.items()}
    base = SCENARIOS["base"]
    stress = {}
    for label, kwargs in {
        "extra_annual_capex_10cr": {"extra_annual_cost_cr": 10},
        "extra_upfront_claim_25cr": {"opening_cash_shock_cr": 25},
        "terminal_multiple_10x": {"terminal_multiple": 10},
        "terminal_multiple_18x": {"terminal_multiple": 18},
        "half_retained_cash_recovered": {"terminal_retained_cash_recovery": 0.5},
    }.items():
        stress[label] = {str(h): run_model(base, h, **kwargs) for h in (5, 10)}
    p = deepcopy(base)
    p["acquisition_spend_cr"] = [0] * 10
    stress["no_new_acquisitions_no_free_acquired_growth"] = {str(h): run_model(p, h) for h in (5, 10)}
    p = deepcopy(base)
    p["acquisition_owner_cash_yield"] = 0.0
    stress["acquisitions_spent_but_zero_cash_return"] = {str(h): run_model(p, h) for h in (5, 10)}
    p = deepcopy(base)
    p["payout_after_year1"] = 0.0
    stress["no_dividends_all_cash_retained_at_zero_yield"] = {str(h): run_model(p, h) for h in (5, 10)}
    p = deepcopy(base)
    p["payout_after_year1"] = 1.0
    stress["full_payout_after_year1_and_funded_acquisitions"] = {str(h): run_model(p, h) for h in (5, 10)}
    stress["h1_annualized_segment_revenue"] = {
        str(h): run_model(base, h, starting_revenue=H1_ANNUALIZED_REVENUE) for h in (5, 10)
    }
    diagnostic = {k: v * TTM_FULL_SCOPE_DIAGNOSTIC_CR / sum(START_REVENUE.values())
                  for k, v in START_REVENUE.items()}
    stress["ttm_full_scope_revenue_diagnostic_current_segment_mix"] = {
        str(h): run_model(base, h, starting_revenue=diagnostic) for h in (5, 10)
    }
    reverse = {}
    for h in (5, 10):
        reverse[str(h)] = {}
        for r in PREFERENCES:
            key = f"{r:.0%}"
            def at_margin_shift(shift):
                p = deepcopy(base)
                p["margins"] = {k: (a + shift, b + shift) for k, (a, b) in p["margins"].items()}
                m = run_model(p, h)
                return present_value(m["cash_receipts_per_share"], r)
            shift = solve_scalar(at_margin_shift, PRICE, -0.15, 0.20)
            reverse[str(h)][key] = {
                "required_exit_cash_multiple_if_base_operations": reverse_multiple(base, h, r),
                "required_uniform_segment_margin_shift_pp_at_14x_exit": shift * 100,
            }
    # Verify arithmetic identities rather than implementation-mirroring tests.
    hist = historical_bridge()
    assert abs(hist["fy26"]["selected_cash_before_acquisitions"] - 182.9468) < 1e-7
    assert abs(hist["ttm"]["selected_cash_before_acquisitions"] - 182.3368) < 1e-7
    for name, horizons in results.items():
        for h, m in horizons.items():
            assert m["funded_without_external_borrowing"], (name, h, "unfunded")
            assert abs(present_value(m["cash_receipts_per_share"], m["modeled_irr"]) - PRICE) < 1e-6
    return {
        "version": "1.0", "as_of": "2026-11-29", "price_date": "2026-11-27",
        "symbol": "MPSLTD", "isin": "INE943D01017", "price": PRICE,
        "issued_shares_cr": ISSUED_SHARES_CR, "scenario_order": ["adverse", "base", "favorable"],
        "starting_diluted_shares_cr": STARTING_DILUTED_SHARES_CR,
        "probabilities": None, "starting_run_rate_revenue_cr": START_REVENUE,
        "run_rate_normalization": {
            "q2_annualized_total_cr": sum(START_REVENUE.values()),
            "h1_annualized_segments_cr": H1_ANNUALIZED_REVENUE,
            "h1_annualized_total_cr": sum(H1_ANNUALIZED_REVENUE.values()),
            "reported_ttm_revenue_cr": TTM_REVENUE_CR,
            "unbound_included_ttm_cr": 11.8292 + 41.64,
            "unbound_full_scope_h1_annualized_cr": 83.28,
            "ttm_full_scope_diagnostic_total_cr": TTM_FULL_SCOPE_DIAGNOSTIC_CR,
            "diagnostic_limitation": "Substitutes current Unbound H1 annual run rate and current Q2 segment mix. Not exact pro-forma TTM or a seasonality forecast.",
        },
        "historical_cash_bridge": hist, "assumptions": SCENARIOS, "results": results,
        "sensitivities": stress, "reverse_valuation": reverse,
        "benchmark_annual_effective": BENCHMARK_ANNUAL_EFFECTIVE,
        "base_10y_arithmetic_gap_to_sovereign_pp": (results["base"]["10"]["modeled_irr"] - BENCHMARK_ANNUAL_EFFECTIVE) * 100,
        "benchmark_note": "Scenario IRR minus dated pre-tax sovereign convention conversion, not calibrated expected or excess return."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", help="Optional exact JSON output path")
    args = parser.parse_args()
    output = build_output()
    encoded = json.dumps(output, indent=2, sort_keys=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(encoded + "\n")
    else:
        print(encoded)
