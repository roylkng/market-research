# Review and correction record

Assessment date: 2 December 2026 IST. This note describes corrections within the current underwriting session. It does not rewrite prior dated cases or supply new independent evidence.

## 1. Direct September dilution filing supersedes annual reconstruction

The first draft reconstructed outstanding options from the FY26 annual table and later grants and exercises. It used 201,649 remaining awards and 46,198,197 modeled shares. That reconstruction was described as conservative. Direct parsing of the September NSE shareholding XML then established 236,262 outstanding ESOPs and 46,231,510 fully diluted shares.

The October exercise moved 1,300 options into issued capital. The corrected bridge is 45,996,548 issued shares plus 234,962 remaining awards, or 46,231,510 diluted shares. The 33,313 difference from the older reconstruction is unresolved. The older number cannot be called an upper bound. Reserved ungranted scheme capacity is not counted.

The current working normalized-cash returns are −4.012899% over five years and 3.064540% over ten years. The immediately prior reconstructed inputs reproduce the observed earlier −3.999026% and 3.072043% figures.

The pre-correction files had already been overwritten when preservation was requested. `superseded-draft-inputs-reconstructed.json` was reconstructed from the exact earlier input printout retained in the session. `superseded-draft-results-reconstructed.json` was recomputed with the then-current calculator logic. They are **diagnostic reconstructions only**. They demonstrate the dilution effect and reproduce the observed normalized-cash results. They do not establish byte-identical custody of every historical draft script or output. They are not an additional evidence observation or an independent model.

## 2. Continued-growth terminal must fund the following capacity

An earlier draft's continued-growth terminal used forward year-eleven cash without a year-twelve capacity requirement. That could give the forward terminal year free capacity at the edge of the model. The corrected input arrays extend through year twelve. Year ten funds capacity for year eleven, and forward year eleven funds the capacity required in year twelve.

With the earlier reconstructed share count, this changed the ten-year working continued-cash result from the earlier reported approximately 3.5651% to 0.953407%. After the direct September dilution correction, it is 0.946050%. The current success continued-cash ten-year result is 11.386211%. The normalized-growth terminal results were not changed by the capacity lookahead correction. No reconstructed diagnostic is represented as reproducing all pre-lookahead historical outputs.

## 3. Financial statement and finance-source cross-review

The parent reviewer visually inspected the consolidated interim balance sheet and cash flow on PDF pages 10 and 11. The cash flow explicitly reports zero dividend paid in H1. The subsequent deduction of the prior-record ₹13.7985744 crore dividend therefore does not duplicate an H1 cash payment.

The ₹16.59 crore other-current-financial-liability pool is not disaggregated. The main cash bridge assumes the prior-record dividend overlaps it and settles the balance in year one. A separate sensitivity pays the full additional dividend amount again to cover the no-overlap case. This is a disclosed allocation uncertainty, not an exact December liability schedule.

The parent reviewer also confirmed the CARE annexure's named cash-credit limits of SBI90, HDFC45 and Standard Chartered45, totaling ₹180 crore. The proposed ₹19 crore line is excluded. Rated existing limits do not guarantee undrawn availability, covenant compliance or refinancing. Incremental project finance and finite rescue equity remain assumptions.

The parent reported no numerical blocker in the reviewed model and required prominent disclosure of healthcare revenue/device proxy limitations and terminal normalization. Both appear in the README. Parent packet verification checks reproduction and annual cash, debt, share, capex and capacity identities. A passing reconciliation is not evidence that scenario assumptions will occur.

The CarTrade agent separately reviewed the calculator, inputs and narrative. It reported no arithmetic or finite-financing blocker and confirmed the one-year-ahead capacity funding, terminal lookahead, half-year new-debt interest, fixed rescue price, working-capital treatment of client advances and absence of a royalty add-on. It requested clearer separation between the assumed normalized terminal growth-capital ratio and the explicit expansion capacity formula. That clarification was added to the README.

## 4. Evidence interpretation corrections and limits

- The specific Toby Reusable and Mira platforms remain development opportunities in the October call. The September AGM's “commercialized Toby” reference is retained as a scope discrepancy, not a basis for paid commercial revenue.
- Canadian recall notices are specific to products, lots and dose configurations. Program association does not identify the affected-lot manufacturer, root cause or Shaily liability. Later Apotex results support continuing Canadian commercial adoption, not recall closure.
- The May appointment is COO Healthcare, not CEO Consumer. The source's scratch filename is historically labeled `ceo_appointment.pdf`. Its title is described correctly in the narrative.
- The source XML retains original bytes. All 21 PermanentAccountNumberOfShareholder fields are already masked or empty in the NSE original. No identifiers were unmasked or altered.
- The final source clock is an observed timestamp, not a planned future research cutoff. Capture timestamps remain their actual recorded UTC observations.

## 5. Remaining material model limits

Revenue divided by devices is a blended healthcare proxy, not a contractual pen selling price. Expensed R&D and incentive costs remain inside assumed margins, with additional capitalized development spending. Existing-award dilution plus recurring compensation expense introduces a modest conservative overlap. No independent royalty stream is added.

Maintenance, tax depreciation, working-capital ratios, project finance, qualification timing, capacity cost and normalized terminal capital intensity are analyst assumptions. Actual customer contracts, take-or-pay volumes, supplier terms and quality liability allocation are not available. The failed-commercialization case stops at finite financing failure rather than silently adding unlimited rescue funding.

Current-price disposition remains **pass at this price with a narrow capability watch**. No integrity allegation is inferred from missing contract information or source scope discrepancies. A proven material integrity issue would require a separate non-compensating decision.
