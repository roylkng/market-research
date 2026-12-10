# Ajanta Pharma independent source and cash review

Research cutoff: 10 December 2026, India time. Official valuation observation: 9 December 2026 NSE EQ close ₹3,265.40. This review concerns the dated research case, with no portfolio action or trade instruction.

## Review conclusion

**The corrected v2 cash model passes the independent numerical review. The valuation conclusion remains conditional on the exit convention.** The working case earns 3.87% over ten years at 24 times continuing funded cash, or 9.20% if the analytical entry multiple of 23.6237 times after-lease operating EBITDA survives. Neither reaches an illustrative 12% return requirement. The user has not selected that requirement. The success case reaches 13.60% under the latter convention, so the evidence supports a specific success-and-valuation condition, not a claim that all plausible outcomes fail.

The largest concrete source correction was share capital. The full ₹25.07 crore balance includes forfeited share capital and cannot be divided by ₹2 to estimate outstanding shares. The author corrected this in v2. A separate conflict in the option disclosure remains bounded. A second review challenge added a dated hedge settlement sensitivity. Neither change alters the core operating scenarios. [Annual report, notes 22 and 33](https://www.ajantapharma.com/assets/frontend/images/investors/files/annual_results/1781758151_AjantaPharma-AR-2025-26.pdf)

| Independent result | Five years | Ten years |
|---|---:|---:|
| Adverse, 24 times continuing funded cash | −11.71% | −2.70% |
| Working, 24 times continuing funded cash | −1.89% | 3.87% |
| Success, 24 times continuing funded cash | 4.26% | 8.37% |
| Working, retained 23.6237 times after-lease EBITDA | 9.15% | 9.20% |
| Success, retained 23.6237 times after-lease EBITDA | 15.26% | 13.60% |

Calculations include 0.5% purchase and exit costs, with synthetic annual distributions of funded surplus. They exclude personal taxes. The annual periods start from purchase-relative indices, using the September balance sheet and trailing operating proxies. They are not calendar forecasts or a December balance-sheet roll-forward. The entry multiple is an analyst construction based on the same price, reserve and share convention as the model.

## What the independent rebuild did

The reviewer reconstructed all regional revenue, operating cash, tax, capex, working capital, debt repayment, reserve, dividend and terminal equations using Decimal arithmetic. The author implementation was read for its stated convention, but was neither imported nor executed. The independent implementation computes its own annual balances and discounted investor receipts. Author outputs are only the comparison target.

For corrected v2, **4,785 numeric comparisons passed**, covering 30 core annual rows and 81 sensitivity rows. The maximum absolute numerical difference was 0.00000000001. Four additional review bounds contain 40 annual rows. These are dependent calculations of the same evidence, with zero additional independent market observations.

Current numerical evidence is [execution/v2/review-results.json](execution/v2/review-results.json), [execution/v2/review-annual.csv](execution/v2/review-annual.csv) and [execution/v2/receipt.json](execution/v2/receipt.json). The exact author v1 and v2 files are in `author-snapshots`. Both review executions remain in `execution`. [execution-log.json](execution-log.json) distinguishes executions from custody copies.

Replay from the repository root, using the supplied CPython 3.12.14 runtime:

```bash
/workspace/scratch/1e14f1e75cd7/work/india-20261210/runtime/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12 research/integrated/india-customer-cash-2026-12-10/reviews/ajanta/review.py --author-snapshot research/integrated/india-customer-cash-2026-12-10/reviews/ajanta/author-snapshots/v2 --output-dir /tmp/ajanta-review-v2-replay
```

The numerical JSON, CSV and stdout are deterministic for those exact inputs and code. Capture and execution timestamps are metadata, outside the numerical outputs. The original v1 code remains archived for its own exact snapshot.

## Source-to-input findings

### 1. Historical cash is correctly distinguished from operating profit

The visually checked H1 consolidated cash flow reports CFO ₹749.52 crore, cash capex including capital advances ₹259.03 crore, nonlease interest paid ₹3.64 crore, and lease cash paid ₹3.77 crore. The resulting selected cash is ₹483.08 crore before equity compensation and ₹474.98 crore after deducting the ₹8.10 crore equity compensation addback. No additional deduction for lease interest is needed because the lease-payment line includes it. [H1 financial results, consolidated cash-flow page](https://www.ajantapharma.com/assets/frontend/images/investors/files/statutory_communication/1793348351_BMOutcome30102026.pdf)

The independent trailing bridge is ₹6,216.62 crore revenue, ₹1,749.32 crore adjusted operating EBITDA, ₹994.77 crore CFO and ₹450.72 crore cash capex. Selected cash after nonlease interest, lease cash and equity compensation is ₹517.79 crore. This is an accounting bridge, not automatically the future distributable run rate. The forecast replaces it with explicit operating and reinvestment assumptions. Rounded geographical sales are allocation proxies, not filed trailing segment accounts.

### 2. The US windfall is not perpetuated in the working case

Management explicitly expected H2 pressure from US competition, institutional normalization, R&D and field-force spending. The working path resets US revenue by 20% and institutional revenue by 30% in its first synthetic year, with a 27% group operating margin. Future branded growth, group margin and tax are assumptions. Regional profit splits are not disclosed. This supports a reset, but does not establish that those exact percentages will occur. [30 October earnings call, pages 3–6](https://www.ajantapharma.com/assets/frontend/images/investors/files/quarterly_results/1793770716_Earnings-Call-Transcript-Q2-(Jul-Sep)-2026-27.pdf)

R&D remains within operating costs. The forecast does not add it back or treat future research as free. Future equity compensation is retained as a cash-equivalent expense rather than both being added back and counted as further share issuance. This is a defensible convention, though future compensation and research intensity remain operating risks.

### 3. Cash capex and period timing need explicit labels

The H1 management headline of ₹210 crore differs from the ₹259.03 crore cash-flow line. FY26 similarly reports a ₹330 crore management capex headline versus ₹365.16 crore cash expenditure. The model correctly uses the cash-flow measure for the historical bridge. The ₹400 crore first-year forecast floor is a new synthetic annual assumption, not the unspent remainder of the stated FY27 budget. [H1 call, page 6](https://www.ajantapharma.com/assets/frontend/images/investors/files/quarterly_results/1793770716_Earnings-Call-Transcript-Q2-(Jul-Sep)-2026-27.pdf) [FY26 call](https://www.ajantapharma.com/assets/frontend/images/investors/files/quarterly_results/1778236394_Earnings-Call-Transcript-Q4-%28Jan-Mar%29-2025-26.pdf)

The reviewer isolated that timing concern. Setting the first-year floor to ₹140.97 crore, the fiscal ₹400 crore less already spent ₹259.03 crore, still requires ₹330.23 crore under the annual maintenance and positive regional growth formula. Ten-year working return becomes 3.8861%, versus 3.8674%. A ₹340.97 crore floor, adding an illustrative ₹200 crore for the next six months, gives 3.8832%. Neither is an exact forward budget. These bounds show that the timing question does not explain the return shortfall.

### 4. Working capital and inherited claims are not interchangeable

The opening ₹2,445.47 crore working-capital bridge is verified. The annual report explains that receivable days increased with a shift from factoring to working-capital loans. The model starts from the higher receivable balance and separately repays ₹104.30 crore September bank debt. It does not assume that lower receivables can be achieved by free refactoring. The 35% working-capital sensitivity is therefore a collection/productivity condition, not a proven release. [Annual report, management discussion and note 17](https://www.ajantapharma.com/assets/frontend/images/investors/files/annual_results/1781758151_AjantaPharma-AR-2025-26.pdf)

The September ₹425.49 crore other financial liability bucket is not disaggregated in the H1 filing. The March ₹495.82 crore bucket contained ₹276.30 crore refunds, ₹68.24 crore employee payables, ₹90.92 crore hedge liabilities, ₹53.21 crore capital creditors, ₹5.74 crore book overdraft and small items. Rolling refund and wage accruals can recur within net sales and operating costs. Excluding their future financing benefit from NWC is conservative, but does not prove that inherited hedge or capital claims have no settlement cost. A US contraction can also unwind refund float. [Annual report, note 33](https://www.ajantapharma.com/assets/frontend/images/investors/files/annual_results/1781758151_AjantaPharma-AR-2025-26.pdf)

The H1 cash flow reverses a ₹69.13 crore derivative fair-value gain from CFO. That may explain much of the liability decline, but is insufficient to derive an exact September hedge balance. V2 therefore adds a full dated March ₹90.92 crore payment stress without offsets. The independent review additionally pays the gross residual bucket of ₹366.54 crore, which is ₹425.49 crore less the already charged March capital-creditor and overdraft proxies. This deliberately includes rolling accruals and ignores offsets. It is a materiality bound, not an estimated obligation.

| Working-case review intervention | Year-one distribution | Ten-year primary return |
|---|---:|---:|
| Original policy | ₹875.57 crore | 3.8674% |
| Additional full dated hedge proxy ₹90.92 crore | ₹784.65 crore | 3.8431% |
| Additional gross residual liability bucket ₹366.54 crore | ₹509.03 crore | 3.7697% |

Both payment bounds retain the ₹350 crore minimum operating cash at year-end. They do not demonstrate intra-year liquidity. The separate combined operating, investment and tax shock fails the no-new-debt reserve policy in year one by ₹353.96 crore, with distributions already zero. This is a finite-funding result, not a predicted insolvency.

### 5. Lease, tax and share conventions are coherent after correction

The model subtracts forward cash rent, uses nonlease depreciation for taxable profit, and does not also subtract the lease liability from the cash-rent terminal enterprise value. This avoids a lease double charge. The ₹18 crore initial rent and 5% growth are assumptions, rather than an audited maturity schedule.

The 26.5% tax rate has a disclosed H1 reference. The ₹75.18 crore opening tax payable is separately charged. The additional ₹50 crore ringfence and hypothetical ₹300 crore or ₹500 crore tax/search payments are analyst provisions, with no implication of an assessed liability or misconduct. The March capital creditors and book overdraft are dated proxies and may already have settled by September. Charging them again can be conservative, so they should not be described as exact current liabilities.

The September issued count of 124,959,024 reconciles to March 124,935,624 plus 23,400 exercises. The ₹0.09 crore of forfeited share capital explains why total capital of ₹25.07 crore is unsuitable for dividing by ₹2. V2 removes the mistaken 390,976-share discrepancy sensitivity. The separate ESOS filing's 408,400 end claim does not reconcile to its stated movement or the audited outstanding count. The current allowance remains conservative and provisional, with a lower claim sensitivity. It is not a verified fully diluted count. [September shareholding](https://www.ajantapharma.com/assets/frontend/images/investors/files/Shareholding_Pattern/1791869892_SHP%20as%20on%2030.09.2026.pdf) [ESOS disclosure](https://www.ajantapharma.com/assets/frontend/images/investors/files/annual_results/1780487581_Disclosure-w.r.t-Stock-Options-2026.pdf)

## What would actually change the decision

Under the working operations, the ten-year 12% entry reference is ₹1,672.94 using 24 times continuing funded cash. At the observed ₹3,265.40 price, a 12% ten-year return instead requires approximately **55.98 times continuing funded cash**, equivalent to **31.21 times after-lease EBITDA** at exit. The unchanged-entry-multiple alternative is 23.62 times EBITDA. The return gap therefore cannot be attributed mainly to the small tax, option or inherited-liability uncertainties reviewed here.

That comparison also reveals the weakness of treating a single terminal convention as truth. At the success operations, a ten-year 12% return requires about 34.93 times continuing funded cash or 20.17 times after-lease EBITDA. The success case exceeds that illustrative requirement if a strong operating outcome and a durable operating multiple both occur. Evidence of sustained branded demand, paid cash conversion, efficient growth reinvestment and durable margin would determine whether that condition deserves greater weight. The current model assigns no probabilities.

## Custody and limits

[source-review-index.json](source-review-index.json) records the exact original payloads reused from the author, their hashes, source dates and the sections checked. H1 balance sheet and cash flow were visually checked from rendered original pages. Other checks used selected extracted primary-source text. No new original downloads were made for this review. Reusing author originals and exact snapshots adds no independent market evidence.

The review supports publication of the corrected v2 with its stated limitations. It does not validate an exact December balance sheet, future dividend policy, undisclosed September liability breakdown, intra-year financing schedule, regional profit model or full current award register.
