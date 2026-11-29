# Independent review: Gandhi, MPS, Roto and Mayur

**Review date: 29 November 2026. Final scope: four completed cases.** This review concerns Gandhi Special Tubes, MPS, Roto Pumps and Mayur Uniquoters in this folder. It checks source interpretation, ownership, cash funding, terminal value and consistency between the calculators, stored outputs and investment notes.

**Conclusion:** No remaining material arithmetic or cash double-counting defect was identified within the scope below. The stated WATCH, WAIT and current-price PASS decisions are consistent with their funded scenarios. Several investment and source-quality uncertainties remain material. Successful reproduction of a model does not validate its economic assumptions.

## Decision consistency

Prices are the official NSE EQ closing prices on 27 November 2026. Returns are nominal, before investor taxes and costs, and come from unweighted scenarios. They are not expected returns or calibrated probabilities.

| Case | Price | Central/base five-year IRR | Central/base ten-year IRR | Reviewed disposition | Main constraint |
|---|---:|---:|---:|---|---|
| [Gandhi](gandhi.md) | ₹889.75 | 6.7822% | 8.3628% | WATCH_PRICE_AND_CYCLE | Sustainable manufacturing margins, surplus realization and a modest scenario increment over sovereign yields |
| [MPS](mps.md) | ₹2,097.50 | 5.6733% | 7.1717% | WAIT | Acquisition returns, cash conversion and terminal economics do not support the present price under the base assumptions |
| [Roto](roto.md) | ₹69.98 | −7.2369% | 1.5492% | CURRENT-PRICE PASS, with a separate unresolved evidence gate | Growth consumes cash and requires conditional funding, while overseas assurance and fraud closure remain incomplete |
| [Mayur](mayur.md) | ₹647.40 | 3.5031% | 6.7587% | WAIT_PRICE_FIRE_AND_CAPITAL_ALLOCATION | Funded expansion, operating cash and terminal value constrain the price, with fire and executive-transition questions still unresolved |

The contemporary near-ten-year CCIL indicative yield converts to approximately 7.4130% annually effective under the stated semiannual convention. Gandhi's ten-year central scenario exceeds it by approximately 0.9497 percentage points. MPS's is approximately 0.2413 points below it. These are arithmetic comparisons between a modelled equity outcome and a bond yield convention. They do not measure a guaranteed or expected equity risk premium. See [opportunity-cost context](opportunity_cost.md).

## What was actually reviewed

The reviewer read all four calculators and final investment notes, checked the material source-to-model bridges listed below and independently examined selected original disclosures. Critical Gandhi H1/PPE, MPS cash-flow/balance-sheet, Roto balance-sheet and Mayur H1/PU/voting tables were rendered and visually inspected. This was a targeted financial and economic review, not an independent re-underwriting of every customer, industry, management or historical acquisition claim.

Each existing calculator was run for the final reproduction check. Gandhi's entire calculator output, MPS's and Mayur's `model` objects, and Roto's `model_results` object matched the corresponding stored JSON exactly after ordinary JSON normalization. This comparison covers all calculator-produced scenarios, entry values, reverse calculations and sensitivities. It does not by itself verify manually authored source facts elsewhere in the JSON files. No additional testing framework or optional general tests were introduced.

The reviewer also authored the earlier eight-name [discovery screen](discovery.md). That screen is not described as independently audited here. Mayur's subsequent full case was independently prepared by another case author and is included in this completed review. Its customer and competitor supplement was prepared by a third researcher. The present review checks how that supplement is qualified and used, without claiming to have independently recaptured every external source.

## Gandhi: findings and remaining limits

The signed H1 statements support the corrected financial values used in the case. H1 operating cash of ₹60.5759 crore includes a ₹20.8841 crore inventory release and approximately ₹18.2232 crore net working-capital release. Treating this cash conversion as a permanent run rate would be optimistic. The model instead funds explicit working-capital and maintenance requirements.

The final review also reproduced the newly added 36%-of-sales working-capital stress. It produces five-year and ten-year returns of **6.1565% and 8.0526%**, respectively, compared with the unchanged central path. The note contrasts the March balance-sheet ratio of 36.34% with September's 24.42%, without presenting either snapshot or their average as a proven steady requirement. The newly captured September shareholding filing is a dated ownership and encumbrance observation, not continuous monitoring.

