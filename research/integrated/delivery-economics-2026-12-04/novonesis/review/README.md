# Novonesis independent numerical review

Review date: 4 December 2026. Runtime: Python 3.12.14. Scope: the corrected model freeze identified in `model-freeze.json`.

## Conclusion

**Arithmetic reproduced with no differences at the stated tolerances.** Independent code rebuilt 21 completed annual rows, the adverse 2028 partial calculation, both terminal conventions, all published sensitivities, reverse entry prices and twelve reverse-growth searches. The adverse path is deliberately stopped. There are not 30 funded annual rows or a meaningful adverse equity IRR.

This verifies conditional calculations. It does not validate demand, acquisition success, customer savings, an attainable trading price or benchmark outperformance. Zero independent market trials, validation evidence or capital authority are added.

## Main results and the valuation convention

| Working path | Five years | Ten years |
|---|---:|---:|
| Primary 20x forward funded enterprise cash | 0.0921% | 4.5534% |
| Retained current 19.537x EBITDA after rent and special costs | 11.6668% | 9.7668% |
| Primary entry reference for a 12% analytical hurdle | DKK 261.32 | DKK 242.26 |

The retained-current convention corresponds to about **35.2x terminal funded cash**, compared with 20x in the primary convention. It is a different economic denominator. Neither multiple is an independently verified fair value. The core paths have no transaction costs. Published cost sensitivities apply them separately. Personal taxes and date-exact dividend timing are excluded.

At the primary terminal multiple, approximately 90% of the five-year discounted working value and 73% of ten-year value depend on the exit. Strong current operating quality alone does not resolve this dependence.

## Funding and source classification

| Item | Review finding |
|---|---|
| Opening balance | Projected December 2026, not reported current cash. FY26 sales, margin and Q4 cash tax of EUR 210m plus working-capital release of EUR 150m are explicit assumptions. |
| Opening funding | After uses and reserves, available cash is EUR 161.791m. Borrowing of EUR 62.619m, net of its modeled interest, restores the EUR 223.471m operating floor. |
| Feed Enzyme claim | FY25 acquisition note reports EUR 37m deferred consideration. The corrected model reserves that maximum once in opening cash. Some may already have been paid or overlap with the separate EUR 71.4m provision/liability reserve. This is a bounded conservative allowance, not an assertion of unpaid debt. |
| MicroBioGen claim | EUR 113.7m closing cash is deducted from opening resources. EUR 33m deferred consideration enters the acquisition-adjusted reference enterprise value and is paid in 2027. It is not deducted again at exit. |
| Interest and leases | Historical CFO already contains interest and tax. Historical lease adjustment deducts principal only. Forward calculations start from EBITDA, pay full rent and financial interest, and exclude lease debt from the terminal financial-debt deduction. |
| Growth funding | Annual capex is the higher of a sales-based floor and maintenance plus capital needed for incremental sales. Working capital and operating liquidity grow separately. R&D, pensions and economic compensation remain within margins. |
| Principal | Bond face values and maturity years match Q3 disclosure. Bank debt accelerated into 2027-28, mortgage repayment in 2029 and full facility repayment by 2028 are analytical restrictions. They are more severe than the disclosed aggregate maturity information. |
| Terminal cash | Continuing growth still funds capex, working capital and operating liquidity. Debt is deducted once. Cash prefunded for future principal is included only as excess cash while its corresponding debt remains deducted. |

The annual report acquisition note and Q3 cash/debt notes were inspected. Source originals were present and hashed during the review work. The independent numerical entrypoint now carries those prior hash declarations with an explicit `source_bytes_rehashed_during_this_numeric_execution: false`. Reproducing the arithmetic does not create new source custody.

## The adverse path is a conditional funding failure

In 2028, adverse operations leave EUR 139.424m before fresh financing against a EUR 230.220m operating floor. An additional EUR 81.355m bridge also must be retired under the analytical expiry policy. The resulting minimum fresh cash need is **EUR 172.151m**. No uncommitted refinancing or equity issuance is inserted, so the model reports no adverse equity IRR.

Combining adverse operations with a EUR 150m opening cash shortfall raises that need to **EUR 338.709m**. These results challenge liquidity assumptions. They are not evidence that contractual default will occur. Precise facility expiries, bank amortization, covenants, restricted cash and intrayear payment dates remain unverified.

The working and success paths meet the stated annual funding policy. Annual aggregation does not certify every intrayear liquidity point. Additional acquisitions of EUR 100m or EUR 200m annually without growth credit break the modeled funding restriction. A permanent acquisition program cannot be added to the thesis for free.

## Share-class economics and dilution

Articles 18.2 and 20.2 were inspected in the English and parallel Danish document. Danish controls in a conflict. The numerical model interprets dividend percentages against DKK 2 nominal capital. Its feasible distribution policy gives equal normal per-share payouts after the small priority thresholds are met. It is not a mandated AGM payout policy. Every positive core distribution crosses the modeled equal 5% nominal threshold of EUR 6.260m in aggregate.

Independent closed-form boundary checks reconcile low distribution pools and ensure A's percentage never exceeds B's. Liquidation gives B nominal-capital priority before A, then equal participation. All funded terminal pools lie above both nominal priorities. A going-concern sale allocation is nevertheless separate from legal liquidation. The synthetic diluted denominator is not a reconstruction of the legal share register in a distressed liquidation.

Modeled shares are 467.816m, including an entry-price treasury-stock equivalent for legacy options and a performance-share allowance. Old awards are not fully rolled forward. Their actual future exercise behavior remains unknown. Reverse entry-price comparisons hold that modeled share count fixed rather than recalculating option dilution at every hypothetical quote. Future unpaid dilution is separately tested. No assumption of perpetual costless equity compensation is made.

## Reproduction and preserved revisions

Run `independent_review.py` from a review directory directly below the model files using Python 3.12.14. It reads the frozen inputs, author results, annual CSV and freeze manifest. It does not import or execute the author's calculator. Comparisons use relative tolerance 1e-10 and absolute tolerance 1e-8. Output is deterministic and includes the checked input, calculator, results, CSV and reviewer hashes.

Two exact executed review versions are preserved:

1. `drafts/01-before-feed-deferred-reserve` checked the preceding author freeze before the Feed reserve and pending MicroBioGen entry-value correction. To replay, stage the author's `drafts/03-before-feed-deferred-reserve` files at a temporary model root, place that exact review script in its `review` subdirectory, and provide the four actual originals listed below. Do not run the archived script in place because its path convention expects this layout.
2. `drafts/02-optional-source-hash-guard` checked the corrected numeric model before the final custody metadata clarification. It uses the same corrected author inputs/results as the current review. Numerical conclusions are unchanged. Its optional hash guard checks originals only when present.

The first archived replay requires these actual files relative to the staged model root:

- `originals/nine-months-2026.pdf`
- `originals/annual-2025.pdf`
- `originals/articles-2026.pdf`
- `originals/buyback-20261130.pdf`

Their exact required hashes are recorded in that archived `review-results.json`. If originals are unavailable, verify archived hashes and record replay as unavailable. Do not fabricate source files. Historical byte preservation and current numerical reproduction are different checks.
