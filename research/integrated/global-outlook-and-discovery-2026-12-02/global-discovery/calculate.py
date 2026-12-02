#!/usr/bin/env python3
"""Bounded global discovery diagnostics, not a funded portfolio or trading model.

Run with Python 3.12 from any directory. Uses only the standard library.
Inputs retain issuer periods, units, source IDs and model limitations.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def irr(flows: list[float]) -> float:
    """Unique annual IRR for an initial outflow followed by nonnegative inflows."""
    if not flows or flows[0] >= 0 or any(x < 0 for x in flows[1:]):
        raise ValueError("Requires one initial outflow and nonnegative future cash flows")
    if sum(flows[1:]) <= 0:
        raise ValueError("At least one positive future cash flow is required")

    def npv(rate: float) -> float:
        return sum(v / (1 + rate) ** t for t, v in enumerate(flows))

    low, high = -0.99, 1.0
    while npv(high) > 0:
        high *= 2
    for _ in range(160):
        middle = (low + high) / 2
        if npv(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def eps_path(eps: float, growth: list[float], dilution: float) -> list[float]:
    path = []
    for rate in growth:
        eps *= (1 + rate) / (1 + dilution)
        path.append(eps)
    return path


def share_cash_flows(
    price: float, eps: list[float], payout: float, multiple: float, cost: float
) -> list[float]:
    flows = [-price * (1 + cost)] + [x * payout for x in eps]
    flows[-1] += eps[-1] * multiple * (1 - cost)
    return flows


def conditional_entry_price(flows: list[float], required_return: float, cost: float) -> float:
    return sum(v / (1 + required_return) ** t for t, v in enumerate(flows) if t) / (1 + cost)


def rounded(value):
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Nonfinite result")
        return round(value, 9)
    if isinstance(value, list):
        return [rounded(v) for v in value]
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return value


def calculate(data: dict) -> tuple[dict, list[dict]]:
    cost = data["conventions"]["entry_and_exit_cost_each"]
    fx = data["fx"]["currency_units_per_eur"]
    prices = data["prices"]
    facts = data["reported"]
    assumptions = data["assumptions"]
    result = {
        "scope": "Conditional discovery mathematics. No funded owner-cash forecast or trade instruction.",
        "comparison_price_date": data["conventions"]["comparison_price_date"],
        "prices_usd_reference": {
            name: info["close"] * fx["USD"] / fx[info["currency"]]
            for name, info in prices.items()
        },
        "fx": {
            "cny_per_hkd": fx["CNY"] / fx["HKD"],
            "inr_per_usd": fx["INR"] / fx["USD"],
            "usd_per_eur": fx["USD"],
            "twd_per_usd": data["fx"]["twd_per_usd"],
        },
    }
    annual = []

    w = facts["wartsila"]["values"]
    weps = w["fy2025_continuing_diluted_eps_eur"] - w["nine_month_2025_continuing_diluted_eps_eur"] + w["nine_month_2026_continuing_diluted_eps_eur"]
    result["wartsila_bridge"] = {
        "ttm_continuing_diluted_eps_eur": weps,
        "ttm_comparable_ebit_eur_million": w["fy2025_comparable_ebit"] - w["nine_month_2025_comparable_ebit"] + w["nine_month_2026_comparable_ebit"],
        "continuing_diluted_ttm_pe": prices["wartsila"]["close"] / weps,
        "nine_month_cfo_less_net_capex_eur_million": w["cfo"] - w["net_cash_capex"],
        "nine_month_cfo_without_wc_source_less_net_capex_eur_million": w["cfo"] - w["wc_source"] - w["net_cash_capex"],
        "cash_scope": "Consolidated cash flow includes discontinued operations. The 402m residual precedes unsplit lease/debt and other owner claims and is not normalized owner FCF.",
        "advance_balance_increase_eur_million": w["advances_end"] - w["advances_begin"],
        "no_net_cash_or_storage_jv_value_added_to_eps_model": True,
    }
    wa = assumptions["wartsila"]
    wrows = []
    for label, scenario in wa["paths"].items():
        full_eps = eps_path(weps, [scenario["growth_first_five_years"]] * 5 + [scenario["growth_years_six_to_ten"]] * 5, wa["annual_share_dilution"])
        for horizon in (5, 10):
            eps = full_eps[:horizon]
            flows = share_cash_flows(prices["wartsila"]["close"], eps, wa["dividend_payout"], scenario["exit_pe"], cost)
            local_irr = irr(flows)
            row = {
                "path": label, "years": horizon, "exit_pe": scenario["exit_pe"],
                "exit_eps_eur": eps[-1], "terminal_share_price_eur_before_cost": eps[-1] * scenario["exit_pe"],
                "cumulative_dividends_eur": sum(x * wa["dividend_payout"] for x in eps),
                "irr_eur": local_irr,
                "usd_irr_if_eur_depreciates_2pct_annually": (1 + local_irr) * 0.98 - 1,
                "usd_irr_constant_fx": local_irr,
                "usd_irr_if_eur_appreciates_2pct_annually": (1 + local_irr) * 1.02 - 1,
                "conditional_price_eur": {str(r): conditional_entry_price(flows, r, cost) for r in wa["return_sensitivities"]},
                "required_incremental_roe_first_five_years_simple_retention_identity": scenario["growth_first_five_years"] / (1 - wa["dividend_payout"]),
            }
            wrows.append(row)
            for year, (ep, cf) in enumerate(zip(eps, flows[1:]), 1):
                annual.append({"company": "wartsila", "path": label, "years": horizon, "year": year, "currency": "EUR", "eps": ep, "dividend": ep * wa["dividend_payout"], "terminal_sale_net_cost": ep * scenario["exit_pe"] * (1 - cost) if year == horizon else 0, "total_cash_flow": cf})
    result["wartsila_conditional_paths"] = wrows
    # Isolate exit-multiple sensitivity from the paired scenario assumptions.
    base_eps = eps_path(weps, [wa["paths"]["middle"]["growth_first_five_years"]] * 5, wa["annual_share_dilution"])
    result["wartsila_five_year_middle_growth_exit_pe_sensitivity"] = [
        {"exit_pe": m, "irr": irr(share_cash_flows(prices["wartsila"]["close"], base_eps, wa["dividend_payout"], m, cost))}
        for m in (18, 24, 30)
    ]

    me = facts["meli"]["values"]
    meps = me["nine_month_diluted_eps_usd"] * 4 / 3
    mbase = me["cfo"] + me["cfo_adjustments"] - me["increase_restricted_customer_funds_investments_and_cost_equity"] - me["capex"] - me["increase_net_loans"]
    result["meli_bridge"] = {
        "annualized_nine_month_eps_usd_not_ttm_or_forecast": meps,
        "price_to_annualized_nine_month_eps": prices["meli"]["close"] / meps,
        "nine_month_cash_residual_before_fintech_funding_usd_million": mbase,
        "nine_month_issuer_adjusted_fcf_usd_million": mbase + me["net_fintech_funding"],
        "nine_month_increase_available_cash_usd_million": mbase + me["net_fintech_funding"] + me["net_other_funding"] + me["other_flows"] + me["fx_flow"],
        "funding_scope": "Lender funding is part of business economics. Pre-funding residual is a diagnostic, not proof the franchise is unprofitable or financing is improper.",
    }
    ma = assumptions["meli"]
    mrows = []
    for label, scenario in ma["paths"].items():
        full_eps = eps_path(meps, [scenario["growth_first_five_years"]] * 5 + [scenario["growth_years_six_to_ten"]] * 5, ma["annual_share_dilution"])
        for horizon in (5, 10):
            eps = full_eps[:horizon]
            flows = share_cash_flows(prices["meli"]["close"], eps, 0, scenario["exit_pe"], cost)
            mrows.append({"path": label, "years": horizon, "exit_pe": scenario["exit_pe"], "exit_eps_usd": eps[-1], "irr_usd": irr(flows), "conditional_price_usd": {str(r): conditional_entry_price(flows, r, cost) for r in ma["return_sensitivities"]}})
            for year, (ep, cf) in enumerate(zip(eps, flows[1:]), 1):
                annual.append({"company": "meli", "path": label, "years": horizon, "year": year, "currency": "USD", "eps": ep, "dividend": 0, "terminal_sale_net_cost": cf, "total_cash_flow": cf})
    result["meli_conditional_paths"] = mrows
    result["meli_five_year_growth_exit_pe_grid"] = [
        {"aggregate_profit_growth": g, "exit_pe": m, "irr_usd": irr(share_cash_flows(prices["meli"]["close"], eps_path(meps, [g] * 5, ma["annual_share_dilution"]), 0, m, cost))}
        for g in (0.15, 0.20, 0.25, 0.30) for m in (25, 30, 40)
    ]
    result["meli_five_year_required_aggregate_profit_growth"] = [
        {"required_irr": r, "exit_pe": m, "required_growth": (prices["meli"]["close"] * (1 + cost) / (meps * m * (1 - cost))) ** (1 / 5) * (1 + r) * (1 + ma["annual_share_dilution"]) - 1}
        for r in ma["return_sensitivities"] for m in (25, 30, 40)
    ]

    te = facts["tencent"]["values"]
    ta = assumptions["tencent"]
    cny_hkd = fx["CNY"] / fx["HKD"]
    te_price = prices["tencent"]["close"]
    proxy_shares_billion = te["q3_diluted_weighted_average_shares_million"] / 1000
    result["tencent_bridge"] = {
        "q3_cash_bridge_reported_fcf_cny_billion": te["q3_cfo"] - te["q3_capex_cash_payments"] - te["q3_content_payments"] - te["q3_lease_payments"],
        "implied_compute_prepayments_cny_billion": te["q3_fcf_ex_compute_prepayments"] - te["q3_reported_fcf"],
        "reporting_rounding_residual_cny_billion": te["q3_reported_fcf"] - (te["q3_cfo"] - te["q3_capex_cash_payments"] - te["q3_content_payments"] - te["q3_lease_payments"]),
        "price_cny_reference": te_price * cny_hkd,
        "equity_value_cny_billion_q3_diluted_share_proxy": te_price * cny_hkd * proxy_shares_billion,
        "price_to_annualized_nine_month_ifrs_diluted_eps": te_price * cny_hkd / (te["nine_month_ifrs_diluted_eps_cny"] * 4 / 3),
        "cash_scope": "Compute prepayments are real cash outflows. Excluding them is a timing diagnostic, not an owner-cash addback. Future cash targets below must be after all economic owner claims.",
    }
    trows = []
    for years in (5, 10):
        for required in ta["return_sensitivities"]:
            terminal_net = te_price * (1 + cost) * (1 + required) ** years - sum(ta["annual_dividend_hkd"] * (1 + required) ** (years - t) for t in range(1, years + 1))
            terminal_gross = terminal_net / (1 - cost)
            for multiple in ta["terminal_owner_cash_multiples"]:
                cash_share_cny = terminal_gross * cny_hkd / multiple
                trows.append({"years": years, "required_irr_hkd_constant_fx_usd": required, "terminal_owner_cash_multiple": multiple, "terminal_share_price_hkd": terminal_gross, "required_owner_cash_per_share_cny": cash_share_cny, "same_denominator_group_equivalent_cny_billion": cash_share_cny * proxy_shares_billion})
    result["tencent_reverse_owner_cash_requirements"] = trows
    result["tencent_five_year_cash_recovery_sensitivity"] = []
    for cash_group in ta["same_denominator_cash_target_cny_billion"]:
        cash_per_share = cash_group / proxy_shares_billion
        terminal = cash_per_share * ta["illustrative_terminal_owner_cash_multiple"] / cny_hkd
        flows = [-te_price * (1 + cost)] + [ta["annual_dividend_hkd"]] * 5
        flows[-1] += terminal * (1 - cost)
        result["tencent_five_year_cash_recovery_sensitivity"].append({"same_denominator_cash_target_cny_billion": cash_group, "terminal_owner_cash_multiple": ta["illustrative_terminal_owner_cash_multiple"], "irr_hkd_constant_fx_usd": irr(flows), "conditional_price_hkd_for_12pct": conditional_entry_price(flows, 0.12, cost)})

    ts = facts["tsmc"]["values"]
    ads_proxy_billion = ts["q3_diluted_ordinary_shares_billion"] / ts["ordinary_shares_per_ads"]
    cap_usd_billion = prices["tsmc"]["close"] * ads_proxy_billion
    ttm_fcf_twd_billion = sum(ts["quarterly_reported_fcf_twd_billion"])
    fcf_usd_billion = ttm_fcf_twd_billion / data["fx"]["twd_per_usd"]
    result["tsmc_diagnostic"] = {
        "ads_count_billion_q3_diluted_proxy": ads_proxy_billion,
        "equity_value_usd_billion_proxy": cap_usd_billion,
        "ttm_reported_fcf_twd_billion": ttm_fcf_twd_billion,
        "ttm_reported_fcf_translated_usd_billion": fcf_usd_billion,
        "reported_ttm_fcf_yield_proxy": fcf_usd_billion / cap_usd_billion,
        "pe_if_q3_eps_repeats_at_dec1_fx": prices["tsmc"]["close"] / (ts["q3_diluted_eps_twd_ordinary"] * 4 * ts["ordinary_shares_per_ads"] / data["fx"]["twd_per_usd"]),
        "scope": "Reported CFO less capex, not fully normalized distributable owner cash. TTM local cash translated at December 1 FX. Weighted-average denominator is not current issued count.",
    }
    al = facts["alphabet"]["values"]
    cap_usd_million = prices["alphabet"]["close"] * al["september_total_common_shares_million"]
    result["alphabet_diagnostic"] = {
        "common_equity_value_usd_million_proxy": cap_usd_million,
        "reported_ttm_fcf_usd_million": al["ttm_cfo"] - al["ttm_capex"],
        "reported_ttm_fcf_yield_common_equity_proxy": (al["ttm_cfo"] - al["ttm_capex"]) / cap_usd_million,
        "scope": "All classes valued at Class A price using September common count. Before economic SBC normalization and mandatory-convertible preferred claims. Not EV.",
    }
    ni = facts["nintendo"]["values"]
    result["nintendo_diagnostic"] = {
        "pe_company_fy27_guidance_at_dec1_close": prices["nintendo"]["close"] / ni["fy27_guidance_eps_jpy"],
        "pe_company_fy27_guidance_at_dec2_completed_close": prices["nintendo"]["latest_completed_close"] / ni["fy27_guidance_eps_jpy"],
        "company_guidance_dividend_yield_at_dec1_close": ni["fy27_guidance_dividend_jpy"] / prices["nintendo"]["close"],
    }
    wg = facts["weg"]["values"]
    result["weg_diagnostic"] = {
        "annualized_nine_month_eps_brl_not_ttm_or_forecast": wg["nine_month_eps_brl"] * 4 / 3,
        "price_to_annualized_nine_month_eps": prices["weg"]["close"] / (wg["nine_month_eps_brl"] * 4 / 3),
        "nine_month_cfo_less_fixed_and_intangible_cash_spend_brl_million": wg["cfo"] - wg["fixed_asset_spend"] - wg["intangible_spend"],
        "scope": "Residual before unsplit lease, minority and further funding claims. Not annual owner FCF.",
    }
    sc = facts["schneider"]["values"]
    result["schneider_diagnostic"] = {
        "issued_capital_value_eur_billion_proxy": sc["october_issued_shares"] * prices["schneider"]["close"] / 1e9,
        "increase_issued_shares": sc["october_issued_shares"] - sc["september_issued_shares"],
        "increase_issued_shares_fraction": sc["october_issued_shares"] / sc["september_issued_shares"] - 1,
        "scope": "Issued capital includes shares with suspended voting rights, not verified current outside or diluted shares. Post-PTC EV and owner-cash multiple remain uncomputed pending full pro forma funding.",
    }
    return rounded(result), rounded(annual)


def main() -> None:
    data = json.loads((HERE / "inputs.json").read_text())
    result, annual = calculate(data)
    # Material reconciliation gates, not tests of investment alpha.
    assert math.isclose(result["wartsila_bridge"]["nine_month_cfo_without_wc_source_less_net_capex_eur_million"], 402)
    assert math.isclose(result["meli_bridge"]["nine_month_issuer_adjusted_fcf_usd_million"], 443)
    assert math.isclose(result["meli_bridge"]["nine_month_increase_available_cash_usd_million"], 1416)
    assert math.isclose(result["tsmc_diagnostic"]["ttm_reported_fcf_twd_billion"], 1480.73)
    assert math.isclose(result["tencent_bridge"]["implied_compute_prepayments_cny_billion"], 86)
    (HERE / "results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    with (HERE / "annual.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(annual[0]))
        writer.writeheader()
        writer.writerows(annual)
    print("Wrote results.json and annual.csv. Five issuer bridge reconciliations passed.")


if __name__ == "__main__":
    main()
