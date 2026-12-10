# Independent review: Sharda, Stylam and Shivalik

**Review date: 10 December 2026. Outcome: PASS within the bounded discovery scope, after two source wording corrections and a CFO timing qualification.**

The independent review supports the historical cash bridges, current ownership and price denominators, and conditional reverse economics. It does not turn any company into a funded purchase case. The unresolved Sharda treasury reconciliation and program funding, Stylam cash classification, and Shivalik inventory conversion remain economically material.

## Scope and independence

The reviewer read primary source text and inspected financial-page images, then wrote a separate Python implementation using 50-digit Decimal arithmetic. The author calculators were neither read nor imported. Author code bytes were hashed only to check execution receipts. The reconstruction covers all 18 author v002 cases and 140 annual rows. It also compares the 14 cases and 110 annual rows preserved in author v001.

The review reproduced 1,942 numeric fields across the two author variants. Maximum absolute difference was approximately 1.383 × 10^-11, below the declared 10^-8 tolerance. All 27 newly captured original files matched their acquisition hashes and byte counts. The prior official NSE archive was independently rehashed and reparsed for the three exact security rows. This is custody verification for 28 originals, not a claim that every page of every source received full semantic review.

The completed independent execution is [discovery-arithmetic/v002](discovery-arithmetic/v002/run-receipt.json). Its [inputs](discovery-arithmetic/v002/inputs.json), [independent code](discovery-arithmetic/v002/reconstruct.py), [results](discovery-arithmetic/v002/results.json), [annual ledger](discovery-arithmetic/v002/annual-ledger.csv), [author comparisons](discovery-arithmetic/v002/author-comparisons.json), [author execution pins](discovery-arithmetic/v002/author-pins.json), [source hash checks](discovery-arithmetic/v002/source-hash-verification.json) and [exact market rows](discovery-arithmetic/v002/market-rows.json) are preserved.

No calibrated probability, realized investment result, new allocation or independent investment validation unit is created. Independent investment validation units remain **zero**.

## Source corrections made before final review

| Draft issue | Independent source observation | Resolution |
|---|---|---|
| Stylam partner named Haripur Paper Industries | The 19 November letter and annexure identify **M/s Haripur Kraft Co., a partnership firm** | Corrected in the company note and correction record |
| HEDA MHP described as metallic hybrid processes | The 7 December issuer release defines **Medium Hardening Process** | Corrected in the Sharda note and correction record |
| Shivalik CFO timing attributed only to the November call | The 4 November call expected joining **by the end of December 2026**. The same-day board outcome expected assumption of office **from January 2027** | Both primary statements retained, with expected joining and taking office kept separate from completed succession |

These corrections affect source fidelity and, for Haripur, target identity. The review initially checked only the CFO transcript wording and asked to replace January. The subsequent board-outcome read established that January was also supported. The final treatment preserves both statements instead of presenting a later interpretation as a verified change. No author numerical input or executed result changes. The reviewer re-read the corrected notes and machine-readable decisions before pinning them. The source correction record is in [source-notes.md](../discovery/source-notes.md).

## Sharda financial bridges

The review used the consolidated columns of the 12 November H1 results, physical PDF pages 11–13, and the FY26 consolidated annual cash flow, physical page 210, printed page 208. Values below are ₹ crore.

| Period | Selected cash after gross capex, lease principal and finance cash | Working-capital cash release | Selected cash excluding that movement |
|---|---:|---:|---:|
| FY26 | 264.5756 | 56.3840 | 208.1916 |
| H1 FY26 | 94.4224 | −2.5757 | 96.9981 |
| H1 FY27 | 199.9529 | 92.5247 | 107.4282 |
| Trailing to September 2026 | **370.1061** | **151.4844** | **218.6217** |

The cash definition and rolling-period algebra reproduce exactly in Decimal. The ₹150.4975 crore H1 trade-payables inflow is real reported cash support, but its persistence is unproven. Removing all working-capital movements does not normalize maintenance investment, cash tax, launch working capital or the cash rights of joint ventures. Therefore ₹218.6217 crore remains a historical diagnostic, not a certified sustainable cash base.

