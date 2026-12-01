# Review, corrections and evidence limits

Assessment date: **2 December 2026 IST**. The analysis has author review, cross-review by the other company researcher, a separate RateGain review and root integration review. No material numerical blocker remains in the reviewed analytical files. Exact staged-tree review and exact-head remote CI are separate publication gates. Their final identities and outcomes are recorded in the focused pull request, rather than inferred from this note.

## What changed because of review

| Issue | Resolution | Decision effect |
|---|---|---|
| Shaily annual-report option reconstruction was described as conservative | The newer direct September filing reports 46,231,510 diluted shares. Known October exercise moves options into issued stock without changing that total. The lower reconstructed bridge is superseded. | Small reduction in normalized-cash per-share returns. Current working −4.0129% / 3.0645%. |
| Shaily continued-growth exit could obtain free capacity beyond the model boundary | Extended the lookahead so forward year eleven pays for the capacity needed in year twelve. Mature normalized capital intensity remains a separate explicit assumption. | Working continued-growth ten-year return falls to 0.9461%. Normalized-growth return is unaffected by this capacity correction. |
| CarTrade allocated negative cash to diluted subsidiary holders | Exact prior calculator, inputs, results and annual ledger were preserved. The corrected main ledger makes the parent fund 100% of negative segment and transaction cash, with diluted entitlement applied to positive cash. It assumes no rescue contributions from employee option holders or minorities. | Working returns are −4.5340% / 3.3442%. Severe funding now breaches the assumed reserve in year seven after using ₹200cr debt and ₹300cr equity. |
| CarTrade severe-path language could confuse a reserve shortfall with insolvency | Final cash is ₹88.7388cr against an assumed ₹100cr reserve, a ₹11.2612cr gap. The path stops there. The earlier exact draft failed in year eight. Intermediate transaction-only diagnostics are separately scoped in the review history. | An explicit funding-limit stress, not a claim of actual or legal insolvency. The current-price decision does not change. |
| A high current multiple could be hidden by a lower exit convention | Both full cases show the same operations with their current analytical valuation retained. | Shaily 18.81% / 14.09%. CarTrade 15.26% / 13.20% at the corrected 74.9840x working entry cash multiple. Lower main-case returns include valuation compression. |
| CarTrade acquisition history risked being characterized as an unforeseen failure | The FY24 audited acquisition note says transaction losses were already known and allocates Sobek goodwill to classifieds. | The closure supplies evidence of deliberate scope control. The new partnership tests continued capital discipline. |
| CarTrade ownership cash reserve was too easy to mistake for a measured liability | The full NCI book reserve is explicitly an assumption. Full headline treasury with no NCI reserve is retained as an upper-cash diagnostic. | Working returns improve only to approximately −4.09% / 3.51%. Treasury ambiguity does not drive the price conclusion. |
| RateGain ten-year working return is below an exact 12% preference | Brief language now says around 12%, with ten-year slightly below. Growth solutions apply only to years two through five. | No rounding-based promotion or implied twelve-percent clearance. |
| CarTrade annual ledger gained an explicit period-end date | Integration verifier parses the date separately and checks each December 1 anniversary. | Resolved a real verification failure without changing economic calculations. |
| One web-only RHI customer page had an unsupported publication date | Publication date set to null with an explicit limitation. Actual observation date retained. | No economic change. Source and observation clocks remain separate. |

## Review coverage

The **Shaily author** completed the ten-lens case and numerical correction record. The **CarTrade researcher** independently inspected Shaily's funding, capacity, debt, reserve, distribution and terminal mechanisms. Root visually re-read the original H1 consolidated balance sheet and cash flow, confirmed the zero H1 dividend payment, and checked the CARE named cash-credit limits. Rated limits are not guaranteed undrawn funds. [Shaily review](shaily/review.md), [independent Shaily review](cartrade/shaily-cross-review.md).