The September buyback reduced exact issued shares from 12,152,000 to **11,283,900**. Its cash cost is already reflected in September balances. Neither the buyback nor required operating cash is subtracted twice. The ₹137.78419 crore central opening surplus excludes the full other-bank balance and deducts all other financial liabilities. This conservatively permits overlap of up to ₹1.5741 crore because the precise unpaid-dividend and pledged-deposit split is not disclosed.

Treasury income is earned only on credited surplus. The terminal operating stream excludes that treasury income, and remaining surplus is added once. Required cash, working capital and PPE are not added again at exit. All explicit growth is funded within the model. The final note correctly states that surplus represents **38.79%** of central ten-year terminal equity value. The zero-revenue-growth sensitivity is now explicitly limited to the forecast period, with its separate terminal-growth assumption retained.

The annual PPE table has a real, unexplained presentation inconsistency. Physical page 75 shows vehicle gross carrying value of ₹47.23 lakh, accumulated depreciation of **negative ₹37.79 lakh**, and net carrying value of ₹85.02 lakh. A negative accumulated amount also appears at the opening FY25 date. Visual inspection confirmed the printed figures. The disclosure does not establish replacement values, so this is not described as a measured ₹0.38 crore misstatement or evidence of fraud. The model uses an explicit maintenance envelope and does not separately capitalize reported net PPE. No mechanical valuation correction follows, but the issue remains unresolved.

The reported audit-trail limitations, concentration and liquidity risks, sustainable margin assumptions, treasury realization and allocation quality remain relevant. Arithmetic reproduction does not clear them.

## MPS: findings and remaining limits

Visual inspection of the complete issuer annual report confirms FY26 consolidated operating cash of **₹196.7953 crore**, not the ₹106.7953 crore figure previously transcribed into research. This is a research correction, not an issuer restatement. The historical bridge distinguishes cash before acquisitions from cash after acquisitions and deferred consideration. September cash already reflects the repayment of ₹40.25 crore borrowing, so no second repayment is charged.

The model starts with **17,148,903 claims**, comprising 17,105,816 issued shares plus 43,087 outstanding options, and separately models future dilution. Issued trust-held shares remain included and exercise proceeds receive no credit. The memo now describes this as a conservative claim-count convention, not an exact external diluted-EPS denominator.

The proposed ADI amalgamation issues and cancels the same 11,690,615 MPS shares. The model correctly assumes no net share change and credits no additional asset or cash value for the cancelled MPS investment. Scheme I and completion conditions remain explicit. The latest reviewed results still described the transaction as pending.

The opening ₹48.14 crore credited surplus follows the ₹80 crore operating reserve and ₹25 crore legacy allowance. The latter is an analyst reserve, not a fully reconciled current liability total. All acquisitions are funded from modelled cash. Both initial acquired cash yields and subsequent acquired cash growth are now explicitly net of all cohort reinvestment, taxes, working capital, liquidity, leases and ownership claims. Retained cash earns no additional return and is credited once at exit.

Q2 segment earnings reconcile to consolidated earnings only after the unallocated cost, which the model includes. An additional review by the Roto case author independently confirmed this reconciliation. The H1-mix and acquisition-adjusted TTM diagnostics reduce base ten-year returns to approximately 7.02% and 6.78%, respectively, without changing WAIT.

Acquisition cash yields remain assumptions rather than verified acquisition IRRs. Approximately ₹122.97 crore FY26 customer advances and contract liabilities support cash conversion but create renewal and runoff risk. The reserve does not guarantee that every adverse runoff is covered. Legacy settlement amounts, control limitations and the heavy terminal-value contribution remain unresolved economic constraints.

## Roto: findings and remaining limits

The reviewed statements support opening cash of ₹20.6674 crore, bank debt of ₹22.2487 crore and lease liabilities of ₹16.3251 crore. Other-bank balances are excluded. Forecast full lease cash payments, including the ₹9.6 crore first-year floor, fund the lease obligations. They are not also deducted as terminal lease debt. Terminal bank debt is deducted, and only cash above the operating requirement is credited.

The model explicitly funds maintenance, growth capex, trade working capital, nontrade timing and minimum liquidity. Its small base funding gap requires **₹1.42545 crore gross hypothetical equity**, producing approximately **0.1439% dilution** for a nonparticipating original holder. This is a conditional financing assumption, not an announced issue or a discovered present company shortfall. Parent-to-subsidiary lending creates no new consolidated cash.

