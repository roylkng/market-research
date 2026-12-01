# Independent material review: RateGain

1 December 2026. Reviewed by a separate agent. Scope: funding, claims, terminal cash, valuation basis and return arithmetic. This is not a full independent company underwriting or new market trial.

## Conclusion

**No arithmetic blocker or material double count found in the four scenarios.** The working return is conditional on margin, retention of accumulated cash and exit valuation. It should not be treated as a demonstrated minimum return.

The reviewed author-file hashes and exact checks are in `review-results.json`. `audit.py` independently reconciles annual cash, debt, share changes, terminal equity, CAGR and reverse-price identities without writing any author files. All four published cases reproduced, with 40 annual rows and five historical cash bridges reconciled. New independent trials: zero.

## What passed

- September cash of ₹239.206 crore and borrowing debt of ₹733.25 crore match the provided H1 consolidated source extraction. The model excludes separately disclosed lease liabilities and charges lease cash. It does not subtract the lease principal claim again at exit.
- Adjusted EBITDA excludes finite Sojern award expenses. The model then pays the assumed finite award cash once. It does not also subtract the financial award liability from enterprise value. Ordinary SBC is treated separately through a forecast cash addback and dilution. Terminal owner cash stops adding ordinary SBC back.
- Opening cash is carried through debt repayment and the operating reserve. Exit includes only excess cash. Cumulative operating cash is not also distributed as a dividend, so the terminal cash credit is not duplicated.
- The working **18x multiple applies to normalized unlevered owner cash after capex, lease cash, tax and incremental working capital**. It is not an 18x gross-media-revenue or EBITDA valuation.
- Model stress paths explicitly raise hypothetical discounted equity when their assumed mandatory debt repayment cannot be met. The ordinary stress raises approximately ₹53.3 crore, while the funding-failure stress raises ₹431.6 crore. These paths are conditional on financing access, not a proof that funding is available.

## Material qualifications communicated directly to the author

1. **The $29 million is not a verified remaining payable.** FY26 note 40 discloses $14 million conditional employee earnout and $15 million ESAR benefit with a minimum cash backstop. Treating the full original pot as future cash may overstate remaining obligations if amounts were already paid. Conversely, the $15 million backstop is not an established maximum under every share-price outcome. The model is a disclosed fixed-cash settlement assumption, not a universal liability cap. The author confirmed this interpretation and was asked to retain it explicitly.
2. **Cash-retention value is material.** Working ten-year exit equity includes ₹6,486 crore excess cash, approximately 25.0% of exit equity. The five-year percentage is 12.85%. That cash is not mechanically distributable or guaranteed to survive future acquisitions. The existing 25%/50% cash-value haircuts and unproductive-acquisition spending sensitivities address this dependency.
3. **The working return is valuation sensitive.** At 18x owner cash, working returns are 12.76% over five years and 12.13% over ten. At 12x, they are 5.28% and 8.95%. At a 20% margin with the 18x multiple, they are 8.82% and 10.26%. These are dependent variations, not calibrated probabilities.
4. **Revenue reporting remains a business-model qualification.** The annual-report policy records principal gross revenue for relevant marketing arrangements, with media spending expensed. Applying a sustainable EBITDA margin then charging owner costs is coherent. Gross revenue growth still does not independently prove improving product economics, pricing power or gross profit.

## Source scope

Read the author's retained FY26 annual-report text around note 40 and revenue policy, H1FY27 consolidated balance sheet and cash-flow extraction, and the Q2 transcript's cash-collection explanation. The H1 transcript explicitly identifies a one-time collection acceleration. I did not reacquire these original PDFs or audit all their pages, and do not claim new source capture. The source acquisition and full-case interpretation belong to the author's manifest and note.

No author files were edited. No new candidate disposition or portfolio policy was imposed by this arithmetic review.
