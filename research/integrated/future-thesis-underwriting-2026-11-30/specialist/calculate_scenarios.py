#!/usr/bin/env python3
"""Unweighted, discretionary business scenarios, not forecasts or validation data.

Currency: INR crore. Shares: crore. A price is therefore rupees per share.
Year 0 is the 27 November 2026 completed close. Years 1..10 are generic
investment years, not purported March fiscal-year forecasts. Sources and
analyst assumptions live in scenario_assumptions.json.
"""
from pathlib import Path
import copy
import csv
import json

ROOT = Path(__file__).resolve().parent


def irr(cashflows):
    def npv(r):
        return sum(c / (1 + r) ** t for t, c in enumerate(cashflows))
    lo, hi = -0.999, 5.0
    if npv(lo) * npv(hi) > 0:
        raise ValueError("IRR is not bracketed")
    for _ in range(160):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def finance_year(cash_start, debt_start, shares_start, ebit, depreciation,
                 capex, delta_wc, sales, a, s):
    """Balance annual cash with explicit debt and, if necessary, equity.

    Interest on average beginning/end debt solves iteratively. Debt includes
    leases. Capex includes economic replacement of leased assets, so leases
    are not also subtracted from value after an independently expensed rent.
    This is an annual pro forma, not a committed financing facility.
    """
    ebitda = ebit + depreciation
    floor = a["minimum_cash_pct_sales"] * sales
    debt_limit = max(0.0, s["debt_limit_ebitda"] * ebitda)
    debt_end_guess = debt_start
    for _ in range(300):
        interest = a["debt_interest_rate"] * (debt_start + debt_end_guess) / 2
        tax = max(0.0, ebit - interest) * a["tax_rate"]
        operating_cash = ebitda - tax - interest - delta_wc
        free_cash = operating_cash - capex
        cash = cash_start + free_cash
        debt = debt_start
        forced_repayment = max(0.0, debt - debt_limit)
        debt -= forced_repayment
        cash -= forced_repayment
        draw = min(max(0.0, floor - cash), max(0.0, debt_limit - debt))
        cash += draw
        debt += draw
        equity_net = max(0.0, floor - cash)
        equity_gross = equity_net / (1 - a["equity_issuance_cost_pct"])
        nopat = max(0.0, ebit) * (1 - a["tax_rate"])
        # Assumed price at the time new capital is needed, not today's quote.
        pre_money = max(1.0,
                        nopat * s["equity_issue_nopat_multiple"] + cash - floor - debt)
        issue_price = pre_money / shares_start
        new_shares = equity_gross / issue_price
        cash += equity_net
        repayment = min(max(0.0, cash - floor), debt)
        debt -= repayment
        cash -= repayment
        dividend = 0.0
        if draw < 1e-8 and equity_net < 1e-8:
            dividend = min(max(0.0, cash - floor),
                           a["payout_of_positive_free_cash"] * max(0.0, free_cash))
            cash -= dividend
        if abs(debt - debt_end_guess) < 1e-9:
            break
        debt_end_guess = 0.5 * debt_end_guess + 0.5 * debt
    else:
        raise ValueError("Financing did not converge")
    shares_end = shares_start + new_shares
    # Newly issued shares participate in year-end dividends and exit value.
    out = dict(ebitda=ebitda, nopat=nopat, interest=interest, cash_tax=tax,
               operating_cash=operating_cash, free_cash_before_financing=free_cash,
               cash_start=cash_start, debt_start=debt_start, cash_end=cash,
               debt_end=debt, minimum_cash=floor, debt_limit=debt_limit,
               debt_draw=draw, debt_repayment=repayment + forced_repayment,
               equity_net=equity_net, equity_gross=equity_gross,
               equity_issue_price=issue_price if equity_net > 1e-8 else None,
               issue_cost=equity_gross - equity_net, new_shares_crore=new_shares,
               shares_end_crore=shares_end, dividend=dividend,
               dividend_per_share=dividend / shares_end)
    balance = (cash_start + free_cash + draw + equity_net
               - repayment - forced_repayment - dividend)
    assert abs(balance - cash) < 1e-7
    assert cash >= floor - 1e-6
    assert debt <= debt_limit + 1e-6
    return out