The **CarTrade author** completed the cash, ownership, transaction and governance case. The **Shaily researcher** identified the negative-cash ownership-allocation problem, inspected its correction and independently reproduced all four final scenario result objects. The positive-cash dilution and full negative-cash funding convention are now visible. Root read the final model, visually inspected the original balance sheet, reviewed the acquired-goodwill note and challenged the treasury and minority reserve. [CarTrade review](cartrade/review.md), [independent CarTrade review](shaily/cartrade-cross-review.md).

The **discovery researcher** independently reproduced RateGain's current outputs and reconstructed cash, debt, compensation dilution, terminal value and all twelve reverse-growth solutions. Selected source originals and their hashes were checked. Its review preserves the inherited employee-claim limitation: the ₹275.5cr assumption comes from the full award pots, not a newly established unpaid balance. [RateGain independent review](rategain/independent-review.md).

Root separately read the **discovery** narrative and calculator, including the finite Pricol project life, working-capital recovery, Foseco enhancement clock and conditional acceptance. Pricol's secondary sale recipient is corroborated by the buyer's own announcement. Rishabh units, corrected EPS and duplicate share-allotment treatment were checked by the discovery researcher. These remain bounded discoveries rather than completed stock valuations. [Discovery review](discovery/review.md).

## Numerical and historical verification

`verify_packet.py` runs with **Python 3.12.14**. It reproduces eight current outputs without changing source files, plus two exact preserved CarTrade draft outputs. Current financial checks cover **308 annual cash rows**: 35 Shaily, 40 CarTrade, 160 RateGain grid rows and 73 Pricol project rows. It also checks six security/ISIN/close identities, cash and debt conservation, share dilution, capex and capacity, dividend and terminal bridges, reverse entry arithmetic, finite-claim totals and final-only project working-capital recovery.

The CarTrade draft is exact retained custody. The Shaily old-input files are explicitly **reconstructed diagnostics**. They reproduce the observed old normalized-cash headlines but do not establish the byte identity of every historical script or terminal-continuation output. Those two forms of historical evidence are not conflated.

RTA accounting uses **Python 3.11.18**, preserving its existing numerical environment. Six new records are dependent calculation or review artifacts. Five cover the four current lanes and Shaily reconstruction. The sixth covers the exact superseded CarTrade draft. All have zero independent market-trial and validation-evidence increments, null p values and no new FDR membership. The previous **118 records**, FDR definitions and calculations, and **77 source-feasibility references** remain semantically unchanged. Totals become **124 explicit records and 201 accounted objects**. New result blob hashes identify the actual final or preserved files.

The CI change adds only the new packet verifier to the existing research gate. It does not remove, weaken or rewrite a prior check. No frozen H/PF/HG/AE protocol, result, schedule, portfolio rule or capital authority is changed.

## Source and visual-artifact checks

The archive contains **89 unique valid originals across 97 source records**, totaling **222,478,683 original bytes** before compression. Every retained original is hash-checked from disk and again from the ZIP. Failed RHI challenge pages and the failed old India Code endpoint are not represented as captured source originals. Web-only RHI readings retain their distinct status. Public shareholding XML identifiers were already masked or empty. No unmasking was attempted.

The eight-page PDF and overview image draw from the reviewed model files. Every page was rendered and visually inspected. Revised pages were inspected again after substantive corrections. Artifact IDs, saved versions and hashes after metadata application are in [delivery.json](delivery.json). The source archive and original hashes are mapped in [custody.json](custody.json).

## What this review does not establish

Arithmetic, retained bytes and a passing software suite do not validate a business forecast or a stock-selection advantage. No probability calibration, realized return test, independent market outcome or guarantee of future financing is added. Customer contribution, qualification, contract terms, product quality responsibility, parent distributability and future valuations retain the explicit uncertainties in each case. Source gaps are not automatically findings of misconduct. A company-level pass is not a whole-market allocation instruction.
