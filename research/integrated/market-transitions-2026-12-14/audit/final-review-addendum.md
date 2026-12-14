# Final-review addendum: GESHIP prior linkage

**Result: no blocking issue found in the GESHIP delta. The current packet has four common decision records, verified in the projection and regenerated verification record.** The earlier final review examined a three-record snapshot. This addendum updates that count and reviews the substantive fourth record without repeating the rest of the packet audit.

## Pinned history and what is new

Read the selected 18 November decision and its calculation file directly from commit `39dce8f7aca568a7c86d36427e7eabcc45a66666`. The prior explicitly states **PASS_CURRENT_PRICE with dynamic WATCH_PRICE at ₹1,530.60 on 18 November**, superseding its earlier priority-underwriting status for that dated price. It already verified **138,918,667 fully paid shares as of 31 October**. Its September NAV and cash inputs were explicitly not rolled forward for later buyback payments, operating cash, fleet changes or distributions.

All six historical paths listed in `prior-linkage.json` match their recorded Git blob IDs, SHA256 values and byte counts. This supports exact preservation of the selected historical chain. It is not an exhaustive all-history search or a fresh re-audit of every underlying November source.

The share-count bridge reconciles:

| Point in the history | Fully paid shares | Change from previous point |
|---|---:|---:|
| Before the buyback | 142,767,161 | Starting denominator |
| September certified cancellations | 140,908,220 | −1,858,941 |
| 31 October, already verified in November | 138,918,667 | −1,989,553 |
| Final completed program, issuer reported | 137,761,203 | **−1,157,464** |

The total decline is **5,005,958 shares**, matching reported purchases and extinguishments. Final issued shares of **138,147,564** remain a separate denominator. The **386,361-share gap** from fully paid shares is preserved as unresolved rather than silently reconciled.

The latest event closes the factual questions of aggregate program completion, final fully paid share count and **₹735.609287687 crore purchase consideration excluding transaction costs**, with payout formalities reported complete. It does not reconstruct each cancellation date or the precise historical 19 October denominator.

## Cash and valuation treatment

The delta correctly avoids a second full deduction of cumulative buyback consideration from September cash. Purchases already reflected in a September balance must not be charged again when updating to the final denominator. Only the relevant subsequent payments and costs belong in a forward cash bridge, together with intervening operating cash, dividends, debt and fleet transactions.

No current NAV/share, present-price PASS, BUY, return validation or value-accretion claim is calculated from the completed cancellation. The current record's price field is null. Its ₹1,530.60 input is explicitly a historical assessment price. A lower share count alone is not a valuation refresh.

## Integration consistency

- `broad_market/decision.json` and its retained `geship-decision.json` counterpart agree. The common projection contains **TEGA, RATEGAIN, ELGIRUBCO and GESHIP**, with no new forecast link.
- `question-state-transitions.json` correctly marks **GESHIP factual completion closed**, **main economic question open** and **disposition unchanged**. Those are compatible states.
- The packet README, current handoff, newest journal entry, event board and HTML all retain the dated November judgment and distinguish the new factual closure from investment attractiveness.
- The nine-watch no-change discussion remains scoped to the nine screened watches and the RHI-linked transaction sequence. GESHIP is outside that group. Its factual closure does not contradict those statements.
- GESHIP was already one of the seven selected events. The linkage does not create an eighth reviewed announcement or another acquired original. Coverage remains **7 reviewed, 269 unreviewed**, with **25 PDF paths and 24 unique originals**.
- Six selected filings remain after close. GESHIP remains a before-close filing, with no same-session price reaction established.
- The frozen L001 history is referenced rather than rewritten. There is no historical signal backfill, workflow rerun or capital authorization in this delta.

The top summary's omission of GESHIP from its short opening sentence is not a contradictory count. The detailed GESHIP section and four-record continuity table identify the added factual result. No additional correction is required.

Reviewed only this delta against the pinned prior and the already audited final-buyback record. No new network request, source-file edit, repository edit or full verification rerun was performed.