The first independent attempt used a strict identity between printed operating cash and displayed pre-tax cash less tax. It stopped on a source rounding boundary. H1 FY26 displays ₹197.6394 crore less ₹52.6383 crore, which gives ₹145.0011 crore, while printed consolidated CFO is ₹145.0010 crore. The ₹0.0001 crore difference is ₹1,000. Author arithmetic consistently starts with printed CFO. The corrected review follows that convention and records the source difference separately.

The failed attempt is preserved as [v001](discovery-arithmetic/v001/run-receipt.json), including inputs, code, failure result, traceback and a zero-row ledger. It is not overwritten or presented as a successful review. v002 changes this rounding boundary only and does not add an economic sensitivity.

### Treasury and lease boundaries

The September selected financial assets reproduce as ₹114.7432 crore cash and equivalents plus ₹968.3938 crore current investments plus ₹230.0076 crore other noncurrent investments, totaling **₹1,313.1446 crore**. The calculation excludes other bank balances and joint venture or associate investments. This sum is not proof of immediately distributable excess cash.

The FY26 investment note shows ₹846.0219 crore of quoted investments measured at FVTPL. The fair-value hierarchy shows ₹646.0219 crore of mutual funds. The **₹200 crore disclosure difference** is present in the original report, physical pages 231–232 and 256. It is not resolved by OCR, the later September balance sheet or a mechanical subtraction. The author correctly leaves it unresolved without alleging misconduct or imposing an unsupported restatement.

Current and noncurrent leases sum to **₹59.1118 crore**. The reverse cash definition includes full future lease cash. Consequently it does not also deduct the same lease obligation from terminal equity value. This is a post-lease equity-cash convention. It should not be described as an ordinary pre-lease enterprise-value comparison.

The analytical ratio of equity value less the selected gross financial assets to historical cash excluding working-capital movements is **24.02849×**. Its mixed accounting and cash inputs prevent treating it as a verified fair-value multiple.

### Revenue, awards and HEDA

The 13 November call, filed 20 November, explicitly says value-added sales grew **27% in Q2 and 18% in H1**. The author now uses the right period. Annual major-customer disclosures support ₹2,823.3478 crore from three customers, or **83.1186%** of FY26 revenue. Concentration remains a bargaining-power and program-risk question.

The 7 December HEDA release supports an executed technology relationship and an expanded capability set. It supplies no quantified customer award, royalty schedule, program revenue, capex requirement or return. The author assigns no extra operating cash or valuation premium to it. Previously announced lifetime program values are not treated as annual revenue or unconditional customer cash.

## Independent reverse-PV reconstruction

The review solves a linear present-value equation independently. With fully funded owner cash `C_t = F0 × (1 + g)^t`, payout fraction `p`, horizon `H`, terminal multiple `M`, terminal treasury `T`, entry cost `c_e`, exit cost `c_x` and required return `r`:

\[
P_0N(1+c_e)=\sum_{t=1}^{H}\frac{pC_t}{(1+r)^t}
+\frac{[MC_H+T+(1-p)\sum_{t=1}^{H}C_t](1-c_x)}{(1+r)^H}.
\]

All equation terms use the same currency scale. F0 is the unknown starting cash base. Year-one cash grows once from F0. Each terminal year includes its annual payout and the net sale. Retained cash earns no interest, is not spent, and enters the sale once. Already distributed cash is not added to terminal treasury.

Selected ten-year cases use 10% required return, 10% cash growth, 0.5% entry and exit costs, and ₹1,000 crore terminal treasury. These are analyst sensitivities.

| Terminal operating-cash multiple | Annual payout | Required F0, ₹ crore | Required year-one cash, ₹ crore |
|---|---:|---:|---:|
| 16× | 100% | 239.7959 | 263.7755 |
| 16× | 50% | 255.9654 | 281.5619 |
| 20× | 100% | 207.8766 | 228.6642 |
| 20× | 50% | 219.9198 | 241.9118 |

The ₹1,000 crore treasury credit is received at the horizon and discounted. It is not a free initial distribution. Both existing treasury and retained cash can receive terminal credit only if that same cash has not financed the assumed growth. The corrected author case and execution note state this boundary explicitly. A future funded case must trace actual investment and reduce retained terminal assets when cash is spent.

