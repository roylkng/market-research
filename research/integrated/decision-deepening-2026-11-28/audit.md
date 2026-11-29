# Decision-deepening packet: focused consistency audit

**Finding: the completed reviews found no unresolved material arithmetic or cash double count within their stated scope. This is not validation of future business performance.** The Shilchar terminal-cash correction is incorporated in model v1.1. CMS now includes the conditional FSS settlement sensitivities. CAMS and the bank cases retain their disclosed economic, source and conduct limitations.

Audit compiled at **2026-11-28T18:55:16.498203+00:00**, after reading the current case and model bytes. This note consolidates the industrial and CMS reviews, [the independent CAMS/banks review](cams_banks_review.md), its [calculation record](cams_banks_review.json), and the root analyst's bank review recorded in [banks.json](banks.json). No new model tests or broader research were performed for this consolidation.

## Review scope and outcome

| Case | Completed consistency work | Result and boundary |
|---|---|---|
| Shilchar | Reported-owner PAT bridge, corporate-action-adjusted shares, funded annual cash bridge, per-share dividends, terminal excess cash, IRR and reverse-value identities across five and ten years | Final base returns **6.67% / 6.70%**. Main scenarios are funded under their assumptions. Business sufficiency of capex, cash conversion and future margins remains unverified |
| CMS | Historical cash bridges, full lease cash, retained-cash roll-forward, dilution, terminal owner cash and surplus, five-year IRRs and reverse capex equations | Base five-year return **10.21%**, with narrow headroom at a 10% preference. The additional FSS sensitivity can remove that headroom. The finite-runoff alternative is not a separately funded ten-year operating model |
| CAMS | Independent reconciliation of owner PAT, cash taxes, pre-working-capital cash, selected cash, leases, shares, treasury restrictions and model reproduction | Base returns **0.77% / 6.80%**. No material arithmetic or cash double count found. Segment growth, acquisition economics, minority allowance and terminal multiple remain assumptions |
| ICICI and HDFC | Root review of book/share bridges, retained capital, payout limits, terminal maturity formula, dilution and funding diagnostics. Bank agent separately reproduced the saved results | No material arithmetic issue identified. Capital definition, issued-share proxy, terminal required-return and conduct limitations remain explicit. Economic qualification and evidence-gate clearance are separate decisions |

Sources: [industrial.json](industrial.json), [cms.json](cms.json), [cams_banks_review.md](cams_banks_review.md), and [banks.json](banks.json). Returns describe the specified scenarios, not calibrated probabilities or safe yields.

## Corrections and limits that materially affect interpretation

### 1. Shilchar: required operating cash is not a second asset

The root review identified that an earlier draft added all closing cash to an operating-earnings multiple while also requiring a 5% sales cash reserve. **Version 1.1 adds only `max(0, closing cash − operating reserve) − debt`**. The operating multiple includes the liquidity required to run the business. All return, entry-price and reverse-expectation tables were recomputed.

The corrected base entry ceilings satisfying both horizons are approximately **₹2,777 / ₹2,321 / ₹1,947** at 8% / 10% / 12% preferences. Five-year cash already prepays the following year's incremental capacity, a conservative treatment relative to capitalizing year-five earnings alone. The cash model still simplifies non-trade operating assets and within-year liquidity. Its stress borrowing is a financing need, not a verified committed facility. [Industrial model and review record](industrial.json)

### 2. CMS: FSS settlement is conditional, not automatically another charge

The ₹55 crore contractual balance at March is established, but its H1 payment was not separately verified. The final case now tests an additional reserve **only if settlement remains unpaid and falls outside the forward capex budget**. A ₹55 crore reserve reduces the 10% value from ₹211.98 to ₹209.90 and base IRR from 10.21% to 9.98%. A ₹5 crore reserve gives ₹211.79 at 10%. Neither sum is asserted to remain outstanding. Charging it after it was paid, or after including it in forecast capex, would double count. The WAIT disposition remains appropriate under the case's stated evidence gate. [CMS settlement discussion](cms.md) and [saved sensitivities](cms.json)

### 3. Banks: use current payout constraints and a consistent maturity formula

The root review checked the **10 March 2026 RBI Directions effective FY27**, including previous-year CET1, the D-SIB adjustment, adjusted PAT after deducting half of net NPAs, eligibility restrictions and the aggregate 75% PAT ceiling. The prior annual-report payout regime was not carried forward. Requested central payouts of 20% for ICICI and 25% for HDFC pass the modeled limits. The terminal calculation also applies the payout bucket, including the temporary restriction on ICICI's five-year exit payout. Actual future distributions remain board and regulatory decisions. [RBI Directions, paragraphs 4, 7–8 and 11–13](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13319)

