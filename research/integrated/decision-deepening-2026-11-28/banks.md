# ICICI Bank and HDFC Bank: value creation after the recovery

Research date: **28 November 2026**. Price reference: official NSE EQ closes on **27 November 2026**. Financial anchor: **30 September 2026**. Currency: INR. Financial amounts are crore unless stated otherwise. These are company underwriting decisions, not portfolio allocations or trade instructions.

## Decision

**ICICI is a conditional long-duration BUY for a ten-year horizon and an 8% return preference. Neither bank offers a defensible five-year 10% case without a relatively generous exit valuation. HDFC has acceptable ten-year economics at 8% under the central assumptions, but remains WATCH because its leadership transition and unresolved conduct evidence need a larger allowance for error.**

This is a dated narrowing of the 25–27 November conditional classifications. The businesses have not suddenly become bad. Fresh work changes the interpretation of their growth, share claims, payout capacity and terminal valuation. A statement that either is a clear purchase at 10–12% would overstate the evidence.

| Company and reference close | Five-year mature-franchise return | Ten-year mature-franchise return | Disposition at current price |
|---|---:|---:|---|
| ICICI, ₹1,593.40 | 5.40% | 9.26% | **Conditional BUY for ten years and an 8% preference.** Funding and integrity gates pass on the bounded evidence reviewed. At 10% or 12%, wait for a lower entry or demonstrated improvements that change the cash model. |
| HDFC, ₹857.25 | 6.21% | 8.91% | **Economics qualify conditionally at ten years and 8%, research status remains WATCH.** The narrower return cushion is insufficient to dismiss the governance and succession evidence. |

The positive ICICI conclusion requires the ability to own through a credit cycle, opening-book ROE of 16%, funded RWA growth of 12%, and a terminal market return requirement of 10%. Those conditions are assumptions, not facts. The agricultural classification finding is adverse evidence but does not, on the reviewed record, establish a present company-wide integrity veto. The funding gate passes at 12% RWA growth, not at a perpetual extrapolation of current growth. A terminal market return requirement of 12% reduces the same ten-year returns to **5.60% for ICICI and 5.39% for HDFC**. An 8% preference is not equivalent to an 8% certainty or a safe yield. The 9.26% point case provides no guaranteed margin against estimation error.

The executable model is [banks_model.py](banks_model.py). Its complete inputs, source locators, annual accounting/capital paths, cash flows, sensitivity results and derived entry prices are in [banks.json](banks.json). No scenario probabilities are assigned.

## What the price actually buys

| Accounting bridge | ICICI | HDFC |
|---|---:|---:|
| Standalone common book, including employee option reserve | 360,593.47 | 584,254.27 |
| Components: paid capital + option reserve + reserves | 1,435.96 + 2,862.86 + 356,294.65 | 1,541.86 + 5,107.81 + 577,604.60 |
| Issued shares at September, crore | 717.98 | 1,541.86 |
| Q2 PAT / diluted EPS, crore claim proxy | 14,843.03 / 20.45 = 725.8205 | 19,509.96 / 12.63 = 1,544.7316 |
| Starting diluted book per claim | ₹496.81 | ₹378.22 |
| Price / diluted book | 3.207x | 2.267x |
| Standalone TTM PAT | 54,667.07 | 76,444.48 |