The ₹11.1 crore first-year ancillary allowance is now accurately described as a conservative budget for uncertain net nontrade operating and tax timing. It does not imply that measured opening nontrade assets or liabilities are zero. Known current tax and financial liabilities coexist with unclassified credits and other current assets. Their exact net settlement timing remains a limitation. The separate extra-cash sensitivity is therefore relevant.

The FY26 cash-flow lease amount of ₹4.0289 crore differs from the lease-note amount of ₹4.6244 crore. The H1 ₹5.1053 crore goodwill/NCI-related cash adjustment remains incompletely classified and is already reflected in opening cash. Neither is silently recast as clean recurring owner cash. The ₹3.5805 crore dividend was paid in H1 and is not deducted again after September. Current group ownership supports no continuing NCI charge under the stated perimeter.

The original fraud disclosure describes an estimated ₹6 crore overseas subsidiary fraud and contemplated settlement and forensic work. Closure and recoveries remain unverified. Selected overseas financial information was not audited by the subsidiaries' independent auditors, despite the consolidated unmodified opinion. These are distinct assurance limits. A cheaper price alone does not resolve them.

## Mayur: findings and remaining limits

The model and final memo reproduce the original cash bridge: FY26 operating cash of ₹133.1527 crore, H1 FY27 operating cash of ₹98.0071 crore and selected TTM cash after reported capex and cash interest of ₹128.5119 crore. The model uses TTM revenue and excludes all other income from its business margin. It does not simply annualize H1 cash or manufacture a quantified labour-provision addback. This treatment is conservative because other income includes operating foreign-exchange effects and grants as well as portfolio returns.

Exact issued shares are **43,452,600**. Existing operating subsidiaries are wholly owned. The ₹0.9837 crore bank borrowing is reserved for repayment at entry. Short lease expense remains in EBITDA, and the additional ₹0.1583 crore annual long-land-lease cash is supported by the maturity disclosure. The lease balance is not deducted again from equity.

The financial pool of ₹430.7501 crore becomes ₹386.279595 crore after the assumed portfolio haircuts. Operating liquidity, legacy claims, bank debt and the ₹1.914 crore post-September solar commitment reduce opening credited surplus to **₹258.381895 crore**. All other-bank balances and unseparated September deposits are excluded. The memo correctly treats the ₹25 crore legacy reserve as an allowance rather than proof every liability is settled. Crediting another ₹100 crore of deposits, if verified, raises the ten-year scenario only to **7.0672%**. September cash already reflects the H1 dividend, and receives no unpublished October–November profit credit.

Growth is funded before dividends. The base pays a ₹50 crore forward expansion allowance, an additional ₹250 crore project, ₹20 crore PU reconfiguration and ₹25 crore fire cash, alongside recurring maintenance and working capital. The ₹50 crore is explicitly a new model allowance, not the exact unpaid portion of management's full-year FY27 budget. Project spending pre-funds later capital needs, avoiding a second charge for the same growth. Terminal owner cash nevertheless deducts fresh normalized growth capital, working capital, maintenance, tax and additional operating liquidity. All main paths remain internally funded on the annual model. This does not establish exact intra-year liquidity or confirmed project returns.

Treasury earns only on beginning retained surplus, after assumed corporate taxes and costs. Terminal operating value excludes treasury earnings, and remaining assets are credited once. Retained surplus represents approximately **33.62%** of base ten-year terminal equity value. The current-price conclusion therefore depends on realization and capital allocation as well as operating results. The no-project, lower-growth sensitivity and higher-deposit-credit sensitivity leave the base WAIT decision intact.

Visual inspection confirms PU/Gwalior carrying value of **₹102.7236 crore** versus recoverable value of **₹109.2234 crore**, only ₹6.4998 crore headroom. The valuation uses asset reproduction and market approaches with assumed inventory and GST recoverability. It is not evidence of profitable future operating cash flow. Persistent losses and spending discipline remain substantive concerns. No PU liquidation value or separate turnaround windfall is added to the model.

The fire disclosure does not quantify damage, verify restart or confirm insurance collection. All modeled insurance receipts are zero, and the repair amounts are labelled analyst scenarios rather than measured losses. The AGM record distinguishes the failed executive special resolution, with 70.4406% support, from the passed ordinary director rotation resolution, with 70.4019% support. Promoter-category opposition was 29.5136%. These facts do not establish motives or immediate board removal. Source qualifications on succession, database audit trails, export-order denominators and customer-group demand proxies are preserved in the final memo.

