# Wärtsilä independent review

**9 December 2026. Final v3 arithmetic passes after two source-perimeter corrections. Economic conclusions remain conditional.** The review supports retaining an active underwriting question. It does not establish that the growth, margins, capital productivity or terminal valuation will occur.

## A correction that matters to the decision

The first saved author model forecast Marine and Energy alone but added back depreciation from all continuing operations. The original Q3 segment note gives Marine TTM depreciation, amortisation and impairment of `120 − 90 + 87 = 117` and Energy of `36 − 24 + 24 = 36`, totaling **EUR 153m**. The total continuing amount, including disposed Portfolio Business, was `194 − 138 + 112 = 168`. The original **123** nonlease addback used that broader 168 less 45 of right-of-use depreciation. It therefore included depreciation from activities whose future revenue and profit had been removed. The author first corrected the addback to **108**, using 153 less the full continuing 45. Rounded segment and group tables are not exact to the last EUR million. [Q3, printed page 28][Q3]

The original inputs, calculator, results, CSV and initial narrative are retained in [the superseded v1 directory](../wartsila/drafts/v1_before_depreciation_scope_correction/). The first correction reduced the working primary five / ten-year returns from **10.08% / 10.14%** to **9.52% / 9.86%**. That exact v2 model and reviewer result are also [preserved](../wartsila/drafts/v2_before_impairment_allowance/).

The author then identified impairment within that addback which might already be excluded from the normalized operating margin. FY2025 comparability adjustments include 35 of impairment and write-downs, of which 30 is explicitly attributed to disposed Portfolio activities. The author reserves the remaining **up to 5**, plus all **2** of the 9M2026 continuing impairment adjustment. It takes no credit for uncertain prior-period allocation. The final **101** addback is therefore `108 − 7`. This deliberately broad **7 allowance is an analyst assumption**, not an issuer-reported exact core TTM impairment number. The reviewer rejected an intermediate bounding argument that would have subtracted an uncertain prior-period maximum. No model using that intermediate 103 addback was executed. [Annual, page 155][Annual] [Q3, page 29][Q3]

The final working returns are **9.26% / 9.73%**. These corrections resolve perimeter and normalization uncertainty, not a changed view of future demand. The rent treatment still retains all continuing-operation ROU depreciation and the broader historical lease-cash proxy while forecasting only Marine and Energy. Without a separate core lease schedule, that is an explicit conservative approximation.

## Independent arithmetic reconstruction

[review_wartsila.py](review_wartsila.py) reconstructs the ledger without importing or executing the author's calculator. [The final v3 result](wartsila-review-v3-results.json) records the author-file hashes, independent rows and horizon outputs. It matches **30 core annual rows and 51 dependent sensitivity rows**, including the funding-failure row, using **6,490 numeric comparisons**. The maximum absolute difference is **7.28 × 10⁻¹²**. The CSV matches the reconstruction. [The first v2 reviewer execution](wartsila-review-results.json) remains unchanged.

The review covers cash rent, tax and minority charges, reinvestment, working capital, advances, warranty and JV cash, debt repayment, fees, payouts, liquidity floors, share counts, terminal owner cash, retained surplus, investor receipts, IRRs, illustrative entries, exit-multiple variants and currency transformations. This establishes internal arithmetic consistency. It does not independently validate scenario probabilities or future market returns.

Two numerical reviewer executions produced separate outputs, one for v2 and one for v3, under CPython **3.12.14**. A prior shell command failed with exit 127 because a historical runtime path was absent. Python never started and no numerical artifact was produced by that attempt. The successful executable was under `work/global-cash-20261209/runtime/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12`. For replay, choose a new output path and use the matching author version. The reviewer refuses to overwrite a prior result.

| Corrected path | Five-year EUR IRR | Ten-year EUR IRR | Review interpretation |
|---|---:|---:|---|
| Adverse | −9.53% | −1.71% | Funded under the stated liquidity policy, with material investment loss |
| Working | 9.26% | 9.73% | Depends on growth, margin expansion and the chosen terminal cash value |
| Success | 14.83% | 13.42% | Stronger operating delivery, with the same terminal cash multiple |
| Working, current margins retained | 5.56% | 7.70% | Shows that improved margins are consequential |
| Working, 5% capex and lower asset productivity | 4.35% | 7.23% | Shows the cost of a more capital-intensive delivery path |

These are dependent conditional paths after the modeled dealing costs and before personal tax. They are not an expected-return ranking or a universal return hurdle.

## Source and economic boundaries