There is no demonstrated funding bridge from the historical ₹218.6217 crore diagnostic to the growing owner-cash path. Neither a 16× or 20× terminal multiple nor a full treasury credit supplies that missing evidence. Additional equity would also require a new ownership bridge. These conditions support reverse requirements, not expected returns or actionable entry prices.

## Stylam source and cash classifications

The original H1 consolidated balance and cash-flow images, physical pages 10–11, support the author inputs. The reported CFO is **₹26.6709 crore**, despite one text-extraction error. After ₹90.5109 crore capex and ₹1.4590 crore interest, selected cash is **negative ₹65.2990 crore**.

Current borrowings rose from ₹29.0890 crore to ₹44.2742 crore, a **₹15.1852 crore** increase. Other current financial liabilities fell by **₹3.3677 crore**. Their sum is exactly **₹11.8175 crore**, equal to the operating cash-flow line labeled other current financial liabilities. The financing section has no separate borrowing inflow.

This is a precise classification question, not proof of fraud and not an issuer-approved correction. Balance-sheet changes can include noncash effects. If the borrowing increase belongs in financing, conditional CFO is **₹11.4857 crore** and selected cash is **negative ₹80.4842 crore**. The author preserves both reported and conditional numbers and asks for the borrowing movement reconciliation.

Aica's 18 June primary completion disclosure supports 40% ownership and majority board nomination rights after the 17 June transaction. Seller/open-offer consideration does not finance Stylam's plant. The Haripur filing proposes a ₹22.44 crore maximum capital contribution for a 51% economic interest but expressly states joint control and conditional completion. Sole control and immediate full consolidation are not assumed.

The unsplit 16,948,060 shares and ₹3,269.50 official close match. The proposed one-for-five subdivision was still in the voting period on 10 December. No post-split denominator is combined with the pre-split price.

## Shivalik source and cash classifications

The consolidated original cash flow supports CFO **₹11.9036 crore**, inventory absorption **₹81.5366 crore**, capex **₹28.6990 crore**, lease principal **₹1.4344 crore** and interest **₹3.3406 crore**. The selected residual is **negative ₹21.5704 crore**. Deposit release and borrowing receipts are not operating customer cash.

The independently extracted 4 November transcript supports management's attribution of current improvement mainly to core components. PCBA and cell-connection assemblies were still a minor contribution, with one mass-production program and other advanced-stage programs. The transcript describes the new assembly vertical as part of the parent. It does not establish a new H1 consolidation-perimeter change. Management's constant-commodity growth estimate and future program expectations remain issuer assertions.

The 4 November board outcome also supports Sumer Ghumman's interim CFO responsibilities, the selected candidate's expected assumption of office from January 2027, and Aarti Sahni's departure effective 7 December. The call's end-December joining expectation can be compatible with taking office in January, but completion was not established as of this review. The 7 and 8 December filings support the new company secretary appointment and updated disclosure contact, not a financial restatement.

The 57,604,200-share denominator is supported by the EGM notice and matches the ₹1,258.90 official close before the proposed two-for-one bonus. The 16 December meeting was still pending. A threefold post-bonus denominator is not applied to the old price, and no financing or intrinsic-value benefit is attributed to the bonus.

## Review disposition and remaining gates

| Case | What passes | What remains blocked |
|---|---|---|
| Sharda | Current security, historical cash algebra, treasury and lease arithmetic, conditional reverse-PV mechanics | Full funding of growth, treasury availability and note reconciliation, sustainable customer terms, justified terminal value |
| Stylam | Dated ownership/control terms, current denominator, reported and conditional cash bridge | Certified cash classification, remaining plant and integration funding, realized ramp economics |
| Shivalik | Dated denominator, reported cash residual, core-versus-new-program distinction | Inventory conversion, qualification-to-cash economics, fully funded program expansion |

The research-priority choice to deepen Sharda is defensible within this three-company comparison. It is not a market-wide ranking, calibrated selection advantage or purchase authorization. A passing independent reconstruction narrows the error risk in the recorded evidence and mathematics. It does not resolve the economic unknowns above.

Final reviewed narrative files and manifest are pinned in [final-review-pins.json](discovery-arithmetic/final-review-pins.json). Primary source IDs, dates, original paths, URLs and capture limitations remain in the author's [source manifest](../discovery/source-manifest.json) and [source notes](../discovery/source-notes.md).
