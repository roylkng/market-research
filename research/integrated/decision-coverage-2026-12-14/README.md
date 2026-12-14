# Decision coverage and unresolved evidence

**14 December 2026, later evening IST.** The objective is a market intelligence workflow that retains a measurable source universe, updates company judgments when facts change and evaluates those judgments against later outcomes.

**Completed:** twelve additional original announcement reviews, a source-bound operating projection covering all276 rows in the retained response, deeper Elgi and Tega reconciliation, and a common Petronet decision update. Research dispositions remain conditional. No new BUY, valuation, forecast or return observation is created.

Open the [interactive decision board](Market_Intelligence_2026-12-14_Decision_Coverage.html), [coverage snapshot](coverage_snapshot.json), [review manifest](event_review_manifest.json) and [18-question ledger](question-ledger.json).

## Decision changes

| Company | Incremental evidence | Research effect | Decisive next observation |
|---|---|---|---|
| [Elgi Rubber](elgi/README.md) | Apollo corroborates full and final gross cash payment of ₹172.25crore for the same3.25-acre sale. H1 debt reduction is separated between parent and group. | Retain `PRIORITY_ASSET_REALIZATION_DILIGENCE`. The gross contractual-payment subquestion closes. Net proceeds and debt application remain open. | Seller net cash, tax and advance bridge, security releases, actual lender repayment and surviving-business cash. |
| [Tega](tega/README.md) | Closing confirms USD270m preferences. Preference service timing is bounded to pre-closing rating descriptions. October listed cash issue and the conditional seller claim are distinguished from the ordinary-interest put. | Retain `ACQUISITION_AND_DELEVERAGING_WATCH`. Funding, approval and instrument-identity facts improve. No unsupported deleveraging or settlement inference. | Executed preference terms, September claim carrying values, usable cash and operating-funded debt reduction. |
| [Petronet LNG](petronet/decision.json) | The2027 delivery program cuts annual contract quantity by one-third under continuing force majeure, according to the issuer. | Retain the19November `WATCH_CAPITAL_ALLOCATION` disposition, adding a dated supply normalization and replacement-economics condition. | Actual supply, replacement costs, throughput and collections. Vessel claims remain separate. |
| [Black Box](breadth/README.md) | A more-than-USD500m award includes aboutUSD200m already in the backlog. Incremental backlog exceedsUSD300m. | Continue discovery follow-through. No valuation or current price join. | Delivery, margin, working capital and cash conversion. |

The Elgi buyer statement closes the gross contractual amount still payable by that buyer. It does not establish seller after-tax unrestricted cash or actual debt reduction. Parent borrowings declined₹0.8514crore from March to September, against group reduction₹55.4616crore. Two disclosed SBLC balances declined while USA/Brazil trade receivables increased. Those are different exposures and cannot be added mechanically. The historical₹10.06crore advance is explicitly dated29May. The₹4crore Hyderabad advance was received by20July, with the actual receipt date undisclosed. Both advances are included in gross sale consideration. The original timing overstatement was corrected with an [independent audit and preserved correction receipt](audit/elgi-continuation-review.md).

Tega's June closing consideration isUSD393m, includingUSD18m escrow. The separate seller contingency is performance-dependent, capped atUSD120m, with a maximum45-month window. It is not an automatic current debt balance or Apollo's exit right. The October₹95.399939crore listed cash allotment was to AP Jupiter Holdings II. The separate Molycop ordinary interest is held by AP Jupiter Holdco(SG). No surrender or put extinguishment is established by that cash issue. ICRA's initial7½-year absence of mandatory dividend and CRISIL's cumulative terms describe pre-closing economics, not a complete executed legal contract or free capital.

## Coverage now enters the operating projection

The retained NSE response was captured at **18:49:42IST**. It has276 rows across243 symbols. No later feed refresh or complete NSE/BSE coverage is claimed.

| State | Prior board | Current projection |
|---|---:|---:|
| Reviewed originals |7 |19 |
| Unreviewed rows |269 |257 |
| Of current unreviewed, usable original URL | |200 |
| Of current unreviewed, no usable original URL | |57 |

The52 financial-results clarification requests inside the57 missing-URL rows do not disclose their grounds here. The other five are three volume queries, a news query and a price query. Missing evidence supports neither an adverse finding nor a clean conclusion.