The unconstrained mature formula is `(r − g) / [(1 + d)(1 + k) − (1 + g)]`, where `r` is opening-book ROE, `g` retained book growth, `d` dilution and `k` the terminal market return requirement. The model respects payout caps during transition before applying the stable tail. Its 10% terminal market return assumption is distinct from an investor's 8%, 10% or 12% entry preference. Higher required terminal returns materially reduce value. The root review found no material arithmetic issue in this formulation. [Bank maturity and independent-review record](banks.json)

This does not verify sustained ROE, future capital eligibility or funding at current growth rates. HDFC's RWA-definition/initial-capital discrepancy, ICICI's incomplete current issued-share bridge, and HDFC's unresolved conduct/succession gate remain material boundaries. Failed or truncated HDFC PDF captures are not counted as completed original-document reviews. [Bank limitations](banks.md)

### 4. CAMS: the historical cash anchor is not a pure operating-tax normalization

CAMS removes treasury income from pre-working-capital cash but retains all reported cash taxes. Tax attributable to treasury earnings is not separately reallocated. The approximately 36.79% TTM cash-margin anchor is therefore a conservative historical after-tax proxy. No unsupported tax add-back was introduced. Zero modeled treasury earnings is another assumption, while opening and retained cash are credited once. This treatment must not be described as a precisely normalized operating tax rate. [Independent CAMS review](cams_banks_review.md) and [CAMS tax-scope disclosure](cams.md)

## What the audit does and does not establish

The completed checks support units, ownership scope, accounting bridges, funded cash identities, dividend timing, dilution, terminal-cash treatment and reproducible scenario arithmetic. They do not establish marketwide superiority, adequate physical replacement spending, approvals or renewals, future margins, growth from acquisitions, clean minority ownership economics, exhaustive conduct clearance, or the likelihood of any scenario. The case source registers preserve which items are reported facts, issuer claims, assumptions and unknowns.

Source-byte hashes identify the captured files. They are not independent authenticity certifications. Review coverage remains bounded to the pages and records disclosed in each case. No portfolio trade, allocation or minimum user return requirement follows from this audit.

## Final case and model fingerprints

SHA256 values below were computed directly from the current bytes at the timestamp above. They cover the four case families and executable models. The changing decision register, README, archive assembly and visual brief are deliberately outside this fingerprint snapshot. Subsequent edits require refreshed hashes.

| Final file | Bytes | SHA256 |
|---|---:|---|
| [industrial.md](industrial.md) | 35,999 | `fda191f7b49d624e81b77b1c37a4e5b92fa515c474cd73e60cc26c0086ab692d` |
| [industrial.json](industrial.json) | 149,245 | `b3c9d6b108cafbd4975d8572d8cdc5105228effe271440ec865477919482ff52` |
| [cms.md](cms.md) | 40,580 | `b2f2c0a98df2225e6b8161f90df20d108fca60a66ed85995d647245bc2b69950` |
| [cms.json](cms.json) | 57,502 | `40f5a2844eabab059d25c2ff46e032f32d221312477ea38c4507716daff09520` |
| [cams.md](cams.md) | 21,066 | `c62615ded599095b9af472253d3780333a60f39c11ee500552ff93f20812ce9b` |
| [cams.json](cams.json) | 81,442 | `b17fc97234c7563d1fd7c9c7064004f2b8f112436bcbcb813b454d7f80abdb87` |
| [banks.md](banks.md) | 29,581 | `0a974cc0448b24c7abcf6a7136b9f0f0734211471b10fe7a32beef921fee0ee8` |
| [banks.json](banks.json) | 193,499 | `6e8a046720e09abd7d0d471a64a65c1b6b1022a891ca16dbbd2ba523de04d0e8` |
| [industrial_model.py](industrial_model.py) | 14,043 | `521b54e4f15b93afffa2529386ab4490a09c374c46bc1bddc5bf0a3bf32bd02c` |
| [cms_model.py](cms_model.py) | 12,991 | `01db7be5216fd63a497c1de9d489a48c953200b270f84508edc3d212061e848b` |
| [cams_model.py](cams_model.py) | 10,736 | `5c2fa3faf56ae52ff525c3a29308ade489fe906f13a91afeb48f219c76943d8b` |
| [banks_model.py](banks_model.py) | 25,334 | `b7fec5acb1901b84d0a71ec34db1b2d12fd63e94646b7e0bc4344d089673a78f` |
