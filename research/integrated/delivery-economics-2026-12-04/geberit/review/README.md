# Geberit independent numerical and assumption review

Issued 4 December 2026. **PASS for independent numerical reconstruction. Funding and legal-outcome gates remain OPEN.** This is a dependent review of shared case inputs, not independent evidence that the business assumptions or returns will occur.

## What was checked

The reviewer did not import or call author model functions. [independent_review.py](independent_review.py) independently rebuilds all 30 annual paths and checks 960 numeric cells. It reconstructs debt and cash conservation, lease treatment, cash taxes, maintenance, growth investment, the strategic-capex top-up, working capital, pension funding, principal payments and required cash. It also independently checks both five- and ten-year exit conventions, the current-multiple calibration, reverse prices and every non-null reverse-growth target. Exact author inputs, calculator and output hashes are in [review-results.json](review-results.json).

| Conditional path at CHF 586.20 | Primary 5-year / 10-year IRR | Retained-current 5-year / 10-year IRR |
|---|---:|---:|
| Adverse | -19.58% / -6.95% | -2.62% / 1.06% |
| Working | -4.21% / 1.68% | 7.43% / 6.98% |
| Success | 3.26% / 6.26% | 11.51% / 9.99% |

The reference is a secondary completed close dated 3 December. Results are nominal CHF, include modeled 0.5% entry and exit costs, and exclude personal taxes. No probability weights are assigned. The primary working terminal multiple is 18.18x next-year fully funded enterprise cash, from an 8% discount rate and 2.5% perpetual growth assumption. The retained-current sensitivity uses 33.13x. These conventions produce materially different conclusions and neither is an observed future price.

## The funding question must stay explicit

The September source reports net debt without the gross debt/cash split. The model uses CHF 300m synthetic cash and a residual-debt maturity proxy of 2030. The annual report describes a CHF 500m committed facility with November 2030 maturity, undrawn at December 2025. That disclosure does not establish that today's residual debt is this facility, or that all its capacity remains available. Current draws, covenant headroom and intra-year timing remain unverified.

The independently rebuilt acceleration test pays the synthetic residual in 2027. The adverse path then misses the model's required operating and next-year-principal cash reserve by **CHF 68.17m** in 2027. Returns for that path are null. This is a modeled reserve shortfall under an assumed timetable, not proof of a contractual default. Working and success remain funded in that test. A separate CHF 150m increase in unobserved Q4 net debt creates an adverse reserve shortfall of **CHF 147.47m in 2029**. No unverified borrowing or equity injection is inserted to erase either failure.

The core conditional paths therefore cannot be described as financing certainty. A complete investment decision still needs the actual gross balance, residual maturity and available facilities. The low working returns provide a separate reason to wait under either displayed terminal convention.

## Capital and valuation sensitivity

The working five-year path funds approximately CHF 724.59m of maintenance, CHF 360.03m of growth investment and CHF 68.05m of strategic top-up. The CHF 230m annual investment plan is treated as a cash floor through 2029, a timing and cash-conversion assumption. Extending the floor through 2031 barely changes the working returns because the formula increasingly funds that level anyway. It does not establish the actual productivity of the invested money.

The working primary convention requires approximately 21.29% constant annual CHF sales growth over five years, or 13.51% over ten, to reach a 10% analytical return at the reference price while retaining the other model assumptions. Those are demanding reverse requirements, not business forecasts. They also do not equal management's local-currency cycle target.

For the same working cash path, the calculated prices for a 10% analytical return are approximately CHF 302.52 over five years and CHF 291.38 over ten under the primary convention. Retaining the current analytical multiple gives CHF 522.53 and CHF 453.70. These are assumption-dependent sensitivities, not orders, price targets or user-approved hurdle rates.

## Evidence and preserved review history

The reviewer checked the issuer's strategic investment disclosure and the annual report's facility note against the model assumptions. The statutory gross-spend cash bridges independently reproduce CHF 653.0m for FY2025, CHF 246.1m for H1 2025 and CHF 214.3m for H1 2026. Accounting reproduction does not establish normal maintenance needs or cash availability to shareholders.

The disclosed competition-law investigation has no quantified charge in the model. A pending investigation is not a misconduct finding. Its present status, exposure and potential remedies still need resolution. The review does not turn a zero reported annual fine into a clean bill of governance.

The exact first executed reviewer script and output are retained under [drafts/v1-capex-horizon-diagnostic](drafts/v1-capex-horizon-diagnostic/archive-receipt.json). Its supplemental capex-duration test extended through 2032 while leaving the five-year terminal bridge unchanged, so that supplemental five-year diagnostic was not fully aligned. The final reviewer tests an extension through 2031. Core author reconstruction never changed. To reproduce the archived reviewer, install its exact script temporarily in the current review-script location, so its original relative input references remain valid. No original archived bytes are altered.

All results are calculations and dependent sensitivity tests. They add zero independent market trials, zero independent validation evidence and no capital authority.
