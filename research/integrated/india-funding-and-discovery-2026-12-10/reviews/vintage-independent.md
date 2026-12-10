# Vintage independent source and arithmetic review

**Review date: 10 December 2026. Reviewer: cms_replacement_evidence, independent of the Vintage case author. Result: PASS for a bounded evidence-watch case. No material numerical or source-classification error remains in the reviewed packet. This is not approval of a purchase, a funded business forecast or a calibrated expected return.**

The reviewed [Vintage case](../vintage/README.md) resolves a useful ownership question and identifies specific funding and compliance evidence still needed. Its WATCH disposition is consistent with the evidence. Positive operating cash, promoter contributions and commissioned capacity support a favorable alternative. They do not establish that the first freeze-dried line can be completed and operated on terms that produce the required cash per outside share.

## 1. Independence, custody and scope

The reviewer inspected the original signed financial statements, relevant annual-report passages, allotment and conversion notices, shareholding XML, monitoring report, promoter SAST, AGM voting, issuer merger update, calls and CRISIL rationales. H1 assets and cash flow, the SAST capital denominator and the annual secretarial findings were also checked against rendered original pages. This is a selected evidence review, not an audit of every annual-report note or proof that every possible disclosure was found.

All 27 original payloads in the [author manifest](../vintage/source-manifest.json) were independently rehashed and checked against their byte counts. The retained wrong-year BSE annual report is explicitly excluded from FY26 evidence. The separate NSE and issuer annual copies have different hashes and page counts, and are not presented as byte-identical documents. Four originals are identified as prior same-day captures, not new captures. The issuer-home HTTP 406 and web-reader failures are not counted as successfully retrieved originals.

The [source verification receipt](vintage-arithmetic/source-verification.json) pins the final reviewed author documents, original-source results and the executed arithmetic files. The [arithmetic execution](vintage-arithmetic/v001/run-receipt.json) is preserved separately. No author file was edited by this reviewer. No author calculator was imported or executed.

## 2. Source challenge

Source IDs below refer to the exact originals, URLs, source dates and capture clocks in the [source register](../vintage/source-notes.md) and manifest.

| Question | Independent check | Conclusion |
|---|---|---|
| Is the price a close for the right security? | Reparsed the original official 10 December ZIP, VINCOFE, EQ, ISIN INE498Q01014. `ClsPric` is ₹157.33. `LastPric` is ₹156.36. M1. | Correct completed-close reference. No execution price is asserted. |
| Are financial-statement units consistent? | H1 PDF pages 4–6 are in lakhs. The case converts to crore by dividing by 100. FY26 consolidated and post-amalgamation H1 figures are not used as a clean growth comparison. V1 and V5. | Correct units and reporting scope. |
| Does the current denominator reconcile? | FY26 annual printed page 56 gives 145,688,409 shares at March. July adds 800,000. September XBRL `ShareholdingPattern_ContextI` and the 18 November SAST physical page 4 support 146,488,409 issued shares. V4, V5, V7 and V11. | Latest reconciled issued count is supported. |
| Are warrant vintages separated? | April 2025 ₹25 conversions, November 2025 ₹46 conversions, September 2025 ₹124 issue and November 2026 ₹164 issue were read separately. V2, V6, V7 and V19–V21. | Old conversions are not mistakenly deducted from the September 2025 tranche. |
| Are received and prospective cash separated? | The September issue had 1.9 million warrants. July converted 0.8 million, leaving 1.1 million. November allotted 3.9 million new warrants and received 25%. Monitoring physical pages 6 and 15 report prior subscribed receipts and utilization. V2, V4, V6, V7 and V12. | ₹15.99 crore November cash was received. ₹58.20 crore is conditional future exercise cash. ₹191.33 crore was already utilized at September, not available December cash. |
| Is there a current lender commitment? | The call describes European sanctions and a negative pledge. The October board document proposes raising and authority limits. No original facility or consent document was obtained. V3 and V8. | Borrowing authority and management statements do not establish drawability, price, maturity or permissible additional Indian debt. Absence of the documents does not establish impossibility of funding. |
| Does the credit rationale apply to the merged issuer? | CRISIL's 4 November issuer-not-cooperating rationale names Vintage Coffee Private Limited and retains predecessor capacity details. The listed company's 29 October update says the former subsidiaries ceased following amalgamation. V9 and V15. | Current borrower, liability transfer and agency communication need a bridge. The predecessor rating is not silently transferred to the listed issuer. INC is not treated as default. |
| Are governance claims appropriately bounded? | Annual physical page 67, printed page 65, records paid ₹4 lakh plus GST to each exchange and an NSE lock-in advisory. Monitoring physical page 10 records the ₹12.05 crore June land use and later ratification. V5 and V12. | Documented compliance exceptions and capital-use chronology are established. Current remediation is not independently established. No inference of fraud is made. |
| Is voting dissent stated with the right denominator? | AGM resolutions 5, 8 and 10 are MD compensation, ESOS and warrants. Public institutional category votes against were 69.1031%, 84.548% and 83.5211% of votes cast in that category. V10. | Correct percentages and resolution mapping. These are not percentages of all shares or evidence that institutions rejected the company overall. |
| Are customer and commissioning statements overpromoted? | The annual report qualifies LOIs for pricing and quality. Calls and the commissioning release support issuer-described capacity and an evolving construction schedule. V3, V5, V13 and V16. | Capacity, customer interest and intentions remain distinct from binding purchase commitments, realized margins and commercial cash collection. |

