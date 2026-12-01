# Independent material review: RateGain

1 December 2026. Reviewed by a separate agent. Scope: funding, claims, terminal cash, valuation basis and return arithmetic. This is not a full independent company underwriting or new market trial.

## Conclusion

**The final corrected model passes the independent material arithmetic review.** The working return is conditional on margin, retention of accumulated cash and exit valuation. It should not be treated as a demonstrated minimum return.

The first review did not identify a terminal funding gap. Root subsequently found that terminal owner cash omitted required operating-buffer growth, entry valuation deducted all opening cash while exit excluded required cash, and investor costs were omitted. The author corrected all three and preserved the earlier model in `revision_history/v1_before_terminal_buffer_review/`. The findings below refer to the corrected version and supersede the earlier numerical endorsement.

After the author confirmed its files were final, a separate reviewer independently rebuilt the material formulas directly from `model-inputs.json`, without running the author's output-writing routines. All 40 annual cash, debt, equity-funding, share-count and terminal-owner-cash rows matched. Both horizons' terminal equity, transaction costs and 10/12/15/18% reverse-price identities matched. The existing `audit.py` and `review-results.json` were refreshed by the author after root's findings, so they are not themselves represented as a second independent validation. New independent market trials: zero.

## What passed

- September cash of ₹239.206 crore and borrowing debt of ₹733.25 crore match the provided H1 consolidated source extraction. The model excludes separately disclosed lease liabilities and charges lease cash. It does not subtract the lease principal claim again at exit.
- Adjusted EBITDA excludes finite Sojern award expenses. The model then pays the assumed finite award cash once. It does not also subtract the financial award liability from enterprise value. Ordinary SBC is treated separately through a forecast cash addback and dilution. Terminal owner cash stops adding ordinary SBC back.
- Opening cash is carried through debt repayment and the operating reserve. Exit includes only excess cash. Cumulative operating cash is not also distributed as a dividend, so the terminal cash credit is not duplicated.
- The working **18x multiple applies to normalized unlevered owner cash after capex, lease cash, tax, incremental working capital and required operating-buffer growth**. It is not an 18x gross-media-revenue or EBITDA valuation.
- The unchanged-multiple comparison consistently deducts only opening cash above the required buffer. Required opening cash is ₹153.0414 crore, opening excess is ₹86.1646 crore, and entry EV before finite employee claims is ₹8,496.2536 crore. Dividing by first-year normalized owner cash gives **17.219648×**. Working returns at that same exit multiple are **10.95% / 11.44%** over five / ten years.
- Investor outflow is ₹662.10 × 1.005. Exit cash per share is terminal equity divided by the diluted shares, multiplied by 0.995. No interim dividend is assumed. Retained cash is consequently credited once at exit, not both distributed and retained.
- Model stress paths explicitly raise hypothetical discounted equity when their assumed mandatory debt repayment cannot be met. The ordinary stress raises approximately ₹53.3 crore, while the funding-failure stress raises ₹431.6 crore. These paths are conditional on financing access, not a proof that funding is available.

## Material qualifications communicated directly to the author

1. **The $29 million is not a verified remaining payable.** FY26 note 40 discloses $14 million conditional employee earnout and $15 million ESAR benefit with a minimum cash backstop. Treating the full original pot as future cash may overstate remaining obligations if amounts were already paid. Conversely, the $15 million backstop is not an established maximum under every share-price outcome. The model is a disclosed fixed-cash settlement assumption, not a universal liability cap. The author confirmed this interpretation and was asked to retain it explicitly.
2. **Cash-retention value is material.** Working ten-year exit equity includes approximately ₹6,486 crore excess cash, **25.50%** of exit equity. The five-year percentage is **13.28%**. That cash is not mechanically distributable or guaranteed to survive future acquisitions. The existing 25%/50% cash-value haircuts and unproductive-acquisition spending sensitivities address this dependency.
3. **The working return is valuation sensitive.** At 18x owner cash, working returns are **11.81% over five years and 11.80% over ten**. At 12x, they are **4.43% and 8.66%**. At a 20% margin with the 18x multiple, they are **7.76% and 9.91%**. The successful-scaling case at 22x gives **22.40% and 18.69%**. These are dependent variations, not calibrated probabilities. Exact 12% and 15% preferences are not met by the working case at the reference price.
4. **Revenue reporting remains a business-model qualification.** The annual-report policy records principal gross revenue for relevant marketing arrangements, with media spending expensed. Applying a sustainable EBITDA margin then charging owner costs is coherent. Gross revenue growth still does not independently prove improving product economics, pricing power or gross profit.

## Source scope

The earlier independent review read the author's retained FY26 annual-report text around note 40 and revenue policy, H1FY27 consolidated balance sheet and cash-flow extraction, and the Q2 transcript's cash-collection explanation. The H1 transcript explicitly identifies a one-time collection acceleration. The final review independently checked the revised model's economics and arithmetic, and did not reacquire those PDFs or audit all their pages. The source acquisition and full-case interpretation belong to the author's manifest and note.

## Final reviewed hashes

| Author file | SHA-256 |
|---|---|
| model.py | `0eed18507819fdf57d6553ad1a7dce52b04c261bb4961573060ab7f07388f739` |
| model-inputs.json | `285c6f063e65b009b45cc2b1bc9336eef5cc659b82e1ed4628e9826eab0e936a` |
| model-results.json | `1fabe9660b28b5388d2165f47a774db69eb8e67495e9e30967e032bfadca613c` |

These hashes match the final files declared stable by the author and identify the exact reviewed state. They are not evidence that the modeled outcomes will occur.

No author files were edited. No new candidate disposition or portfolio policy was imposed by this arithmetic review.
