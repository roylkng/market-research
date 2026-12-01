# Independent review of CarTrade economics

Reviewer: Shaily underwriting agent. Date: 2 December 2026 IST. Scope: current CarTrade inputs, calculator, results and README. This is an economic and model-logic review, not an independent audit of the underlying statutory accounts or a new source observation.

## Conclusion

No blocking error found in the principal terminal-value, treasury-surplus, inventory-unit or reverse-entry mechanics. The current-price rejection remains supported under the chosen assumptions. One material funding limitation should be made explicit or sensitized: unexercised subsidiary employee options reduce future value entitlement but are not a committed source of funding for present losses.

## Finding: diluted entitlement should not silently fund losses

The current calculator multiplies new transaction cash, whether positive or negative, by the fully diluted Sobek entitlement of about 92.60%. This is coherent as an economic ownership allocation. It is less secure as a financing assumption when the excluded claims are unexercised employee options. There is no established commitment that those holders will finance their approximately 7.40% share of negative operating cash or inventory investment.

A read-only diagnostic retained the diluted entitlement to positive new-transaction cash but charged the parent 100% of negative new-transaction cash. It changed only this treatment, leaving the initial NCI carveout, all scenarios and terminal methods intact.

| Severe inventory outcome | Current entitlement method | Parent funds all negative new-transaction cash |
|---|---:|---:|
| Financing-failure year | 8 | 8 |
| Gross rescue equity exhausted | ₹300 crore | ₹300 crore |
| Ending cash at failure | ₹39.14 crore | −₹147.58 crore |
| Gap to ₹100 crore operating reserve | ₹60.86 crore | ₹247.58 crore |

The main failure conclusion survives and becomes more severe. This does not invalidate the main current-price disposition. It does mean the published reserve gap should not be mistaken for a legal subsidiary-level cash funding schedule. The observation was sent to the CarTrade agent and parent for inclusion as an explicit sensitivity or limitation. If a sensitivity is added, this review's baseline comparison remains a record of the pre-response model.

## Terminal and inventory checks

The terminal method uses normalized next-year owner cash after taxes, cash compensation, full lease cash, capex, working-capital changes, transaction inventory and reserve growth. It excludes yield on surplus cash before adding surplus cash to equity value. Ordinary rescue debt is subtracted once. Full lease cash is not combined with an additional deduction for the entire lease liability. The preserved common entry multiple of about 74.69 is an analytical forward owner-cash multiple, not a reported P/E, and the README identifies that distinction.

Normalized and continuing-growth cash do not diverge materially in the working and success paths. Working normalized cash is ₹321.74 crore at year five and ₹528.01 crore at year ten, versus continued-growth cash of ₹327.70 crore and ₹535.55 crore. Success normalized cash is ₹507.01 crore and ₹1,050.13 crore, versus ₹532.02 crore and ₹1,079.33 crore. This result follows from the model's asset-light cost assumptions. It does not demonstrate that real growth has no capital needs.

The illustrative 20,000 vehicles at ₹600,000 each correctly create ₹1,200 crore GMV. Increasing retained fees from 1.5% to 3% at 45% contribution and 26% tax creates ₹5.994 crore incremental after-tax contribution. Funding half of 95% of vehicle cost for 60 days uses ₹93.699 crore inventory, for approximately 6.40% incremental return before losses. A 0.25% GMV loss reduces this to about 4.03%. The stated roughly 32-day limit for a 12% incremental return is arithmetically consistent. None of these input terms is represented as an executed contract.

## Important disclosed limitations retained

The full NCI book-value cash carveout is conservative but is not measured minority cash. September treasury location and liability composition are incompletely reconciled. Existing options plus recurring compensation can overlap in early periods. The model provides relevant treasury and compensation sensitivities and does not let those uncertainties explain away the valuation problem.

The severe case assumes funding at year end and interest on new debt beginning next year. This is favorable to the borrower and explicitly identified. No liquidation recoveries are invented after financing failure. A passing annual ledger or this review is not forecast validation, contract verification or a finding of investment alpha.

## Resolution: corrected main funding model independently checked

The parent requested correction in the main ledger. The CarTrade author preserved the exact prior input, calculator, results and annual CSV under `cartrade/superseded-draft/`, with a preservation manifest. The main model now funds 100% of every negative segment and transaction cash flow at the parent, while retaining the disclosed diluted entitlement to positive cash. This is a conservative parent-backstop scenario, not a statement that a legal guarantee exists. No minority or employee funding commitment is assumed.

The extension to segment losses matters. The severe case also has negative remarketing cash. With both segment and transaction funding corrected, debt first draws in year six. The model exhausts ₹200 crore debt and ₹300 crore equity in year seven, ending with ₹88.738797 crore against the ₹100 crore required reserve. The first unfunded reserve gap is ₹11.261203 crore in year seven. The ledger stops there. Five-year severe return becomes −55.710787%, and the ten-year return remains undefined.

The earlier transaction-only diagnostic above retained the original reserve-breach stopping criterion. It reached exactly ₹100 crore cash in year seven after ₹299.626746 crore of equity and failed in year eight. Its later failure date resulted from retaining the original prorated remarketing cash, not from allowing an earlier reserve breach. The two scopes are intentionally distinguished.

The reviewer read the corrected code and independently reproduced all four current scenario result objects under Python 3.12.14. Working returns are −4.534003% and 3.344193%, success returns are 3.309065% and 9.988376%, and adverse returns are −17.486536% and −5.794057%. Current-price disposition remains unchanged. Reviewed calculator SHA256: `920cd3cd442d5e749ab9da034bff5ae209ac4d78d9686692ed66f059d8cf220c`.

The analogous issue does not apply to the Shaily model, which funds the full consolidated cash requirement before allocating distributions and terminal value across diluted shares.