The new reviews cover PETRONET, INDIGO, APOLLOHOSP, ATL, BBOX, LANCER, CGCL, DELHIVERY, COALINDIA, GPPL, VEEFIN and NURECA. Their source-level findings, limitations and next observations are retained in [breadth/reviews.json](breadth/reviews.json). The earlier seven reviews remain linked to the original dated packet, without rewriting their findings. Selection is judgmental and not a random sample.

The existing `build_intelligence_status.py` reader now discovers explicit review manifests. It checks exact feed and original bytes, acquisition receipts, full exchange-row identity and actual chronology, and exposes all received rows. It preserves rejected reviews, unresolved original URLs, independent manifests and multiple interpretations. Duplicate copied attestations do not increase coverage. Current security verification and price/forecast joins remain false in this projection. See [the contract](../../../docs/assisted-review-coverage-v1.md).

Actual-feed replay found NSE's `-` missing-attachment marker. The reader now treats it as absent and retains its reported value. Regression cases cover that failure. The fixed source response reconciles exactly to **276 =19+200+57**, with zero review errors. These are custody and coverage checks, not proof of source truth or semantic interpretation.

Four selected feed/current ISIN differences, for APOLLOHOSP, LANCER, CGCL and BBOX, remain explicit. NURECA is observed in BE series. Their [identity cross-check](breadth/selected-identity-cross-check.json) does not establish the effective corporate-action chains. No symbol-only price join was made.

## How the approach is changing

The earlier weakness was that completed narratives did not share an operational backlog. This pass makes work state reusable. The [question ledger](question-ledger.json) distinguishes closed facts, historical reconciliation, missing contract terms, new disclosures, future operating outcomes and unresolved identities. Closed questions reopen on contradictory evidence, not automatically at every research cycle.

This is a concrete improvement, but it is not yet comprehensive market intelligence. Only6.88% of this retained response has original review. Cross-company consequences still require explicit evidence, opportunity ranking remains judgmental and predictive value remains unvalidated. The next scarce resource should be spent on economically decisive gaps and broader unseen sources, not on increasing the number of repeated company descriptions.

Priority follow-through is the Elgi net-cash/debt bridge, Tega executed claims and comparable cash service, Petronet realized supply and replacement economics, then further original reviews from the visible backlog. Existing generic labels must not be used to discard potentially material items.

## Earlier suggestions and outcome discipline

This pass occurs after the same14December close already used in the [earlier performance update](../market-transitions-2026-12-14/performance/price-followthrough-2026-12-14.md). It does not create a later return observation. The original four-candidate raw-price mean remains+4.13%, versus−0.68% for the Nifty500 price index. RSystems+17.30% dominates. Excluding it produces−0.26% as a concentration diagnostic. This is not a tradable portfolio or an alpha estimate.

Ten completed sessions remain short of the unchanged63/126/252/756-session horizons, with252 primary. The prior correction of the20/60/120 labels remains effective. No frozen cohort, experiment, forecast, paper-execution ledger, schedule or acceptance gate changed.

## Source and publication scope

Elgi preserves six new original PDFs plus the issuer index and links to prior source bytes. The breadth packet preserves15 originals, including historical context for Petronet and Lancer. Tega's focused [publication manifest](tega/publish-manifest.json) selects11 decisive original PDFs and their evidence. Its full local acquisition inventory contains22 originals. Eleven exploratory or duplicate originals are explicitly excluded from this Git packet. The85.4MB March subsidiary collection is preserved separately, with public URL, byte hash, receipt and selected scope-check evidence retained here. The Tega full reconstruction helper requires that wider acquisition workspace and is explicitly not published as a runnable focused-packet helper.

Primary acquisition and review times are kept separately. Tega's source cutoff reaches20:31:37IST. The breadth review was finalized20:37:06IST. The review manifest has its own actual recording time. Those clocks do not change the18:49:42IST feed denominator.

Four new source extraction/receipt paths are explicitly added to the existing accounting manifest. The219 trial-accounting records and FDR families remain unchanged. The source-artifact count rises79→83, total accounted objects298→302. No new independent market trial, realized return or validation evidence is inferred from those counts.

Targeted projection tests, independent source-scope reviews and an actual-feed replay are retained in the audit records. Publication and CI receipts are separate operational evidence. Nothing in the packet claims continuous unattended semantic review or validated predictive edge.
