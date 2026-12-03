# Independent challenge of Veralto

Reviewed 3 December 2026 by the root researcher, independently of the company-case author. **PASS for conditional underwriting, with material economic limitations retained.** This is not independent market-validation evidence.

## What was checked

The reviewer read the full final case, input file and calculator. Primary OCWD customer procurement and the SEC proxy were separately retrieved. The proxy's capital-base exclusion was verified against its precise wording, rather than assuming all acquired-company operating earnings disappear from the incentive numerator. The dated share price retains its secondary provenance and no exchange-original verification is claimed.

`independent_veralto.py` rebuilds the opening balance, all 30 annual cash rows and both valuation conventions without importing the author calculator. It independently verifies the terminal debt and cash bridge, investor cash flows, IRRs and terminal value concentration. Final inputs, author calculator and results are bound by SHA-256 in `review-results.json`.

The largest absolute ledger difference was less than USD0.000000000001m. All three final core cases require no additional borrowing. By the end of 2030, USD362.5m is earmarked for the January 2032 maturity. By the end of 2031, the full USD725m is held. This earmarked cash is credited at exit while the corresponding debt is deducted. It is not excluded twice.

## Material corrections closed during review

1. Commercial-paper prefunding was already inside the October balance sheet. The acquisition payment is subtracted once. Assumed CP repayment reduces cash and debt together.
2. The bridge limit now applies to the outstanding balance, rather than only a year's new draw.
3. The one-year maturity-prefunding draft required adverse-case borrowing after the disclosed credit facility's term. Its exact executed artifact is preserved. The final model retains cash over two years instead of relying on that future facility.
4. Reported-use pro forma net debt, USD1,676.642m after the CP-repayment assumption, is distinguished from analytical net debt after legacy and risk reserves, USD1,896.642m. The extra USD125m tax/repatriation reserve is an analyst assumption.
5. The exact FY25 operating-profit adjustment bridge retains SBC, R&D and operating rent. The review deliberately shows how removing economic share compensation while holding shares fixed would inflate the return.

## Economic challenge

The primary working return is 6.30% over five years and 7.12% over ten in USD. Keeping the current analytical 29.52x funded-cash multiple raises those figures to 9.73% and 8.64%. Neither is a probability-weighted expected return. The primary case uses a 25x comparison convention, while roughly 88% and 75% of discounted inflows respectively depend on the exit.

A joint reviewer stress lowers working margins by 1.5 percentage points, raises capex by 0.5% of sales, raises incremental working-capital requirements by four percentage points, doubles the assumed tax reserve to USD250m and uses a 20x exit. The independent rebuild gives approximately **-0.66% and 3.77%** annual returns over five and ten years. This stress remains funded without additional debt, but it is an analyst sensitivity, not a calibrated downside probability.

Customer records support replacement and application-specific switching work. They do not prove group-wide retention, a supplier monopoly or customer return on investment. The Norfolk counterexample shows deferral and bargaining. M&A may produce future value, but the present model correctly credits no unpurchased future acquisitions and does not both distribute and spend the same cash.

The base-case stock-compensation treatment is coherent as an economic cash equivalent. Actual buyback prices, dilution and grant costs may differ. The model should not be described as predicting declared dividends. The distributions are residual economic capacity after the stated financing policy.

## Remaining limits and disposition

Annual cash balance is not an intrayear liquidity or foreign-cash-transfer audit. Capital needs, margins, reserve amounts and euro-debt translation remain assumptions. Legacy snapshots have different dates. Their conservation is useful, but it does not identify the actual December balance sheet.

The current-company decision remains **WAIT_FOR_PRICE_OR_EVIDENCE**. Better deal-level cash evidence, paid customer outcomes, a reconciled audited year-end balance or a changed entry price can reopen it. A 12% comparison hurdle is not the user's portfolio policy, and a lower required return can lead a different investor to another decision. No all-market cash conclusion, position size or trading authority follows.