def simulate(a, s, growth_shift=0.0):
    sales = a["ltm_sales"]
    prior_peak_sales = sales
    wc = a["starting_core_working_capital"]
    cash, debt, shares = a["usable_cash"], a["debt_including_leases"], a["shares_crore"]
    rows = []
    for i in range(10):
        prev_sales = sales
        sales *= 1 + s["sales_growth"][i] + growth_shift
        ebit = sales * s["ebit_margin"][i]
        dep = sales * s["depreciation_pct_sales"]
        wc_end = sales * s["core_working_capital_pct_sales"][i]
        delta_wc = wc_end - wc
        maintenance_capex = dep
        sales_above_existing_peak = max(0.0, sales - prior_peak_sales)
        growth_capex = sales_above_existing_peak / s["incremental_sales_to_growth_capex"]
        capex = max(maintenance_capex + growth_capex, s["minimum_total_capex"][i])
        fin = finance_year(cash, debt, shares, ebit, dep, capex, delta_wc, sales, a, s)
        row = dict(year=i + 1, sales=sales, sales_growth=s["sales_growth"][i] + growth_shift,
                   ebit_margin=s["ebit_margin"][i], ebit=ebit, depreciation=dep,
                   prior_peak_sales=prior_peak_sales, sales_above_existing_peak=sales_above_existing_peak,
                   maintenance_capex=maintenance_capex, total_capex=capex,
                   core_working_capital=wc_end, delta_working_capital=delta_wc, **fin)
        rows.append(row)
        cash, debt, shares, wc = fin["cash_end"], fin["debt_end"], fin["shares_end_crore"], wc_end
        prior_peak_sales = max(prior_peak_sales, sales)
    return rows


def valuation(a, rows, horizon, multiple):
    r = rows[horizon - 1]
    operating_value = r["nopat"] * multiple
    terminal_excess_cash = max(0.0, r["cash_end"] - r["minimum_cash"])
    equity_value = max(0.0, operating_value + terminal_excess_cash - r["debt_end"])
    terminal_price = equity_value / r["shares_end_crore"]
    dividends = [x["dividend_per_share"] for x in rows[:horizon]]
    flows = [-a["reference_price"], *dividends]
    flows[-1] += terminal_price
    price_for_return = {
        str(int(h * 100)): sum(dividends[t-1] / (1+h)**t for t in range(1, horizon+1))
                          + terminal_price / (1+h)**horizon
        for h in [0.08, 0.10, 0.12]
    }
    return dict(horizon_years=horizon, exit_nopat_multiple=multiple,
                exit_operating_value=operating_value, exit_equity_value=equity_value,
                exit_price_per_share=terminal_price, annualized_return=irr(flows),
                price_for_annual_return=price_for_return,
                cumulative_dividend_per_share=sum(dividends),
                terminal_cash=r["cash_end"], terminal_operating_cash_reserve=r["minimum_cash"],
                terminal_excess_cash=terminal_excess_cash, terminal_debt=r["debt_end"],
                terminal_sales=r["sales"], terminal_nopat=r["nopat"],
                terminal_shares_crore=r["shares_end_crore"],
                dilution_pct=r["shares_end_crore"] / a["shares_crore"] - 1,
                cumulative_capex=sum(x["total_capex"] for x in rows[:horizon]),
                cumulative_equity_gross=sum(x["equity_gross"] for x in rows[:horizon]),
                peak_debt=max([a["debt_including_leases"]] + [x["debt_end"] for x in rows[:horizon]]))


