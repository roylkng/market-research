# Accounting definitions and funded scenarios

This note defines the v2 calculator. Amounts are consolidated INR crore unless a field explicitly says shares or per-share rupees. Annual indices 1–10 are synthetic years after purchase. They are not FY27–FY36 forecasts. September 2026 balances and TTM results are dated starting proxies for the 9 December price, without an invented October–December roll-forward.

## 1. Source hierarchy and historical bridge

Signed consolidated statements govern. FY26 comes from the audited annual report, printed pp 132–137 and notes [A1]. H1 FY27 and H1 FY26 comparatives come from the signed October results package, PDF pp 5–7 [A2]. The H1 balance sheet and cash-flow pages were visually inspected. The NSE iXBRL is a cross-format check, not an independent confirmation. It aggregates some leases and other classifications differently, so its labels do not override the signed PDF [A4].

For each flow:

`TTM September 2026 = FY26 + H1 FY27 − H1 FY26`

The selected historical equity cash comparison is:

`CFO after paid tax − cash capex including capital advances − non-lease interest paid − all lease cash − equity-compensation addback`

It excludes investment income, PPE disposals, new borrowing, dividends and buybacks. It is before debt principal and any additional opening claim reserve. It does not claim all historical spending is maintenance or all cash working-capital changes recur. Dividend payments are distributions, not deductions from cash generation. Current investments are a balance-sheet resource, not recurring operating income.

| Input | FY26 | H1 FY27 | H1 FY26 | TTM derived |
|---|---:|---:|---:|---:|
| Revenue | 5,452.86 | 3,420.12 | 2,656.36 | 6,216.62 |
| Owner PAT | 1,056.00 | 722.36 | 515.53 | 1,262.83 |
| CFO after paid tax | 529.19 | 749.52 | 283.94 | 994.77 |
| Cash capex | 365.16 | 259.03 | 173.47 | 450.72 |
| Non-lease interest paid | 12.80 | 3.64 | 7.03 | 9.41 |
| All lease payments | 14.80 | 3.77 | 10.58 | 7.99 |
| Equity-compensation cash-flow addback | 1.53 | 8.10 | 0.77 | 8.86 |

The H1 lease payment of ₹3.77 crore includes ₹1.78 crore interest. It is not ₹3.77 plus ₹1.78. The FY26 ₹14.80 crore similarly includes ₹3.31 crore lease interest. Model rent is not calibrated to the unusually low TTM ₹7.99 crore cash payment. [A1, A2]

Adjusted operating EBITDA is reconstructed as `PBT − other income + finance cost + D&A + operating FX loss`. FY26, H1 FY27 and H1 FY26 are ₹1,497.87, ₹996.73 and ₹745.28 crore. The TTM is ₹1,749.32 crore. This removes all other income and operating FX effects from the forecast starting convention. It does not add back a currency loss while retaining a currency gain. H1's net FX benefit is not capitalized into recurring profit. Regional revenue translation and commercial pricing still make currency risk economically relevant. [A1, A2, A3]

## 2. Opening resources, liabilities and cash reserve

| Item | Amount | Treatment |
|---|---:|---|
| Cash plus current investments | 90.18 + 588.09 = 678.27 | Available at the September carrying value, less a modeled 50 ringfence |
| Other bank balances | 1.77 | Excluded |
| Noncurrent investments | 32.07 | Excluded from exit value |
| Bank debt | 104.30 | Fully repaid in year 1, with a full year's assumed 8.5% interest before repayment |
| Lease liability | 49.87 | Recurring cash rent method, not separately subtracted again at exit |
| September current tax liability | 75.18 | Paid in year 1 separately from taxes on future profits |
| September noncurrent other financial liability | 2.51 | Paid in year 1 as a conservative claim allowance |
| March capital creditor proxy | 53.21 | Additional opening settlement in year 1 |
| March book overdraft proxy | 5.74 | Additional opening settlement in year 1 |
| Total separately paid opening claims | 136.64 | Excluded from operating NWC and future forecast costs |

September facts are [A2]. March proxies are [A1, note 33]. Their continued existence at December is not verified. Capital creditor repayment is charged in addition to the capex floor, making initial funding conservative if the old amount was already settled. The model treats future capex as cash for future activity, with no future capital-creditor funding benefit. This avoids silently spending the same new creditor float each year, but does not supply a complete asset/advance/creditor roll-forward.

The ₹50 crore ringfence is an analyst cushion, not a recorded restricted balance or tax provision. It is never distributed or added to exit value. Operating cash retained is `max(₹350 crore, 5% of revenue)`. All cash above this amount is distributed after investment and claims. This is an analytical distribution policy, not management dividend guidance. Cash produces no interest in the forecast.