The TTM bridge is FY26 PAT minus H1 FY26 plus H1 FY27. Financial figures were freshly checked against [ICICI's exchange filing, PDF pp3–5](https://nsearchives.nseindia.in/corporate/ICICI2022_17102026152039_NSEBSE17102026.pdf) and [HDFC's SEC-filed original, standalone results and balance sheet](https://www.sec.gov/Archives/edgar/data/1144967/000119312526424680/d166042dex99.htm). The [official NSE bhavcopy](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip) was independently hashed and parsed using `ClsPric`, EQ series and matching ISINs.

**Share-accounting limits are explicit.** PAT divided by rounded diluted EPS is a weighted-period claim proxy, not an exact fully diluted share count on 27 November. HDFC's [17 November allotment](https://nsearchives.nseindia.com/corporate/HDFCBANK3_17112026135613_SELetterESOP17112026.pdf) establishes 1,543.3823746 crore issued shares, below the chosen 1,544.7316 crore diluted proxy. ICICI's [27 November filing](https://nsearchives.nseindia.in/corporate/ICICIBANK1_27112026103857_Lettertoexchange.pdf) confirms another 907,815 options exercised but does not state a complete updated capitalization. The ICICI proxy includes approximately 1.09% more claims than September issued shares. A further 1% increase in claims lowers every entry value by approximately 0.99%, which does not reverse the current-price dispositions.

HDFC's [1:1 bonus allotment on 28 August 2025](https://www.sec.gov/Archives/edgar/data/1144967/000119312525191696/d22509dex99.htm) doubled shares without changing face value. All current prices and book figures above use the post-bonus basis. No pre-bonus EPS is compared with the current quote. The 0.5% future annual dilution assumption is additional to the starting diluted proxy. No option exercise proceeds are credited. Neither subsidiary market values nor a separate capital surplus are added to book-based value.

## Funding and credit economics

### ICICI: good franchise, headline growth overstates the recurring engine

The deposit and lending comparison must remove the exceptional FCNR mobilization. The [Q2 call, pp2–7 and FCNR questions](https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/transcript-for-earnings-call-held-on-oct-17-2026.pdf) reports approximately USD18 billion of gross scheme deposits. Deposits grew 27.1%, or 17.0% excluding FCNR. Loans grew 30.0%, or 24.1% excluding the related overseas lending. Management also expects the full average-balance impact to moderate the next quarter's margin. Its normalized credit-cost indication is about 50 basis points, above the quarter's reported 20 basis points. These are issuer statements, not an independent forecast.

The [RBI facility](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13468) applies to three- to five-year deposits with aligned swap maturities. [Mobilization closed on 31 August, with swaps available through 11 September](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63378). This is contractually term funding. It is not an overnight run-off assumption. It is also not evidence that special inflows will recur every year. Renewal after maturity and replacement pricing remain economic risks.

The September loan/deposit ratio is 89.35%, but that aggregate alone does not resolve mix. [The investor deck, slides9 and12–15](https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/Q2-2027-investor-presentation.pdf) shows average CASA 35.8%, cost of deposits 4.50%, NIM 4.18%, and substantial wholesale/business-bank growth. Savings grew much slower than term deposits. Personal loans and cards together are ₹194,996 crore, approximately 10.65% of disclosed advances. That is a product subtotal, not a measurement of all unsecured exposure.

The low NPA ratios do not eliminate new loss formation. Recoveries, upgrades, write-offs and loan-denominator growth all affect the ratios. The full case therefore uses sustainable ROE and a separate credit shock, not a mechanical extrapolation of the current credit charge. [The FY26 annual report, printed pp123,128,174 and226](https://www.icici.bank.in/content/dam/icicibank/managed-assets/docs/investor/annual-reports/2026/ICICI-BankAR2025-2026.pdf) adds adverse evidence: RBI required a ₹1,283 crore standard-asset provision for agricultural priority-sector facilities with noncompliant terms. It remains until repayment or compliant renewal. Top-ten borrower-group exposure rose to 10.3%, even as top-20 nonbank borrower exposure fell to 6.4%. The largest 20 depositors were 3.60% of deposits in March. This supports granularity but does not prove identical September funding concentration.

[Consolidated LCR was 123.75%](https://www.icici.bank.in/content/dam/icicibank/missing-assets/consolidated-lcr-disclosures-sept-2026.pdf) and [NSFR 125.24%](https://www.icici.bank.in/content/dam/icicibank/missing-assets/consolidated-nsfr-disclosures-sept-2026.pdf). These group ratios are identified as consolidated. They are not silently substituted for the standalone regulatory-capital model.

### HDFC: funding repair is real, the old profitability level is not assured

The deposit base of ₹33.27 lakh crore exceeds gross advances of ₹32.20 lakh crore, giving a gross-loan/deposit ratio of 96.76%. Reported deposit growth of 18.8% exceeds gross-loan growth of 16.3%. These figures support funding repair after the merger. [The original Q2 release](https://www.sec.gov/Archives/edgar/data/1144967/000119312526424680/d166042dex99.htm) also shows weaker current earnings power than a simple return to the old HDFC franchise would assume: Q2 ROA 1.78%, average-book ROE 13.5% and NIM 3.16% on total assets.

HDFC also used the FCNR scheme. [Deck slide10](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2026-2027/quarter-2/q2fy27-earnings-presentation.pdf) identifies ₹54,800 crore of FCNR leverage loans. Retail-assets growth is 9.1% excluding these loans versus 16.9% including them. An equivalent full deposit bridge was not recovered. Therefore the analysis does not call all 18.8% deposit growth ordinary franchise growth. CASA is 31.6%. The deck's 4.4% cost-of-funds measure includes shareholders' funds, so it is not comparable to ICICI's 4.5% cost of deposits.

The direction of liquidity matters. HDFC's reported average LCR fell from 120% a year earlier to 113%, while NSFR was 118%. Both exceed 100%, but the cushion has narrowed. Gross NPAs were ₹35,809.70 crore versus ₹35,846.35 crore in June, effectively flat. A lower GNPA ratio, 1.11% versus 1.17%, is therefore largely denominator improvement rather than a large fall in problem-loan stock. The deck separately reports slippages, recoveries and write-offs. These cannot be netted into a claim of no new stress. [Deck slides6,18–20](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2026-2027/quarter-2/q2fy27-earnings-presentation.pdf).

Concentration comparisons require matching definitions. HDFC's [FY26 Form20F operating discussion, pp15–16](https://www.sec.gov/Archives/edgar/data/1144967/000119312526322004/d88195d20f.htm) defines retail broadly, including business/SME lending, and reports 18.5% of that retail portfolio as unsecured. This is not directly comparable with ICICI's narrower personal-loan/card subtotal. The same filing's top-ten-borrower table includes several financial counterparties and only 40.2% collateral coverage across those exposures. High external credit ratings are useful underwriting evidence, but do not remove common exposure to the financial and corporate credit cycle.

## Management decisions, incentives and the adverse record

| Bank and consequential decision | Observable action and outcome | Underwriting judgment |
|---|---|---|
| ICICI: use the special FCNR window | USD18 billion mobilized, corresponding overseas expansion, management flags the margin effect. | Competent balance-sheet execution may create value. Special funding and leverage loans do not establish a new recurring growth rate. Maturity and renewal risk remain. |
| ICICI: maintain differentiated credit growth | Cards contracted while personal loans, business banking and domestic corporate lending expanded. | Evidence against indiscriminate growth, but the faster books have not yet seasoned through a downturn. No causal claim that current low losses prove permanent skill. |
| ICICI: raise the life-insurance stake | Bought a further 2% for ₹1,470 crore in Q2. | A concrete capital-allocation choice. The incremental purchase return is not separately established. It consumes capital, so no additional subsidiary upside is layered onto this valuation. |
| HDFC: absorb HDFC Limited and repair funding | Merger effective July2023. Borrowings as a liability share have declined, while low-cost deposit mix and ROE remain below the old-bank picture. | The distribution and mortgage opportunity is plausible. The funding cost and capital burden are real. Historical pre-merger ROE is not a normalization entitlement. |
| HDFC: monetize part of HDB Financial Services | FY26 IPO included ₹10,000 crore bank OFS and ₹2,500 crore fresh issuance. A special dividend was paid. | Demonstrated capital recycling and owner distribution. Transaction gains and special payouts are not recurring banking profitability. |
| HDFC: respond to governance concerns and replace key executives | External legal review reported no substantiation in reviewed material. CEO changed in October and CFO handover is scheduled in December. | Documented corrective governance steps, but limited evidence yet on the new team's execution. The review does not close separate regulatory matters. |

ICICI decisions are sourced to the [Q2 call](https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/transcript-for-earnings-call-held-on-oct-17-2026.pdf) and [deck](https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/Q2-2027-investor-presentation.pdf). HDFC merger/IPO facts come from the [FY26 Form20F](https://www.sec.gov/Archives/edgar/data/1144967/000119312526322004/d88195d20f.htm). Outcomes are mixed evidence. They are not a management-quality score or a complete lifetime capital-allocation audit.

The [June26 legal-review announcement, AnnexureA](https://links.sgx.com/FileOpen/SGXSEintimation26062026.ashx?App=Announcement&FileID=894551) says external lawyers examined records and interviewed directors and senior management, but did **not** interview the former chair despite repeated invitations. Their conclusion that his statement was unsupported by the material reviewed is relevant. It is not a regulatory or forensic clearance of every business practice.

The [DFSA's current public register](https://www.dfsa.ae/public-register/firms/hdfc-bank-limited) still lists the Dubai branch's restrictions on new clients. HDFC's October results also describe the restriction and say the branch is financially immaterial. The former is regulator evidence of a live constraint. The latter is management's materiality assessment. Neither establishes group-wide fraud, and neither permits the matter to be treated as closed.

[Anup Bagchi's appointment](https://www.sec.gov/Archives/edgar/data/1144967/000119312526411204/d881815dex99.htm) took effect on 27 October 2026. [Puneet Sharma's CFO appointment](https://www.sec.gov/Archives/edgar/data/1144967/000119312526289283/d105641dex99.htm) takes effect on 1 December. As of this report he is CFO-designate. New names and prior reputations receive no valuation premium. The next two reporting periods offer evidence on handover quality, capital allocation and disclosure consistency.

ICICI's disclosed deferred variable pay and malus/clawback provisions offer an incentive safeguard, but provisions in a policy are not proof of enforcement. Option dilution is charged in the model. The agricultural provision is retained in the evidence record. It is not automatically added back as a harmless exception. [Annual report, printed pp226 and242–244](https://www.icici.bank.in/content/dam/icicibank/managed-assets/docs/investor/annual-reports/2026/ICICI-BankAR2025-2026.pdf).

## Capital and payout: why accounting growth is not enough

The model keeps common book and CET1 separate. ICICI starts with standalone CET1 of ₹326,233 crore and RWA of ₹2,037,568 crore, both from [deck slide35](https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/Q2-2027-investor-presentation.pdf), visually checked. Its [Pillar3 disclosure](https://www.icici.bank.in/content/dam/icicibank/missing-assets/basel-pillar-3-disclosure-september-30-2026.pdf) and [capital reconciliation](https://www.icici.bank.in/content/dam/icicibank/missing-assets/capital-reconciliation-template-september-30-2026.pdf) use consolidated scope and demonstrate regulatory deductions. Those numbers are not mixed with the standalone earnings stream.

HDFC's release reports ₹31,793 billion RWA, 17.1% CET1 and 18.87% total capital in its results table. A separate deck chart says RWA/assets is approximately 65%, which does not reconcile to that amount using standalone balance-sheet assets. The exact September capital-reconciliation PDF was not recoverable. This is an **unresolved definition/precision limitation**, not proof that an issuer figure is wrong. The main model uses the explicit released RWA and the lower rounded CET1 boundary, 17.05%, to estimate capital. A second coherent state uses 65% of reported assets at the same capital ratio. It changes terminal capital headroom but does not change the ten-year central return or the disposition. No frozen model or original filing was altered.

The [23 November RBI D-SIB release](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=64025) confirms additional CET1 requirements of 0.2 percentage points for ICICI and 0.4 for HDFC. The analyst operating floors are separately set at 13.5% CET1 and 14.5% total capital. These are stricter modeling preferences, not RBI minima.

**The forward payout rule is the FY27 rule.** The [10 March2026 RBI Directions, paras4,7–8 and11–13](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13319) use prior-year CET1, the D-SIB surcharge, adjusted PAT after deducting half of net NPAs, eligibility conditions and an aggregate 75% PAT ceiling. The older FY26 percentage in an annual filing is not carried forward. Main payouts of 20% and 25% pass the modeled limits. The terminal model also applies the bucket. ICICI's five-year exit initially delays the desired 62.5% mature payout until capital permits it. Actual future declarations remain board and regulatory decisions.

| Capital diagnostic, central ROE and payout retained | First year below analyst operating buffers | Year5 equity gap to restore buffers | Year10 equity gap |
|---|---:|---:|---:|
| ICICI, RWA grows12% | None through10 | 0 | 0 |
| ICICI, RWA grows16% | 5 | 11,285 | 177,240 |
| ICICI, RWA grows19.26% | 3 | 103,523 | 590,341 |
| HDFC, RWA grows10% | None through10 | 0 | 0 |
| HDFC, RWA grows14% | 6 | 0 | 215,567 |
| HDFC, RWA grows16.3% | 4 | 79,409 | 593,419 |

These are unfunded-growth diagnostics, **not announced capital raises**. They show the cumulative shortfall of a path with no external equity inserted. The 19.26% ICICI RWA case approximates its observed September year-on-year RWA expansion. HDFC's 16.3% case uses current loan growth only as an RWA stress assumption. Loan growth and RWA growth need not match, especially for secured FCNR lending. A bank can instead slow growth, change asset risk density, improve margins, cut payouts or raise equity. The model does not assign a free equity issue at a favorable price.

Central paths assume 95% of retained earnings enters CET1 and noncommon capital runs off over five years. The 5% capital-deduction allowance and run-off schedule are assumptions, not exact regulatory forecasts. At year10 CET1 is 17.79% for ICICI and 18.11% for HDFC. Using 90% instead of 95% capital eligibility leaves 17.13% and 17.50%, respectively. Deposit growth matches the central RWA/loan assumptions of 12% and 10%, maintaining the current loan/deposit ratios. That is a funding discipline, not a claim that liquidity ratios can be inferred from a single ratio.

A separate combined one-year stress adds a 1% charge on advances and a 25-basis-point margin loss on total assets, with assumed 25% tax relief. It reduces book by approximately 5.23% for ICICI and 5.60% for HDFC, leaving same-RWA CET1 near 15.09% and16.02%. It is not added again to the adverse ROE case. RWA migration, deposit runs, no tax relief and contingent exposures could make outcomes worse. This diagnostic is not a regulatory stress test or a survival certificate.

## The value-creation model and return preferences

The banks earn a return on opening common book. Dividends reduce retained equity. Future shares dilute both dividends and terminal book. No industrial free-cash-flow formula is used.

| Assumption | ICICI | HDFC |
|---|---:|---:|
| Central opening-book ROE | 16% | 14% |
| Approximate first-year average-book ROE implied | 15.04% | 13.30% |
| Central payout before regulatory cap | 20% | 25% |
| Book growth before dilution | 12.8% | 10.5% |
| Annual new-claim dilution | 0.5% | 0.5% |
| Central RWA and deposit growth | 12% | 10% |
| Mature book/RWA growth | 6% | 6% |
| Mature payout implied by retained-book identity | 62.5% | 57.14% |
| Mature market return requirement | 10% | 10% |

These assumptions do not restore HDFC's pre-merger ROE. Its opening-book14% requires roughly5% more first-year profit than annualizing the latest quarter. ICICI's opening-book16% begins below annualized current-quarter PAT relative to September book. Neither relationship proves the subsequent ten-year path.

After the explicit horizon, stable mature value follows the dividend/book identity. With opening-book ROE `r`, retained book growth `g`, claim dilution `d` and terminal market required return `k`, unconstrained P/B is `(r − g) / [(1 + d)(1 + k) − (1 + g)]`. The model first respects the payout bucket, then uses the stable tail once the cap no longer binds. The resulting equivalent exit is about2.217x at five years and2.198x at ten for ICICI, and1.758x for HDFC.

| Same operating case, different terminal assumption | ICICI5y | ICICI10y | HDFC5y | HDFC10y |
|---|---:|---:|---:|---:|
| Mature franchise, payout constrained | 5.40% | 9.26% | 6.21% | 8.91% |
| Prior model's fixed exit P/B,2.8x /2.1x | 10.28% | 11.78% | 9.87% | 10.70% |
| No change in entry P/B | 13.23% | 13.23% | 11.49% | 11.49% |
| Adverse ROE and compressed exit | -2.68% | 3.08% | -1.34% | 3.50% |
| Favorable ROE and premium exit | 15.59% | 15.26% | 15.34% | 14.22% |

The adverse cases use ROE11%/10% and exit1.8x/1.4x. Favorable cases use18%/16% and3.3x/2.5x. They are scenarios, not calibrated intervals. No-multiple-expansion returns are useful, but preserving an already high multiple is itself a strong assumption. The decline from that row to the mature row shows the cost of losing part of the valuation premium.

### Entry prices under the mature-franchise case

| Company | Horizon | 8% preference | 10% preference | 12% preference |
|---|---:|---:|---:|---:|
| ICICI | 5 years | ₹1,414 | ₹1,293 | ₹1,184 |
| ICICI | 10 years | ₹1,780 | ₹1,493 | ₹1,258 |
| HDFC | 5 years | ₹790 | ₹723 | ₹663 |
| HDFC | 10 years | ₹928 | ₹782 | ₹661 |

These are modeled present values, not price targets or precision claims. An investor needing either a five- or ten-year exit should use the lower value across the two horizons. A person able to hold ten years may use the ten-year case while accepting the credit-cycle and terminal-assumption risks. Taxes, transaction costs, fees, inflation and currency conversion are outside these gross nominal INR returns.

Reverse valuation makes the demand on the exit explicit. A five-year10% return requires ICICI at2.764x book and HDFC at2.113x. At ten years the requirements fall to2.362x and1.959x. Those are above the mature central exits. The previous10% conditional case was therefore partly a valuation-persistence thesis, not just a banking-profit thesis.

## All ten lenses and the conditions that change the decision

| Lens | ICICI | HDFC | Material implication |
|---|---|---|---|
| Market and opportunity cost | MIXED | MIXED | Official NSE index files show Bank index+16.12% from23Oct to27Nov, versus Nifty50+13.31%. These are price returns, not total returns. The recovery narrows the opportunity but proves neither overvaluation nor future reversal. |
| Customer need and runway | SUPPORTED | SUPPORTED | Credit, deposits and transaction services have repeat demand. The fundable share of that demand determines growth, not an economy-wide TAM. |
| Competition and value capture | MIXED | MIXED | ICICI's return engine is stronger. HDFC's distribution scale and mortgage relationships support retention, but deposit pricing and margin evidence restrain the recovery claim. |
| Leadership judgment | MIXED | MIXED | Three concrete choices reviewed above. Some outcomes remain unseasoned. No leadership-brand premium. |
| Integrity and minority alignment | MIXED | ADVERSE_EVIDENCE | ICICI agricultural classification issue is real. HDFC DFSA restriction and review limitations remain real and scope bounded. Neither is treated as an unsupported allegation of fraud. |
| Team and succession | MIXED | UNKNOWN | ICICI has demonstrated operating continuity. HDFC has a new CEO and pending CFO transition. Named functions do not prove successful delegation. |
| Stakeholder reputation | MIXED | MIXED | Depositor growth and liquidity support access to funding. Customer-quality and employee-culture claims lack enough independent corroboration to justify a premium. DFSA is adverse counterparty evidence for HDFC. |
| Capital allocation and owner economics | MIXED | MIXED | Central paths fund themselves at lower growth. Faster growth can require external equity even when reported ROE is attractive. |
| Expectations and valuation | MIXED | MIXED | ICICI is a conditional BUY at8%, ten years. HDFC qualifies economically at8% but remains WATCH. Neither central case supports five-year10–12% purchases at the reference prices. |
| Timing and portfolio fit | UNKNOWN | UNKNOWN | No position sizing or portfolio approval without the user's holdings, liabilities, taxes and drawdown tolerance. This does not block completion of the company cases. |

Market source files: [23 October](https://nsearchives.nseindia.com/content/indices/ind_close_all_23102026.csv) and [27 November](https://nsearchives.nseindia.com/content/indices/ind_close_all_27112026.csv). Bank-index P/E moved from12.46 to13.93, a description of the index, not an input substituted for bank-specific valuation.

**ICICI invalidation:** sustained earnings that cannot support opening-book16% ROE after normal credit costs, ordinary deposit growth that persistently falls behind the funded loan path, materially higher group/counterparty concentration, broader regulatory findings, or capital consumption materially above the95%-eligibility path. An observed RWA path near19% cannot be reconciled with the central payout and capital discipline indefinitely. The current candidate status is withdrawn if those conditions develop without a credible financing response.

**HDFC invalidation and promotion:** the10-year8% economic case needs opening-book14% ROE, deposit funding consistent with its10% central growth path and continued capital/liquidity headroom. Persistent LCR deterioration toward100%, credit deterioration masked by denominator growth, widening conduct restrictions or failed executive handover would invalidate it. Promotion from WATCH requires a consistent reporting record under the new CEO/CFO, credible evidence on the scope/remediation of the DFSA issue, and either a better entry price or stronger recurring economics. A commissioned review alone does not satisfy that condition. A lower price does not cure a material integrity failure.

## Evidence and verification boundaries

Original ICICI PDFs, SEC/SGX/DFSA/RBI documents, retrieved text and hashes are archived under `research_evidence/banks`. The source catalog in the JSON gives exact official URLs and table locators. ICICI's book bridge, standalone capital table and agricultural-provision footnote were visually checked against rendered original pages. HDFC's critical financial figures were checked in original SEC HTML. Its direct issuer PDF downloads returned403 and the exchange financial PDF arrived truncated, so the latter is retained as a failed capture and is not presented as a complete original. Web screenshot calls returned placeholders, so no HDFC chart visual review is claimed.

The local arithmetic was reproduced from the saved model. Checks focused on the accounting bridge, unit conversion, diluted claims, dividend timing, no duplicate subsidiary/cash value, legal payout caps, and capital adequacy under the modeled paths. The HDFC RWA definition discrepancy and ICICI current issued-share bridge remain explicitly bounded uncertainties. They do not justify pretending that all facts are closed, but they are small or conservatively treated enough to make the stated conditional dispositions concrete. No live execution, automation or frozen forecast files were changed.

**Independent economic review,28 November2026:** the root analyst separately read the complete bank model and note, checked payout buckets against the current RBI primary source, and reviewed the principal source/valuation relationships. No material arithmetic issue was identified. This review confirms internal consistency of the stated scenarios. It does not validate future ROE, terminal returns or the completeness of conduct evidence. The same research agent independently reviewed the root CAMS cash model and found no material cash double count or dilution arithmetic issue, while retaining its stated segment, acquisition, minority and exit-multiple assumptions as limitations.
