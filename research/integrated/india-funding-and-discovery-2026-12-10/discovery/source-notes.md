# Discovery source and claim notes

**Observation date: 10 December 2026.** Exact original URLs, publication dates where known, source periods, retrieval-start timestamps, current rehash timestamps, byte counts and SHA-256 hashes are in [source-manifest.json](source-manifest.json). Originals were acquired and retained. Prior saved text alone was not treated as original-byte proof.

The first-observed date for these claims is 10 December. Exact first-reading times were not recorded and are not invented. Download logs recorded timestamps immediately before the HTTP request. The manifest correctly calls them retrieval-start times. Its later rehash time proves subsequent byte verification, not the exact acquisition completion time.

## Source index and decision limits

| ID | Publisher and document | Publication or event date | Inspected scope and use |
|---|---|---|---|
| S01 | Sharda/NSE Q2 FY27 presentation | 13 Nov 2026 | Selected current financial and business sections. Transcript and original statements control material numbers. |
| S02 | Sharda/NSE H1 financial results | 12 Nov 2026 | Consolidated PDF pages 11–13 visually checked. September balance sheet and cash flow, current share capital, leases and treasury aggregate. |
| S03 | Sharda annual-report index | Current at retrieval | Discovery pointer to issuer annual original. It does not independently verify financial claims. |
| S04 | Shivalik/NSE Q2 presentation | 4 Nov 2026 | Original captured, image-only extraction. No claim of full reading. Numerical conclusions use S05/S10/S27. |
| S05 | Shivalik Q2 results release | 4 Nov 2026 | Reported H1 performance and issuer assertions. No independent profit-quality validation. |
| S06 | Stylam/NSE revised presentation | 3 Nov 2026 | Cover and limited text read. Revision describes corrections to slides 24/26. No full-slide review claimed. |
| S07 | Stylam/NSE Haripur proposal | 19 Nov 2026 | Capital contribution, joint control, conditional completion and target history. No purchase completion inferred. |
| S08 | Sharda FY26 annual report | August path, exact publication date unverified | Selected financial, capital, governance and customer notes. Consolidated PDF208–210 cash flow, PDF231–232 investment note, PDF238 shares, PDF255 customer note, PDF256 fair-value hierarchy. Printed pages are two lower than these PDF numbers. |
| S09 | Sharda/NSE earnings transcript | Filed 20 Nov, call 13 Nov 2026 | Value-added growth, program awards, M&A discipline and current executive roles. All forward program claims remain issuer assertions. |
| S10 | Shivalik H1 results and board outcome | 4 Nov 2026 | Consolidated cash flow visually checked. Shares, capex, working capital and proposed bonus. |
| S11 | Shivalik EGM notice | 19 Nov 2026 | Meeting 16 Dec, bonus still proposed at our date. |
| S12 | Stylam H1 financial results | 28 Oct 2026 | Consolidated PDF10 balance sheet and PDF11 cash flow visually checked. Original images override OCR errors. |
| S13 | Stylam FY26 annual report | Exact date unverified | Captured for follow-up, not extensively reviewed. No uninspected note supports a current valuation conclusion. |
| S14–16 | NSE announcements for each security | Retrieved 10 Dec 2026 | Window 1 Oct through 10 Dec. Returned 13 Sharda, 14 Stylam and 18 Shivalik rows. Coverage is NSE/window, not all exchanges or all years. |
| S17 | Sharda/NSE HEDA technology release | 7 Dec 2026 | Full three-page release. Technology scope and role, no quantified award or investment economics. |
| S18 | Sharda/NSE Haridwar license | 15 Oct 2026 | License issued 14 Oct. Permitting milestone only. |
| S19 | Sharda/NSE shareholder notice | 21 Oct 2026 | Dividend and KYC/bank non-credit matter. Not classified as financial default. |
| S20 | Shivalik/NSE communication authority | 8 Dec 2026 | Contact authorization. Not a financial correction. |
| S21 | Shivalik/NSE appointment outcome | 7 Dec 2026 | Company-secretary appointment from 8 Dec, prior secretary exit. |
| S22 | Stylam/NSE postal ballot | 12 Nov 2026 | Split ratio, current capital and vote ending 13 Dec. |
| S23 | Stylam/NSE call transcript | Filed 10 Nov, call 4 Nov 2026 | Plant ramp, pricing, mix, freight and competition. Expected press commissioning is not verified later completion. |
| S24 | Aica completion disclosure | 18 Jun, completion 17 Jun 2026 | Acquirer's primary source for 40%, exact shares, purchase consideration and majority board control. Seller proceeds are not issuer capital raised. |
| S25 | CRISIL rating rationale | 28 Oct 2026 | Rating, customer concentration and lender assessment. Rating cash accrual expectations are not post-capex owner cash. |
| S26 | Eberspaecher JV plant release | 15 Jan 2020 | Commercial counterparty corroborates historical relationship and opening. Not current customer validation or a matched historical backtest. |
| S27 | Shivalik/NSE call transcript | Filed 12 Nov, call 4 Nov 2026 | Core mix, commodity pass-through, inventory, qualification and finance succession. No new H1 perimeter change established. |
| S28 | NSE daily equity bhavcopy | 10 Dec 2026 | Prior parent capture, rehashed here. Symbol, ISIN, date, exact close and one-day turnover matched. Not a fresh download, fill or capacity study. |