The unbroken September **₹425.49 crore other-financial-liability bucket** is not netted against NWC. The detailed March bucket contains refund liabilities ₹276.30 crore, employee benefits ₹68.24 crore, hedging liabilities ₹90.92 crore, capital creditors ₹53.21 crore, book overdraft ₹5.74 crore and small other items. No future increase in this bucket is used as free finance. Ordinary refund and wage accruals are assumed to roll with a continuing business. US contraction could unwind refund float. This is a limitation, not a finding that all inherited liabilities have zero settlement cost. [A1, note 33, A2]

The author adds a full **₹90.92 crore extra year-one hedge settlement** sensitivity, without offsets or tax shield. H1 derivative gains indicate reversal is possible, but do not establish September's precise hedge balance. Independent review separately bounds the entire ₹366.54 crore residual bucket after the two already modeled March claims, without offsets. That deliberately conservative bound remains funded and yields a working ten-year 3.77%, versus 3.87% in the core model. Review results are separately preserved.

## 3. The revenue paths and the investment needed to earn them

TTM regional allocation uses rounded H1 disclosure added to FY26 product revenue. It is **an analytical allocation**, not official TTM segment reporting. FY26 Asia is the rounded presentation ₹1,176 crore, with Africa the remainder of statutory emerging-market revenue. TTM starting amounts are India ₹1,825.85, Asia ₹1,183.00, Africa ₹1,018.56, US ₹1,875.03, institutions ₹275.82 and other ₹38.36 crore. The total equals statutory TTM revenue. [A1, A3, A6]

| Driver | Adverse | Working | Success |
|---|---|---|---|
| India, first five years | 5% each year | 13%, 12%, 12%, 11%, 10% | 16%, 15%, 14%, 14%, 13% |
| Asia, first five years | −5%, 0%, then 5% | 10% each year | 14%, 14%, 13%, 12%, 12% |
| Africa, first five years | 0%, 3%, then 5% | 16%, 14%, 13%, 12%, 11% | 18%, 17%, 16%, 15%, 15% |
| US, first five years | −35%, −10%, 0%, 0%, 3% | −20%, 0%, 4%, 5%, 5% | −10%, 10%, then 7% |
| Institutional reset | −50% initially | −30% initially | No initial decline |
| EBITDA margin before cash lease rent | 23% initially, reaches 25% | 27% | 29% initially, reaches 30% |
| Operating NWC / revenue | 43% | 39.5% | 38% |
| Maintenance capex / revenue | 3% | 2.5% | 2.5% |
| Incremental revenue / growth capital | 2.5× | 3× | 3× |

Years 6–10 moderate branded growth to 5–6%, 8% and 10–12% respectively, while US growth is 3%, 4% and 6%. Full arrays are in [inputs.json](inputs.json). There is no calibrated probability. The success path deliberately recognizes a strong outcome, rather than making every variation a downside case.

Operating margin is **after R&D and ordinary employee expense**, including a cash-equivalent charge for future equity compensation. R&D is not an omitted investment just because it appears above EBITDA. No extra 5% R&D deduction is made. Commercial growth nevertheless needs tangible and working capital.

`capex = max(maintenance fraction × current sales + sum of positive regional sales increases / growth-capital turnover, strategic cash floor)`

Declining US revenue does not create fictional funding for capacity needed by growing regions. Working and adverse strategic floors are ₹400/350/300 crore in years 1/2/3. Success uses ₹400/400/350 crore. They are capacity-program assumptions informed by the issuer's ₹400 crore FY27 plan, not forecasts of the remaining FY27 cash. Applying a full ₹400 crore to the first synthetic year is conservative if much of the program is already paid. The reviewer separately lowers the first floor to ₹140.97 crore while retaining calculated expansion needs. The working ten-year return changes only to 3.89%, as the growth formula still funds necessary capital.

The March ₹296.09 crore capital commitments net of advances are assumed to sit within the continuing program covered by these floors. They are not mechanically added a second time. This assumption needs confirmation against the next capital-commitment and advance reconciliation. A higher-capital sensitivity uses ₹600/550/500 crore floors, 3% maintenance and 2× growth turnover. Its working ten-year return is 2.75%. A lower-capital path requiring spare capacity or greater asset productivity yields 4.20%. These are not proven efficiency savings. [A1, note 55, A15, A3]

Opening operating NWC is `receivables + inventory − trade payables + other current assets − other current liabilities = ₹2,445.47 crore`. Full annual changes to each scenario's ratio are funded. No permanent release is inferred from H1 inventory improvement. A lower 35% ratio sensitivity includes its initial release and yields working ten-year 4.11%. It requires actual collection efficiency, not a return to factoring without recognizing its financing cost.

