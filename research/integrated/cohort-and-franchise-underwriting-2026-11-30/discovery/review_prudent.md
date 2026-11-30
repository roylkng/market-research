# Independent cross-review: Prudent

**Reviewer:** fresh-franchise discovery agent. **Date:** 30 November 2026.

**Conclusion:** no decision-changing calculation or source-scope error was found in the reviewed model and case. The WAIT decision is supported as a conditional research judgment. The model explicitly credits future network maturation, but does not establish the probability of that outcome. The disclosed database audit-trail issue remains an unresolved purchase-review gate. A clean arithmetic review does not remove it.

The two review requests below were implemented by the author without changing scenario economics or the assumptions hash. No other file in the Prudent directory was edited by this reviewer.

## Review requests resolved

1. **AUM and flow scope.** The model applies a market-return proxy to total MF AUM while its external-flow anchor starts from equity net sales and deducts approximate transferred Indus AUM. The revised narrative now states that this is an equity-dominated, mixed-scope approximation, not a precise organic total-AUM bridge. This preserves the conservative acquisition adjustment without falsely labeling it audited organic flow.
2. **Reverse-calculation robustness.** The author added an upper IRR bracket check and an achieved-target assertion for reverse productivity, including bracket and achieved-IRR metadata. All current solved cases lie inside the bracket and match their target. A boundary can no longer be silently presented as a solution.

## Findings by material risk

| Risk | Independent check | Result and remaining limit |
|---|---|---|
| Acquired books counted as free organic growth | Read the retained FY26 acquisition note and the May call's Indus discussion. The contract reports ₹123.75cr total consideration, ₹87.25cr initially paid and ₹36.50cr conditional after three years. The model deducts approximately ₹2,060cr from trailing equity net sales and pays the full remaining cash amount in generic year two. | Acquisition cost is funded once. No separate terminal customer-folio asset is added. Subtracting the book from net sales is an analytical adjustment because the issuer waterfall does not independently identify the acquisition transfer. |
| Amortization used as economic truth | Read annual-report note 13 and note 48. Existing acquired folio lives were extended from ten to fifteen years and FY26 amortization was ₹3.3948cr lower. Indus folios are also amortized over fifteen years. | The case discloses the estimate change and does not equate amortization life with retention proof. The cash model gives no recurring tax shield for folio amortization. |
| Group payout confused with MF profitability | Read the calculator's starting revenue and commission bridge and the explicit allocation note. All group commission expense is divided by MF revenue to create an equivalent payout proxy. | Starting group arithmetic reconciles. This is not an audited MF payout ratio and cannot isolate insurance or broking contribution. Future product mix and this allocation remain joint assumptions. Working MF revenue share rises from about 83.4% at the anchor to 85.1% in year ten. That modest shift does not eliminate the need for actual product economics. |
| Market appreciation mistaken for franchise adoption | Read the AUM roll-forward and the equity waterfall in the issuer deck. Annual rows separately show net external flow, market movement and book leakage. | Market movements and saving flows are not combined into an unexplained revenue CAGR. The 4%, 6% and 8% market paths are assumptions, not evidence of adviser skill or expected market returns. |
| Cash leases double-counted or omitted | Visually inspected the signed H1 cash-flow statement. ₹5.1877cr principal plus ₹1.5963cr interest are included in the H1 cash-cost bridge and annualized in operating costs. | Full rent-equivalent cash is funded, including future renewal through the cost growth assumption. The ₹40.0862cr lease liability is not deducted again at exit. This is internally consistent. |
| Finance-cost normalization | Read FY26 note 27. The main nonlease finance expense is unwinding of deferred acquisition consideration. | Full future earnout cash is paid, so adding the discount unwind again would double-count the same purchase obligation. The reviewed economic model appropriately uses the cash payment rather than repeating both charges. |
| Cash taxes and maintenance | Read the code's tax calculation and assumption note. It taxes cash operating profit less maintenance capex used as a depreciation proxy. | The 25.4% rate and maintenance/depreciation equivalence are disclosed economic assumptions. No cash-tax benefit is assigned to a book write-up or acquisition amortization. This is not a forecast of a tax return. |
| Client assets appropriated to owners | Visually inspected H1 balance sheet and read annual bank-lien/client-payable notes. All ₹84.3379cr other bank balances are excluded. March client and exchange payables are added back in the operating-capital proxy. Their excess over the excluded bank balances is reserved from eligible cash. | No client AUM is capitalized as a corporate asset. No client-payable growth funds owners in the specified model. September classification remains a mixed-date approximation, not fully reconciled exact restricted cash. |
| Treasury treated as risk-free operating profit | Read the signed investment line, 10% opening haircut and tax/contingency reserves. Treasury earns only the assumed after-tax 3% in cash. | Portfolio income is excluded from operating earnings multiple, and only modeled eligible cash enters terminal value. Portfolio market risk is still an assumption, not removed by a haircut. |
| ESOP scheme capacity confused with issued shares | Independently read the November BSE and NSE listing approvals, the October second-grant filing and annual first-grant note. Listed range 41,406,681–41,407,870 establishes 1,190 new shares. Second grant is 130,845 at ₹3,211. | Current shares 41,407,870 and maximum known remaining options 258,825 reconcile. Scheme capacity 1,650,000 is not used as current dilution. The original annexure inconsistency is correctly subordinated to the listing approvals. |
| Exercise proceeds or future compensation ignored | Checked conditional exercise, strike cash, known option ceiling and separate growing cash-compensation budget. | Exercise cash is credited only with modeled issuance. Future compensation is funded. Equal-year vesting allocation and exercise based on an illustrative valuation remain approximations. |
| Earnout or new regulated business underfunded | Checked the ₹36.5cr cash obligation, ₹6.534cr Prutech reserve, maintenance/growth capex and incremental restricted deposits. | These amounts reduce owner cash. No free future M&A or separate PMS terminal asset is inserted. No PMS/advice fee is automatically stacked on the same regular-plan assets. |
| Governance caveat erased by a clean opinion | Read the annual note 52 language about internally developed MF/insurance software and the audit-trail limitation. | The case accurately distinguishes an unmodified financial opinion from a specific control weakness. It calls for remediation review and makes no fraud finding. The secretarial report does not nullify that separate observation. |
| Regulation treated as settled | Reviewed the case's separation of consultation, expert-committee review and final rules. | Insurance profit haircuts remain hypothetical and disclosed. The scenario does not treat the proposed differential as a final effective cap. This cross-review is not an independent legal opinion. |