## Claim ledger

Each row states claim type and scope. Its source ID links the claim to publisher, URL, date, original-byte status, hash and inspection limits in the manifest. Uncertainty is preserved rather than replaced by a zero.

| Claim | Type and scope | Evidence | Contradiction or limit | Decision affected |
|---|---|---|---|---|
| D01. The three securities and 10 Dec closes match their ISINs. | FACT, dated NSE equity identity | S28 | Earlier-captured original, rehashed. No executable fill claim. | Identity and reference valuation |
| D02. Sharda has 57,407,706 current shares. | FACT, issuer capital | S08 PDF238, S02 | H1 capital unchanged. No hypothetical issuance. Announcement window is not a complete independent registrar audit. | Per-share denominator |
| D03. Stylam has 16,948,060 pre-split shares. | FACT, issuer/acquirer capital | S22, S24 | Proposed split voting not yet closed. | Avoid price/denominator mismatch |
| D04. Shivalik has 57,604,200 pre-bonus shares. | FACT, issuer capital | S10, S11 | Bonus EGM remains future at 10 Dec. | Avoid price/denominator mismatch |
| D05. Sharda value-added revenue grew 27% in Q2 and 18% in H1. | ISSUER_ASSERTION, current business measure | S09 | Secondary summary conflated periods. Corrected to original transcript. Not audited statutory revenue. | Growth interpretation |
| D06. Sharda top three customers generated 83.12% of FY26 revenue. | FACT plus arithmetic, consolidated | S08 note42, R02 | CRISIL top two at about75% is a different set, not a contradiction. | Buyer power and concentration |
| D07. Sharda H1 operating cash was ₹265.4065 crore. | FACT, consolidated reported cash flow | S02 | Not post-growth distributable cash. | Funding |
| D08. Trailing selected cash was ₹370.1061 crore, including ₹151.4844 crore WC movement. | INFERENCE/ARITHMETIC, selected historical bridge | S02, S08, R01/R02 | Gross capex split and future program funding unknown. | Avoid capitalizing temporary financing |
| D09. The ₹218.6217 crore ex-WC diagnostic is not a funded growth cash base. | INFERENCE, analytical limit | D08 and scope of inputs | Zero WC movement is a diagnostic choice, not an operating forecast. | No expected-return claim |
| D10. Selected September financial assets total ₹1,313.1446 crore. | FACT plus arithmetic, consolidated balance categories | S02, R02 | Excludes other banks and JV/associates. Includes noncurrent investments and not necessarily excess cash. | Treasury credit |
| D11. FY26 note7 FVTPL ₹846.0219 crore differs from hierarchy mutual funds ₹646.0219 crore. | CONFLICTED, same consolidated annual report | S08 PDF231–232 and256 visually checked | Explanation unknown. No automatic current asset reduction or misconduct claim. | Treasury/integrity reconciliation |
| D12. September lease liabilities are ₹59.1118 crore. | FACT plus arithmetic, consolidated | S02, R02 | Model deducts full lease cash through F0 instead of also subtracting liability. | Avoid double counting |
| D13. HEDA agreement creates licensed technology access. | ISSUER_ASSERTION, current contract announcement | S17 | No customer award, capex, royalty or revenue quantified. Partner quote is inside issuer release. | No unfunded optionality in model |
| D14. Eberspaecher confirms historical JV plant opening. | FACT, counterparty statement | S26 | Commercially interested partner, historical not current customer economics. | Limited stakeholder corroboration |
| D15. Buyback and dividend returned capital. | FACT, annual/payment records | S08, S19, S02 | Promoters participated in buyback. Bonus is not a cash return. No permanent payout commitment. | Allocation and alignment |
| D16. Sharda leadership quality deserves no automatic valuation premium. | INFERENCE, coverage limit | S08, S09 | Named management and promises do not prove delivery or succession. | Avoid double counting leadership |
| D17. Aica completed40% and majority-board control on17June. | FACT, acquirer completion source | S24 | It is control despite minority percentage. Synergies unquantified. | Current perimeter and leadership |
| D18. Aica consideration was paid for seller/open-offer shares. | FACT, transaction structure | S24 | Not financing injected into Stylam. | Funding |
| D19. Haripur51% is jointly controlled and proposed. | FACT, issuer transaction terms | S07 | Conditional deadline, primary contribution rather than seller consideration, full consolidation not assumed. | Corporate action and capital |
| D20. Stylam selected H1 cash is negative₹65.2990crore. | ARITHMETIC, reported consolidated cash | S12, R01/R02 | No maintenance/growth split or full forward funding model. | Ramp funding |
| D21. Borrowing change plus other-financial-liability change equals operating inflow₹11.8175crore. | ARITHMETIC, statement comparison | S12 visually checked, R02 | Borrowing change may have noncash elements. Classification explanation not obtained. | Cash-quality question |
| D22. Reclassification would reduce CFO to₹11.4857crore. | CONDITIONAL_INFERENCE, not issuer correction | D21, R02 | Assumes all₹15.1852crore borrowing change is financing cash. | Bound the unresolved question |
| D23. Stylam plant ramp guidance has not been verified as achieved. | ISSUER_ASSERTION plus limit | S23 | November expected commissioning and FY27 revenue are not later audited outcomes. | Avoid premature return model |
| D24. Shivalik H1 reported growth is strong while cash conversion is weak. | FACT plus inference, consolidated | S05, S10 | Raw metal pass-through and mix affect revenue interpretation. | Growth quality |
| D25. Shivalik selected H1 cash is negative₹21.5704crore. | ARITHMETIC, consolidated cash | S10, R01/R02 | Includes all reported gross capex, lease principal and interest. | Funding |
| D26. Shivalik inventory absorbed₹81.5366crore. | FACT, consolidated cash statement | S10 | Management's temporary/development explanation needs collection evidence. | Customer-cash bridge |
| D27. Core product mix drove current growth, emerging assemblies remain minor. | ISSUER_ASSERTION, current call | S27 | No newly changed consolidation perimeter established. Earlier preliminary perimeter lead withdrawn. | Correct mechanism |
| D28. Board expects CFO office from January2027, same-day call expects joining by end December2026. CS appointed8Dec. | ISSUER_ASSERTION for future CFO, FACT for disclosed CS appointment | S10, S20–21, S27 | Both dated expectations retained. Joining and taking office may differ. No completed CFO handover inferred. | Team continuity |
| D29. Reverse growth/multiples/treasury are sensitivities. | SCENARIO_ASSUMPTION, Sharda equity mechanics | R01/R02 inputs | No peer-anchored multiple, probability or forward operating proof. | Bounded expectations only |
| D30. Sharda ranks first for further work. | INFERENCE, marginal learning among three | D05–D16 vs D17–D28 | Not a market-wide ranking or buy recommendation. | Research priority |