The historical FY26 capital ledger also reconciles at the source-literal level. Receipts of ₹3.0000, ₹5.2500, ₹178.0020, ₹5.8900 and ₹4.3125 crore sum to the annual ₹196.4545 crore. The April notices contain an inconsistent sentence calling ₹15 the remaining 75% of ₹25. Their aggregate receipts agree with ₹18.75, and the packet preserves that source discrepancy. This later source-ledger reconciliation does not alter the frozen author v001 calculations.

## 3. Independently reproduced arithmetic

The reviewer wrote a separate Decimal calculator using 50-digit precision and ran it once under CPython 3.12.14. It read an exact frozen copy of the author inputs, reconstructed the calculations and compared the saved author results and ledgers. The author code was hashed for custody only.

| Check | Result |
|---|---:|
| Numeric scalar comparisons | 548 |
| Maximum absolute difference | 0.0000000000003 |
| Absolute acceptance tolerance | 0.00000001 |
| Reverse cash cases | 8 |
| Construction sensitivities | 3 |
| Annual reverse-cash rows, including entry | 68 |
| Historical cash bridge rows | 8 |
| Mismatches | 0 |
| Independent market trials or validation units | 0 |

Preserved files include [inputs](vintage-arithmetic/v001/inputs.json), [independent code](vintage-arithmetic/v001/independent.py), [results](vintage-arithmetic/v001/results.json), [annual ledger](vintage-arithmetic/v001/annual-ledger.csv), [historical bridge](vintage-arithmetic/v001/historical-cash-bridge.csv), the author-file pins, stdout, stderr and the execution receipt. No overwritten or hidden failed numerical attempt is part of this review.

Material reconciled quantities are:

| Item | Reproduced result | Interpretation |
|---|---:|---|
| Known warrants outstanding | 5,000,000 shares | 1.1 million old plus 3.9 million new |
| All-known-warrant denominator | 151,488,409 shares | Conditional conversion, before further primary equity or employee issuance |
| Future warrant exercise cash | ₹58.20 crore | ₹10.23 crore old plus ₹47.97 crore new, conditional on exercise and timing |
| Share-count increase | 3.41324% | Different denominator from ownership reduction |
| Unchanged shareholder's ownership reduction | 3.30058% | Assumes all known warrants convert |
| H1 CFO | ₹51.1637 crore | Reported after tax |
| H1 cash asset investment | ₹99.3481 crore | PPE, CWIP and capital advances |
| H1 CFO less asset investment and finance cash | −₹53.0908 crore | Selected cash bridge, not a normalized forecast |
| September debt less reported cash | ₹74.1353 crore | Not a current December unrestricted net-debt statement |
| Construction residuals | ₹262.4702, ₹204.2702 and ₹154.2702 crore | Analyst sensitivities before new financing's own costs, not observed funding gaps |
| Five-year, 12%, 20x case | ₹162.8287 crore year-three owner cash | A reverse requirement, not forecast cash |
| Ten-year, 12%, 20x case | ₹166.7121 crore year-three owner cash | Same conditional ownership and funding boundary |

## 4. Boundaries that must remain attached to the outputs

1. **Borrowing classification is unresolved.** H1 cash-flow borrowing lines total ₹15.0535 crore, while borrowing balances rise ₹7.0499 crore. The ₹8.0036 crore difference matches the reduction in the reported noncurrent loan asset. Matching amounts identify a reconciliation question. They do not prove the loan movement's nature or certify fresh debt proceeds of ₹15.0535 crore. The packet states this correctly.

2. **Operating support is not normalized cash.** Trade payables and provisions/other current liabilities contribute ₹44.1889 crore to H1 CFO. Removing that support mechanically leaves ₹6.9748 crore. Neither the reported CFO nor that mechanical residual alone predicts sustainable cash generation. The packet does not label the latter normalized FCF.

3. **The construction table has deliberately hypothetical inputs.** It carries September cash into an assumed later opening date, adds the documented November upfront receipt, and assumes ₹80 crore project working capital, ₹25 crore reserve and ₹100 crore or ₹150 crore net existing-business cash. Intervening cash, draw dates, new financing costs, overruns and a second line are not established. The ₹330 crore remaining capital is arithmetic on management's dated ₹550 crore cost and ₹220 crore spent statement. It is not an independently measured December obligation.

4. **Reverse equity economics require full funding before the cash can exist.** The reverse test allows only known warrant dilution, assumes two years without distributions, 6% subsequent owner-cash growth and illustrative terminal multiples. All operating and financing obligations, including growth investment and debt principal, must be paid before the assumed distributable cash. Further equity would increase the group cash requirement for the same return per original share. Future warrant proceeds are not added again to distributions or terminal treasury. Those are essential conditions, not evidence that funding has been secured.

5. **Compliance wording must preserve the source conflict.** The secretarial observation and management response reverse the exchange-to-payment-date pairing. Both dates and paid amounts can be stated, but a specific date should not be assigned to an exchange without another source. The final case follows this restriction. The unmodified financial audit does not settle the separate compliance-control question.

6. **The printed cash decrease contains minor rounding.** The H1 opening and closing balances and components imply a ₹29.5146 crore decline, while the printed decrease row says ₹29.5145 crore. The packet records the ₹0.0001 crore difference without manufacturing a missing cash event.

## 5. Closing judgment

The numerical case is reproducible, and the source distinctions preserve the economically important uncertainty. The strongest favorable alternative remains a successfully funded expansion with commercially acceptable customer terms and improving existing-business cash. The present record does not contradict that possibility. It also does not justify calling the construction plan fully funded or translating reverse requirements into expected investment returns.

The next decisive evidence is a post-amalgamation borrower-level schedule tying current cash, actual collections, remaining invoices, warrant exercise timing and drawable lender commitments to working capital and repayments. The separate compliance issue needs documented corrective controls and closure. Another arbitrary financing sensitivity would add less decision value than those originals.

No purchase recommendation, portfolio weight, probability, benchmark-relative expected return or statistical significance is established by this review. Parent accounting should register one additional arithmetic-review execution, with zero independent market trials and zero independent validation units.
