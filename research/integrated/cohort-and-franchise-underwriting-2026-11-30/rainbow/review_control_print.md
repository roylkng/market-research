# Independent review of Control Print v 1.2

Reviewer: Rainbow case lane. Date: 30 November 2026.

**Disposition: PASS FOR CONDITIONAL RESEARCH PUBLICATION, with the material limitations below preserved. No arithmetic blocker found. This is not clearance for a purchase or a claim that the downside is bounded.**

## Exact artifact and checks

Reviewed `discovery/control_print/calculate.py`, `assumptions.json`, `README.md`, `results.json`, the source index and selected original financial extractions. The v 1.2 results SHA256 is `fb854398205200c4bada10133390fd8853c14e7f0bc2b332c7a666fce17f2644`.

The calculator and inputs were copied into the reviewer's own directory and run with Python 3.12.14. The reproduced `results.json` was byte-identical. The author's files were not modified. Separate calculations checked all 40 annual cash, financial-debt and share-count identities and all eight horizon investor cash-flow present-value residuals. These passed.

Independent inspection of the signed H1 FY27 extraction, actual PDF pages 2 and 3, verified the operating bridge. For example, consolidated LTM revenue is `(48,195.58 +25,978.68 −22,324.60)/100 =518.4966 crore`. Operating EBIT removes other income and separately reported FX while adding finance expense to pre-exceptional PBT. The resulting standalone and group LTM EBIT are 95.4280 and 68.9081 crore. Their difference is negative 26.5199 crore. It is correctly described as subsidiaries plus consolidation effects, not an audited overseas segment or all V-Shapes.

Verified modeled five/ten-year IRRs are 12.9072%/11.8967% for working, negative 6.2714%/positive 0.2257% for bounded failure,25.1847%/20.1028% for success, and negative 31.0246%/negative 17.8229% for continued capital support failure. The README rounds these consistently.

## Findings

| Area | Review conclusion | Material implication |
|---|---|---|
| Core versus consolidated | The bridge is arithmetically consistent with the signed H1 source. Treasury income, FX and exceptional/deferred-tax gains are not presented as recurring operating profit | The attractive core valuation is meaningful, but the subsidiary difference remains a modeling sleeve rather than a clean operating segment |
| Rental-printer replacement | Replacement capex at 3.5% of core sales plus 25% of incremental sales is explicitly funded. The narrative separately reports actual rental-machine gross additions, depreciation and disposals | No costless installed-base annuity is claimed. The ratio remains an assumption because active units, gross/net additions, rental ages and replacement cohorts are not disclosed. The 4.5% replacement sensitivity is useful and does not close that evidence gap |
| Rent | v 1.2 uses annual cash principal 2.0355 plus lease interest 0.6797, totaling 2.7152 crore. It removes ROU depreciation from operating EBIT and charges cash rent. The lease liability is not deducted again at exit | The earlier rent understatement is corrected. The annual source anchor and revenue-based scaling remain approximations to future lease cash |
| Cash awards and treasury shares | Forward cash awards are charged in full after tax, with no tax shield. The terminal pretax economic EBIT charge is grossed up to match that after-tax cost. Full issued shares are used, without fictitious treasury buyback accretion | No arithmetic double tax benefit was found. The 1% award reserve is an additional assumption rather than a disclosed existing expense or grant forecast |
| Minority economics |85% owner capture is applied to positive additional-business earnings and positive free cash, while the parent funds losses and all group working-capital growth. Actual subsidiary holdings vary | This is transparent and generally cautious on downside funding. It is not a verified current owner-profit allocation. The 50.49% and 100% sensitivities should remain beside the recommendation |
| Funding | Debt, equity proceeds, fees and new shares reconcile. Working and bounded failure require no borrowing in this annual model. Success reaches a peak debt balance of about 4.77 crore. Support failure reaches 100 crore debt and raises 143.42 crore gross equity | These are financing assumptions, not sanctioned facilities. The support-failure code has no cumulative equity-access cap and keeps raising at half the initial price. It therefore remains a funded stress, not a hard insolvency or maximum-loss path |
| Terminal ongoing losses | Support failure deducts three more years of incremental cash drain at exit, and the README explicitly says this is finite and not a liquidation floor | If support continues longer, funding is unavailable, or the core weakens more, loss can exceed the stated stress. This limitation is central to the conditional decision and must not disappear in an executive summary |
| Source and claim scope | The README clearly distinguishes issuer installation claims, competitor marketing, unproven pilots, patents and actual economics. It retains the cash-flow date-label and gratuity-note inconsistencies | Publication should not upgrade these source statements into verified recurring revenue, customer retention, patent exclusivity or complete governance clearance |

## Remaining decision boundary

The most important unresolved item is the willingness and ability to limit further project support. The bounded failure case assumes a stop decision that management has not established in the reviewed public record. The continued-support case improves the analysis but still assumes access to fresh equity at a specified price and values the core as a going concern after a finite loss reserve.

That is acceptable for the current **conditional research candidate** classification because the narrative makes the financing and stop-rule limits explicit. It is insufficient to treat the bounded failure return as a portfolio downside floor or the current case as fully action-cleared. A financing-unavailable case, or a disclosed funding envelope tied to actual adoption milestones, would strengthen the next underwriting revision. This reviewer did not add or modify scenarios in the author's lane.

The replacement and minority sensitivities also matter because working returns are close to a selected 12% example. The 12% figure is not a universal required return. The case should retain its range of entry values and unchanged-starting-multiple return rather than elevate one threshold into an objective verdict.

## Scope limits of this review

This review verifies the exact calculator, selected primary financial inputs and internal narrative consistency. It does not independently examine every annual-report page, recreate an asset-level printer replacement ledger, verify customer contracts, adjudicate patents or litigation, obtain subsidiary cash-flow accounts, or perform a complete current governance-event search. The retained-source index and the author's own dated limits remain controlling for those claims.