## Corrections and excluded evidence

The original Sharda transcript corrects a secondary H1/Q2 growth conflation. The Shivalik original call does not support the earlier provisional hypothesis of a newly changed consolidation perimeter. Both corrections were communicated to the parent before final writing.

Independent source review corrected the Stylam target to M/s Haripur Kraft Co., a partnership firm, and HEDA's MHP to Medium Hardening Process. It also distinguished two Shivalik CFO statements. The call expected joining by end December 2026, while the formal board outcome expected taking office from January 2027. An intermediate review message checked only the call and overstated January as unsupported. Both original statements are now retained, with no invented completed handover or assumed contradiction. These source corrections changed the narrative, not any numerical input or result.

Original Stylam balance and cash-flow images supersede OCR variants of operating cash and header dates. No issuer header error is inferred from OCR. The cash classification question arises from displayed original numbers, not a transcription artifact. Sharda's ₹200 crore difference was checked on the original displayed investment and hierarchy pages before it entered the decision notes.

The independent reviewer identified a source rounding boundary in Sharda's H1 FY26 comparative: displayed cash generated ₹197.6394 crore less displayed cash tax ₹52.6383 crore equals ₹145.0011 crore, while printed operating cash is ₹145.0010 crore. The author bridge consistently uses printed operating cash. This ₹0.0001 crore difference is preserved as source rounding, not silently corrected. It does not justify a new author investment model or a restatement.

Image-only presentations are preserved but not represented as fully inspected. The Stylam annual report is retained for follow-up, without claiming a full annual-governance review. Search-result snippets and aggregator ratios are not used as original-byte evidence or as the basis for the current cash calculations.

The NSE announcement query covers a bounded recent window. It cannot establish that no other exchange filing or later intraday development exists. Information acquired after 10 December is not used. Pending December/January events remain pending even if expected.

## Numerical provenance and original custody

R01 means [execution/v001](execution/v001/run-receipt.json), the initial author cash bridge and 14 reverse cases. R02 means [execution/v002](execution/v002/run-receipt.json), the preserved extension to18 cases with explicit retained cash. Both are author calculations and contribute zero independent investment validation units. Every executed variant has inputs, code, results, annual ledger and hashed receipt.

Twenty-seven original payloads were freshly captured in this lane. S28 is a prior-captured original official market archive rehashed here. Original PDFs, HTML and JSON are counted separately from derived text and screenshots. The source manifest retains all exact local paths. Processing events and failed viewer calls are recorded separately from original-source acquisition. There were no failed original downloads in the final acquisition batches.

Material unknowns remain explicit: program capex and cash returns, customer contractual protections, maintenance spending, current treasury restrictions and commitments, terminal valuation evidence, matched historical counterexamples and the user's portfolio constraints. They are not fabricated assumptions or hidden zeroes.