## Numerical verification

A read-only independent import and rerun of the calculator matched all forty saved annual rows. Separate checks reconstructed total revenue from the four revenue streams and closing cash directly from operating profit, taxes, both capex categories, working capital, restricted deposits, Prutech reserve, acquisition payment, treasury income, option proceeds and dividends. All eight five/ten-year IRRs reproduce the entry price from cash flows.

The current numerical files reviewed after the robustness changes are:

| File | SHA256 |
|---|---|
| `prudent/assumptions.json` | `de0649882662ddf14c363d2c20595f984c974c6111fe1825184f845f47df5c7d` |
| `prudent/calculator.py` | `a2eac002a0420d9263a852dddc4db9b6c7fbb3ad0ace91fe09d8339f58d12b7a` |
| `prudent/results.json` | `de8462656d6235ea4811632e1d9bdd40997ba8105b743fb121f715f5a9fb384d` |

The independent forty-row rerun preceded the final guard additions. The author reported unchanged economics, and the updated reverse-calculation output and guard code were then inspected. No claim is made that this review is a formal financial audit or independent verification of every captured source.

## Interpretation for the combined research

The most useful comparison with Control Print is the difference in the bottleneck. Prudent must keep enough of the growing adviser/client economics after partner payouts, market exposure and regulation. Control Print must turn engineering and customer adoption into returns while limiting the capital consumed by failed attempts. Both can become much larger businesses while delivering an inadequate shareholder return from a particular entry price.

Prudent's less optimistic path still roughly triples AUM and doubles normalized cash owner earnings over ten years, yet yields only about 4.3% at its assumed 25-times exit. That is not evidence the business lacks promise. It shows the return also depends on retained economics and the value paid for them. The full case preserves this distinction and deserves publication with its stated WAIT and governance gate intact.