| Boundary | Verified treatment | Remaining challenge |
|---|---|---|
| Operating margin | CMD indicative post-IFRS18 LTM margins are 12.3% Marine and 15.3% Energy. The issuer removes JV results and includes certain hedging costs. Formal 2026 restatement is expected in March 2027. [CMD, page 5][CMD] | The model correctly avoids mixing these with pre-change targets. The indicative figures are not an audited restatement. |
| Opening cash | Q3 separately reports 2,469 core cash and 246 cash held for sale. Nonlease debt is 63 current plus 256 noncurrent. Lease liabilities are 229. [Q3, pages 6 and 33][Q3] | September is an opening proxy. Zero undisclosed interim net cash is an assumption, not a December balance confirmation. |
| Advances | The report shows 2,014 received advances. The working model uses 700 runoff plus growth working capital. [Q3, page 6][Q3] | It assumes the residual advance financing is replenished through ongoing business. The full face amount is not automatically distributable, nor should it automatically be deducted again without considering delivery costs already in profit. A contract-level cash bridge remains missing. |
| Debt and liquidity | All 319 nonlease debt is retired in year one, with a fee reserve. Dividends stop before the operating floor is breached. | The accelerated maturity, 1% fee and no-new-borrowing policy are analytical assumptions. Failure under that policy does not establish legal insolvency or unavailable facilities. |
| Strategic capital | The larger of the capex envelope, maintenance plus program and maintenance plus growth investment is funded. | The assumed 230 remaining cash is not a reconciled unpaid amount from the 280 announced program. The full-280 variant does not replace a procurement/payment schedule. |
| Share compensation | The model retains the expense as an economic cash charge and adds no cash back. | The FY2025 accounts measure equity awards at grant-date fair value and generally do not remeasure them. That expense is not proof it can buy the same awards at future market prices. Zero dilution requires the stated funded-settlement assumption. [Annual, note 2.5][Annual] |
| Terminal cash | Next-year cash funds 3% continuing growth, capital expenditure, working capital and the increase in operating cash. Only surplus above the floor is added separately. | A 20x multiple is an assumption. Five / ten-year working receipts derive approximately 90.7% / 84.5% from terminal equity, so duration and market pricing still dominate. |

The deliberately generous alternative is materially different. Its current analytical enterprise proxy deducts **no initial surplus cash** while adding nonlease debt. Applying that 19.70x cash-rent-adjusted EBIT multiple to the future business produces working returns of **17.59% / 13.42%**. This is not a neutral unchanged-market-multiple test. The denominator, omitted initial cash deduction and terminal valuation basis make it more favorable. It is useful as a comparison of conventions, provided that distinction remains prominent.

The joint stress requires **EUR 527.11m** additional liquidity in year one under the specified no-new-debt reserve policy. Both horizon returns remain null. Existing credit can matter in reality, but using it requires current terms and funding assumptions. The model appropriately does not manufacture an unpriced rescue.

## Customer evidence constrains the narrative

The [customer-value note](README.md) supports paid relationships and real operating equipment. Carnival's own historical contract account also exposes performance-sharing obligations. AGL's output measures have different denominators and do not establish plant profitability. Crusoe's turbine choice and Google's demand-response contracts demonstrate meaningful alternatives with different operating duties. Neither supports a universal engine displacement forecast.

The Dec3 capacity slide distinguishes output relative to the **2025 operational level** from separate technical-capacity increments. Its 2.2x output claim should not be described as 120% added technical capacity. Adding the displayed 35% and 30% increments also requires a common denominator to be established, rather than assumed. [STH, page 6][STH]

The strongest purchase case is continued favorable equipment delivery followed by profitable service attachment at controlled reinvestment cost. The strongest countercase is that pricing and order timing normalize before the service contribution arrives. The next full post-Valo cash and capital reconciliation has greater decision value than another order headline. The model is sufficient for a transparent conditional case, not for declaring the disputed cash requirements verified.

## Original-source review

The reviewer independently extracted the captured original Q3, CMD finance and annual PDFs and read the relevant sections. These are the author's existing captures, not three new acquisitions or independent confirmations of issuer claims. SHA-256 values were recomputed and match the author receipts:

| Original | SHA-256 |
|---|---|
| Q3 2026 | `d56b1fc1bf0ccbfd54d0da0d6af114ad5e240f84cca91f4c3cba9959e1cc79dc` |
| CMD finance | `557f872c051bbeae657338aef569f24d890bb101ae85a34061184acca38f7a7c` |
| Annual 2025 | `55737cdd163cb2c7077ef46afd42184debfd9a3116cb02b1f63ba5e53f20c3cb` |

Source-custody detail remains in the author manifest. Source extraction and arithmetic review add zero independent market trials or predictive-validation evidence. HF01–HF12 and all frozen protocols remain unchanged.

[Q3]: https://mb.cision.com/Main/15003/4415636/4340370.pdf
[CMD]: https://www.wartsila.com/docs/default-source/investors/financial-materials/cmd/w%C3%A4rtsil%C3%A4-cmd-2026-arjen-berends.pdf
[Annual]: https://www.wartsila.com/docs/default-source/investors/financial-materials/annual-reports/w%C3%A4rtsil%C3%A4-annual-report-2025.pdf
[STH]: https://www.wartsila.com/docs/default-source/investors/financial-materials/other-ir-presentations/sth-site-visit---vesa-riihim%C3%A4ki.pdf
