# Pricol author review

Date: 2 December 2026 IST. Financial source date: 30 September 2026. Price: completed 1 December NSE EQ session. Final bounded filing check: **12:55:14 IST**, 13 November through 2 December.

## Review status

`AUTHOR_CHECKS_PASS_NOT_INDEPENDENT_VALIDATION`.

The substantive conclusion is **promote to active underwriting, with purchase classification WAIT_FOR_EVIDENCE**. This case is economically promising in a reasonable conditional working path. Missing allocated balances do not justify refusing to model the business. Missing signed primary financing does prevent treating sponsor backing as available cash.

The parent owns independent review, combined packet integration, accounting, approval and publication. This author has not edited root handoffs, accounting, CI, earlier packets or branch state, and has made no trade, portfolio or automation change.

## What was checked

1. Read the repository operating instructions and the prior Pricol discovery lane before creating this new case. Prior decisions are preserved.
2. Recaptured the exact 1 December NSE bhavcopy and selected PRICOLLTD, EQ, ISIN INE726V01018. The original hash matches the prior packet and the close is ₹611.85.
3. Retrieved and hashed 21 primary source records, including original PDFs, company and buyer announcements, rating rationale, competitor results, ownership XML and bounded exchange API responses. `source-manifest.json` identifies each original and limits its claimed coverage.
4. Visually checked H1 statutory balance-sheet and cash-flow pages 3 and 4 against the extracted columns. H1 remains limited-review information, not a full annual audit.
5. Distinguished the signed scheme, entitlement report and fairness opinion. The latter two do not establish intrinsic value. Exact allocation data are missing, not zero.
6. Read the actual 13 November board outcome separately from the adjacent agreement filing. It expressly says the company receives no transaction consideration and identifies non-compete obligations. No primary financing commitment was inferred.
7. Read selected FY26 R&D, compensation, related-party, supplier-finance and audit disclosures, plus the original auditor resignation explanation. This was not a complete forensic review or an all-regulator search.
8. Used Python 3.12.14 and the standard library. Two calculator runs produced identical result, ledger and grid hashes. The generated ledger contains 247 rows. Independent arithmetic recomputation checked issuer cash/shares, ownership, distributions, source balances and IRR NPVs. These are author checks, not independent validation.

The detailed checks, runtime, input hash and output hashes are in `author_checks.json`. The model's inline assertions additionally reconcile cash and debt each year, enforce financing caps and terminate an entity's forecast when its finite plan cannot fund the minimum cash requirement.

## Corrections and conservative boundaries during authoring

- A company newspaper-reproduction PDF was initially captured under an imprecise results label. It was relabelled before modeling. All financial inputs use the full statutory NSE results file, not that reproduction.
- The initial filing id `board_20261113` refers to the adjacent agreement announcement. The actual board outcome was separately captured as `actual_board_outcome_20261113`, S21. Both are retained with their exact URLs.
- Expanded the final announcement check from 23 November to the whole post-transaction window beginning 13 November. Its seven rows reveal no later commissioning confirmation at the cutoff.
- Kept the 2 December Sanand date as scheduled. No completion claim is made. Chhatrapati Sambhajinagar remains a 4 December plan.
- Kept annual-report R&D at its stated standalone scope. The presentation's higher headline was not silently substituted or accused of being false.
- Included ongoing technology refresh, incremental standalone overhead, separation cash and issuance fees. No technology tax deduction is assumed because asset character is unspecified. This zero is an explicit scenario assumption, not a claimed fact.
- Supplier financing is already within reported short-term borrowings. It is not added again. Lease cash is charged and terminal EBITDA uses that basis, so capitalized lease debt is not also subtracted at exit.
- Promoter consideration is excluded from company capital. Future primary issuance creates shares at explicit hypothetical prices, dilutes the nonparticipating legacy owner and consumes a finite cash cap.
- No probability is attached to the paths. No 12% or 15% hurdle is imposed as a universal investment rule. Return requirements are selectable sensitivity inputs.

## Findings that survive the checks

| Finding | Interpretation |
|---|---|
| Working 19.11% five-year and 14.45% ten-year IRR at the central 16x/14x illustration | The current combined price can work under a plausible paid-for operating path |
| Working 14.05% ten-year at the current H1-annualized blended multiple | A favorable result is not dependent on unexplained multiple expansion |
| Adverse 5.47% ten-year, success 19.83% | Operating and funding outcomes matter more than a single target price |
| Working gross primary funding ₹575.93cr | Sponsor support must eventually become a real financing mechanism |
| No-primary-equity scenario fails | The same modeled growth plan cannot simply use the promoter's sale proceeds |
| Working 96.06% of undiscounted receipts are terminal equity value | The long-term case still depends heavily on sustainable earnings and future pricing |
| Initial debt/cash allocation alternatives change combined working returns little under the tested caps | Allocation uncertainty is important for entity liquidity, but need not block all combined valuation work |

## Remaining limitations to carry into the decision

- Actual split accounts, loan/cash allocations, brand/shared-service contracts, non-compete scope and final effective/listing timetable are unknown.
- Neither debt caps nor issue prices are lender or subscriber commitments. Buyer secondary consideration does not prove a minimum primary funding amount.
- September balances are held constant to the December model start. This is a disclosed approximation, not reconstructed intervening cash accounts.
- Calendar operating paths are hypotheses. Installed capacity, management ambitions and customer comments are not binding minimum purchases.
- Working capital uses inventory plus receivables less trade payables. Other operating balances are not separately forecast. A five-percentage-point NWC stress is included.
- Depreciation, lease cash, tax, maintenance capex and growth-capacity intensity are proxies. Their actual entity allocation will differ.
- Future option/award plans are unknown. Existing disclosed options/convertibles are absent, but the model only charges the hypothetical primary issuance it explicitly describes.
- The model does not assign personal taxes, trade dealing costs, probabilities, legal advice, causal confidence or forecasting skill. It reports returns before shareholder personal taxation.
- Visteon is a contemporary competitive and warranty-risk counterexample, not a matched historical backtest or evidence that Pricol will repeat its outcome.

## Independent review request

Review `calculate.py`, `inputs.json`, source scope and the distinction between conditional economic attractiveness and actionable financing evidence. Check the funding equation, debt rollover assumptions, tax/lease convention, terminal basis and source-to-price/ownership bridge. Record any independent conclusion outside this author review.

## Independent review received

The global-discovery lane subsequently recorded **no blocking arithmetic or ownership error** in [the separate independent review](../reviews/pricol-independent.md). It reconstructed all 247 ledger rows, rechecked the scheme and actual board outcome, and reproduced the baseline returns. Its dependent sensitivities and code remain in the reviews directory.

The author added disclosure clarifications for required debt redraw/rollover access, the retained business's 19.86% first-five-year revenue growth, and the all-cash terminal convention. The README also reports the review's margin and surplus-cash sensitivities. No baseline input, calculator or result was changed in response. Root remains responsible for integrated-packet approval and publication.