def main():
    spec = json.loads((ROOT / "scenario_assumptions.json").read_text())
    summary, all_rows = {}, []
    for symbol, a in spec["companies"].items():
        a["market_cap"] = a["shares_crore"] * a["reference_price"]
        a["initial_nopat"] = a["normalized_ltm_ebit"] * (1 - a["tax_rate"])
        initial_excess_cash = max(0.0, a["usable_cash"] - a["minimum_cash_pct_sales"] * a["ltm_sales"])
        starting_multiple = (a["market_cap"] - initial_excess_cash
                             + a["debt_including_leases"]) / a["initial_nopat"]
        company = dict(reference_price=a["reference_price"], shares_crore=a["shares_crore"],
                       market_cap=a["market_cap"], usable_cash=a["usable_cash"],
                       initial_operating_cash_reserve=a["minimum_cash_pct_sales"] * a["ltm_sales"],
                       initial_excess_cash=initial_excess_cash,
                       debt_including_leases=a["debt_including_leases"],
                       normalized_ltm_nopat=a["initial_nopat"],
                       starting_ev_nopat_multiple=starting_multiple, scenarios={})
        for name, s in a["scenarios"].items():
            rows = simulate(a, s)
            all_rows.extend(dict(symbol=symbol, scenario=name, **r) for r in rows)
            v = {}
            for n in [5, 10]:
                m = s["exit_nopat_multiples"][str(n)]
                v[str(n)] = valuation(a, rows, n, m)
                v[str(n)]["same_multiple_annualized_return"] = valuation(a, rows, n, starting_multiple)["annualized_return"]
                v[str(n)]["exit_multiple_sensitivity"] = {
                    str(x): valuation(a, rows, n, x)["annualized_return"] for x in [m-5, m, m+5]
                }
            company["scenarios"][name] = v
        # Price-implied uniform growth with working-case margins, funding and reinvestment.
        working = copy.deepcopy(a["scenarios"]["working"])
        company["price_implied_constant_sales_growth_working_economics"] = {}
        for n in [5, 10]:
            for target in [0.08, 0.10, 0.12]:
                lo, hi = -0.03, 0.50
                def achieved_return(g):
                    working["sales_growth"] = [g] * 10
                    return valuation(a, simulate(a, working), n, working["exit_nopat_multiples"][str(n)])["annualized_return"]
                if not achieved_return(lo) <= target <= achieved_return(hi):
                    raise ValueError(f"Reverse growth target not bracketed: {symbol}, {n}, {target}")
                for _ in range(75):
                    mid = (lo + hi) / 2
                    if achieved_return(mid) < target:
                        lo = mid
                    else:
                        hi = mid
                solved_growth = (lo + hi) / 2
                assert abs(achieved_return(solved_growth) - target) < 1e-8
                company["price_implied_constant_sales_growth_working_economics"][f"{n}y_{int(target*100)}pct"] = solved_growth
        # Deliberate cash availability stresses, no change to business assumptions.
        company["working_cash_availability_sensitivity"] = {}
        for haircut in a["extra_cash_haircuts"]:
            b = copy.deepcopy(a)
            b["usable_cash"] -= haircut
            rows = simulate(b, b["scenarios"]["working"])
            company["working_cash_availability_sensitivity"][str(haircut)] = {
                str(n): valuation(b, rows, n, b["scenarios"]["working"]["exit_nopat_multiples"][str(n)])
                for n in [5, 10]
            }
        company["working_capital_ratio_sensitivity"] = {}
        for extra in [0.05, 0.10]:
            stressed = copy.deepcopy(a["scenarios"]["working"])
            stressed["core_working_capital_pct_sales"] = [x + extra for x in stressed["core_working_capital_pct_sales"]]
            rows = simulate(a, stressed)
            company["working_capital_ratio_sensitivity"][str(extra)] = {
                str(n): valuation(a, rows, n, stressed["exit_nopat_multiples"][str(n)])
                for n in [5, 10]
            }
        summary[symbol] = company
    output = dict(as_of=spec["as_of"], reference_price_date=spec["reference_price_date"],
                  purpose=spec["purpose"], probabilities=None, companies=summary)
    (ROOT / "scenario_results.json").write_text(json.dumps(output, indent=2) + "\n")
    with (ROOT / "scenario_cashflows.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        w.writeheader()
        w.writerows(all_rows)
    lines = ["# Scenario calculator outputs", "", "Generated from calculate_scenarios.py and scenario_assumptions.json.", "",
             "These are unweighted discretionary illustrations. Return preferences are comparisons, not a universal hurdle.", ""]
    for sym, c in summary.items():
        lines += [f"## {sym}", "", f"Reference price ₹{c['reference_price']:,.2f}. Initial operating EV/NOPAT {c['starting_ev_nopat_multiple']:.2f}x.", "",
                  "| Case | Years | Sales ₹cr | Operating NOPAT ₹cr | Capex ₹cr | Peak debt ₹cr | Equity raised ₹cr | Dilution | Exit multiple | Annual return | Same multiple return | Price for 10% |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for name, horizons in c["scenarios"].items():
            for n, v in horizons.items():
                lines += [f"| {name} | {n} | {v['terminal_sales']:,.0f} | {v['terminal_nopat']:,.0f} | {v['cumulative_capex']:,.0f} | {v['peak_debt']:,.0f} | {v['cumulative_equity_gross']:,.0f} | {v['dilution_pct']:.1%} | {v['exit_nopat_multiple']:.0f}x | {v['annualized_return']:.1%} | {v['same_multiple_annualized_return']:.1%} | ₹{v['price_for_annual_return']['10']:,.0f} |"]
        lines += ["", "### Working case price sensitivity", "", "| Horizon | Price for 8% | Price for 10% | Price for 12% | Implied growth at current price for 10% |", "|---|---:|---:|---:|---:|"]
        for n in [5, 10]:
            p = c["scenarios"]["working"][str(n)]["price_for_annual_return"]
            g = c["price_implied_constant_sales_growth_working_economics"][f"{n}y_10pct"]
            lines += [f"| {n} years | ₹{p['8']:,.0f} | ₹{p['10']:,.0f} | ₹{p['12']:,.0f} | {g:.1%} annual sales growth |"]
        lines += [""]
    (ROOT / "scenario_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