## 4. Taxes, leases and share claims

Cash tax is `26.5% × max(0, EBITDA − cash rent − non-lease depreciation − bank interest)`. The rate follows the October guidance after a tax exemption expires, but long-run constancy is an assumption. Non-lease depreciation is a 2.8% revenue tax-shield proxy. No separate deferred-tax-asset release, interest income or speculative tax benefit is capitalized. Opening tax liability is paid in addition to tax on new profits. [A3, A15]

Cash rent is ₹18 crore in year 1, growing 5% annually. It is the forecast replacement for capitalized lease costs. Short-term rent already expensed inside EBITDA is not deducted a second time. Non-lease depreciation excludes lease depreciation. Lease liabilities are not deducted at terminal because future lease cash is already charged in both annual and continuation cash. This avoids treating both continuing rental cash and the full lease liability as separate claims on the same stream.

The share denominator is **124,959,024 issued shares plus 408,400 gross option claims**, or 12.5367424 crore shares. Exercise proceeds are ignored. Exact issued shares follow the September shareholding statement. The annual ₹25.07 crore capital includes forfeited-share capital, so dividing it by ₹2 overstates outstanding shares. [A7, A1]

The separate ESOP disclosure is internally inconsistent. The audited note's 49,575 opening awards less 23,525 exercises and 1,800 cancellations yields 24,250, while the separate disclosure ends at 408,400. H1 exercises are 23,400. The low-claim sensitivity uses 850, but later grants have not been established. Future equity compensation remains an expense without addback, rather than getting a free addback and an unchanged share denominator. Current awards and future compensation are distinct claims. [A1, note 50, A5, A2]

## 5. Continuation value and price dependence

At either exit, every region grows a standardized 4% for the successor year. Last-year operating margin and scenario investment intensity continue. Cash rent rises 5%, and taxes, growth capex, incremental NWC and reserve growth are charged. This is a continuation convention. The five-year successor is **not the detailed year 6 row**, whose growth is higher.

| Working continuation after exit | Year 5 exit | Year 10 exit |
|---|---:|---:|
| Successor revenue | 9,290.19 | 13,116.00 |
| EBITDA after cash rent | 2,485.38 | 3,512.00 |
| Tax | 589.69 | 833.36 |
| Maintenance plus growth capex | 351.36 | 496.05 |
| Incremental operating NWC | 141.14 | 199.26 |
| Incremental operating cash reserve | 17.87 | 25.22 |
| Cash after continuing growth | **1,385.32** | **1,958.10** |

The primary values that cash at 24×, with 18× and 30× sensitivity. It subtracts any remaining bank debt, adds no excluded investments, and does not distribute the operating reserve a second time. Annual distributions are already paid out. There is no free retained-cash compounding.

| Working return | 18× cash | 24× cash | 30× cash |
|---|---:|---:|---:|
| Five years | −6.93% | −1.89% | 2.27% |
| Ten years | 1.38% | 3.87% | 5.90% |

The alternative uses current analytical EV divided by TTM adjusted EBITDA less ₹18 crore cash rent. EV is price times diluted claims, plus bank debt, less only cash above the starting reserve and separately paid opening claims. This produces 23.6237×. Applying it to successor EBITDA after rent produces 9.20% working ten-year return. It is not a market-data provider's standardized EV multiple, and no peer or historical exercise proves its persistence. It is included to reveal how much the primary conclusion depends on a lower capitalization of earnings.

Around 80% of working ten-year undiscounted receipts are terminal proceeds. This remains a terminal-sensitive valuation despite explicit annual cash ledgers. Entry values at illustrative 8%, 10%, 12% and 15% rates are a mapping, not a universal hurdle or portfolio policy.

## 6. Funding failure and meaningful limits

All 30 core annual rows fund after claims and reserve needs. A combined scenario with a 50% initial US decline, 46% NWC, ₹900/600/500 crore first capex floors, and an assumed ₹500 crore total tax payment produces **negative ₹3.96 crore cash before distribution in year 1** and a **₹353.96 crore shortfall versus the operating-reserve policy**. Dividends are already suspended. No IRR is printed for that path.

That is a failure of a no-new-debt reserve policy, not an insolvency prediction. New bank financing, a slower capital program or capital raising could change it, with costs or dilution that would need a separate funded case. This scenario has no assigned probability. Core repayment assumes existing resources, not an unverified credit facility.

The model deliberately omits acquisition value, unannounced products, speculative GLP-1 success, future buyback accretion and a value for noncurrent investments. It uses dated balance proxies and does not prove every legal or operating claim is captured. Its purpose is to make the price, reinvestment and financing assumptions reviewable, not to make uncertain economics appear precise.
