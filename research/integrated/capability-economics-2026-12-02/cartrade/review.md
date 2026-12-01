# Review record

Assessment: 2 December 2026 IST.

## Checks completed

- Ran calculate.py under Python 3.12.14 using only the standard library. The four forward paths and all disclosed sensitivities execute from inputs.json.
- Verified the original official NSE archive hash and selected the CARTRADE EQ row by ticker, ISIN and 1 December trading date. Used ClsPric rather than LastPric or settlement price.
- Rehashed all retained originals used by this lane. Retained the failed old India Code request as a failure and the successful migrated official capture as separate evidence.
- Visually checked H1 consolidated P&L, BS and CF, subsidiary ownership, parent and subsidiary option tables and Sobek issued shares. Other source-note limitations are explicit.
- Reconciled the segment operating-result bridge so treasury is not embedded in forecast operating margins.
- Applied full lease cash throughout. Did not also subtract lease liabilities from terminal equity.
- Kept the prefunded opening other financial liabilities and employee provisions outside modeled NWC.
- Applied subsidiary minority and option ownership to future cash. Exposed the conservative initial NCI book reserve with full-reported-treasury and no-NCI diagnostic alternatives.
- Included taxes, compensation replacement, capex, core NWC, transaction receivables, inventory and reserve growth before owner value.
- Excluded surplus-cash yield from terminal operating cash, then added surplus once. Required cash earns only the stated reserve yield above the non-interest-bearing floor.
- Limited new debt to ₹200cr and rescue equity to ₹300cr. Year 7 reserve failure in the severe branch stops the ledger and prevents a spurious 10-year going-concern IRR.
- Recorded the borrower-favorable period-end financing convention. No financing availability is represented as committed.
- Showed the working return at both 25x and the preserved 74.98x analytical entry multiple so valuation normalization is not misattributed to weak business execution.

## Independent root review and resulting changes

The root reviewer challenged the original overly narrow treasury basis and possible overlap among other financial liabilities, subsidiary cash and NCI. The main model now begins from the reported ₹1,401cr treasury with an explicit ₹50cr realization cushion and retains separate narrow-cash, full-headline and zero-NCI diagnostic sensitivities. The model does not treat all other financial assets as either liquid or worthless.

The reviewer requested a clear reconciliation of segment result to pre-tax profit, because adding treasury yield on top of a treasury-inclusive margin would double count income. The statutory bridge establishes separate other income, and the narrative now displays that bridge.

The reviewer also requested that the full H1 capex not be called recurring maintenance, that lease debt not be deducted twice, that the current-multiple sensitivity be prominent, and that future dividend timing not be treated as legal clearance. These distinctions are reflected in the final case. At that stage, no remaining numerical blocker was identified in the root model review. The subsequent independent review found the funding-scope error recorded below.

## Explicit remaining limits

The terminal multiple is a convention. The parent initial-cash bridge includes conservative book-equity and liability reserves, not a measured legal distribution balance. Subgroup options after March 2026 and the parent 40,000-option annual-to-September roll-forward gap remain unresolved. Future replacement compensation can overlap residual vesting claims. The capex split does not establish the amount spent on property or yards versus maintenance. Inventory financing and retained fees are scenarios because the executed agreement is not available. The severe branch does not estimate inventory liquidation recovery. No scenario probabilities, personal taxes or portfolio allocation have been assigned.

These limits do not prevent the dated valuation judgment. They identify what would need to improve before the stock is advanced as a purchase candidate.

## Independent subsidiary-loss funding correction

The Shaily researcher identified that applying Sobek's option-diluted entitlement to negative transaction cash implicitly treated employee options as funding commitments. The root required correction in the main model. The exact prior inputs.json, calculate.py, results.json and annual.csv bytes were preserved in superseded-draft with hashes before changes.

The corrected main ledger makes the parent fund 100% of every negative segment or transaction cash flow. Positive subsidiary cash uses diluted entitlement. The inspection also identified negative remarketing cash in severe years 1 and 3 through 7, so the correction was applied there too. No minority funding commitment is assumed. This conservative backstop is a scenario, not a legal guarantee claim.

The final working returns are −4.534003% over five years and +3.344193% over ten. The analytical opening multiple is 74.984044x and preserving it gives 15.258642% and 13.202072%. The severe path first breaches its assumed ₹100cr reserve in year 7, after exhausting ₹200cr new debt and ₹300cr equity. Ending cash is ₹88.738797cr and the reserve shortfall is ₹11.261203cr. This is not a legal insolvency conclusion.

The independent reviewer reproduced the final scenarios under Python 3.12.14 and confirmed the corrected code and figures. The preserved original owner-allocation draft failed its assumed reserve in year 8. The final full-parent-loss-funding model fails that same reserve criterion in year 7. The original draft remains a superseded calculation, not an investment outcome. No intermediate diagnostic is a new central case.

Final reproducibility check: Python 3.12.14 rerun produced byte-identical results.json and annual.csv. The 40 annual rows reconciled opening cash plus operating cash, treasury yield and financing, less interest, repayments and distributions, to ending cash within floating-point tolerance. This verifies accounting consistency and reproducibility, not forecast accuracy.