## Primary evidence independently sampled

Page references below are physical PDF pages. Full source ledgers and retrieval receipts are retained with each case. Post-September exchange-inventory searches were performed by the case authors and were not independently rerun in this review. No October–November earnings are credited to September cash.

| Case | Original and reviewed pages |
|---|---|
| Gandhi | [Signed H1 results](https://nsearchives.nseindia.com/corporate/GANDHITUBE_03112026172354_Outcome_of_BM_signed.pdf), pp5–6 visually checked. [FY26 annual report](https://nsearchives.nseindia.com/annual_reports/AR_29841_GANDHITUBE_2025_2026_A_13478303_17072026110309.pdf), pp54–57, 62, 66–67, 75, 88–89 and 94–97 sampled, p75 visually checked. [Share extinguishment](https://nsearchives.nseindia.com/corporate/GANDHITUBE_17092026190034_finalSECfilesigned.pdf), pp1–3. |
| MPS | [Complete issuer FY26 annual report](https://www.mpslimited.com/investors/MPS-Annual-Report-2025-26.x26787.pdf), p123 visually checked, liability disclosures sampled. [Signed H1 results](https://nsearchives.nseindia.com/corporate/MPSLIMITED_03112026220909_OUTCOME03112026.pdf), p4 visually checked, pp5–6 and 16 sampled. [Amalgamation notice](https://www.mpslimited.com/MPS-Notice-to-equity-shareholders.x26787.pdf), pp30–32 and 561. The malformed annual-report capture was excluded. |
| Roto | [Signed H1 results](https://nsearchives.nseindia.com/corporate/ROTO_11112026193318_SE_Intimation_Results.pdf), pp10–13, p12 visually checked. [FY26 annual report](https://nsearchives.nseindia.com/annual_reports/AR_31823_ROTO_2025_2026_A_10473840_07092026231846.pdf), pp94, 99, 104 and 123. [Fraud disclosure](https://nsearchives.nseindia.com/corporate/ROTO_14082025192128_SE_Intimation_SA_14082025.pdf), pp1–2. [November board outcome](https://nsearchives.nseindia.com/corporate/ROTO_11112026193647_SE_Intimation_Outcome.pdf), pp1–2. |
| Mayur | [FY26 annual report](https://www.mayuruniquoters.com/pdf/annual-report-2025-26.pdf), pp173–178, 196–198, 212, 218 and 221 sampled, p221 visually checked. [Signed H1 results](https://nsearchives.nseindia.com/corporate/MAYURUNIQ_04112026193636_OBMSD04112026.pdf), pp10–14 sampled, pp13–14 visually checked. [August call](https://nsearchives.nseindia.in/corporate/MAYURUNIQ_10082026144247_INTECLSD.pdf), pp12–13. [November call](https://nsearchives.nseindia.com/corporate/MAYURUNIQ_07112026144937_TINVSDS.pdf), labour, capacity, PU and corrected export-denominator passages. [AGM vote](https://nsearchives.nseindia.in/corporate/MAYURUNIQ_21092026220407_SCRSD.pdf), pp12–13 and 21–22, p21 visually checked. [Fire filing](https://nsearchives.nseindia.com/corporate/MAYURUNIQ_12112026181338_IFDSD.pdf), pp1–2. |

## Reviewed calculator versions

These SHA256 digests identify the calculator versions whose complete outputs reproduced. Later changes to assumptions or financial logic require a targeted review of the affected conclusions.

| File | SHA256 |
|---|---|
| `gandhi_model.py` | `04417893cf2fadf6b5f1297959f7b47aa9780c66b46fc8d56239f6aaf6ada062` |
| `mps_model.py` | `e5b53235168ae2819f51d0c86e64c693c741fb8e0b9a6d1c23c07993e586a4d4` |
| `roto_model.py` | `bd2d2e678216bd62c964b574fc94e2522e574a37b279c76ce5c4e2a19c137525` |
| `mayur_model.py` | `23b1ee4cb7c4a48b67816d813c55cc02ed014dc86cdf44cc00cd0a8803a677a4` |

No underlying case values were changed by this final review. The conclusions concern research dispositions under explicit assumptions. They do not establish personal portfolio suitability or a universal equity-return hurdle.
