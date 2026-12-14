# Independent latest-response lineage review

**Verdict: no material blocker found in the reviewed change.** The additional projection preserves the original per-snapshot denominators and review clocks. It carries review provenance only through an exact canonical full-row match and a unique event sequence. It does not claim independent semantic verification or knowledge at the latest capture time.

Reviewed files:

- `src/marketlab/intelligence_review_coverage.py`, SHA256 `f07abf0b4e06dca8411bc4071b33dbe49b6c7f7ded6ff1f8c35006c9a6bb66ed`
- `tests/test_intelligence_review_coverage.py`, SHA256 `53cc1c17e996c175e4a1c775108a1d6209226f02d9d4814e68dfe8bcca884063`

## Actual retained responses

The prior response has 276 rows. The later response has 348 rows, comprising 72 new sequences, 275 unchanged earlier rows and one changed earlier row. No earlier sequence disappeared. The changed row is XPROINDIA sequence `106886573`. Its `voiceUrl` and `voiceSummary` changed, so its complete row hash changed and the projection correctly leaves it unreviewed.

A read-only computation using the currently validated 19 prior reviews produces 19 matched rows and 329 unreviewed rows in the 348-row response. The earlier snapshot remains 19 reviewed and 257 unreviewed out of 276. These provisional latest counts deliberately exclude the new reviews being assembled for the continuation. The fresh response hash and acquisition receipt were checked. The original snapshot output was byte-equivalent under canonical serialization before and after the lineage calculation.

## Boundary checks

Six independent focused probes passed in addition to reading the submitted tests:

- A later recapture of identical earlier bytes becomes the latest response without duplicating its denominator or review count.
- A duplicate sequence in the source snapshot prevents that snapshot from supplying an accepted review.
- Duplicate identical rows in the latest response receive no carried review.
- A malformed review clock cannot provide lineage or abort an otherwise valid latest-response projection.
- A source manifest recorded after the requested display date cannot carry a review backward.
- A valid review recorded after the latest capture remains explicitly marked `review_predates_latest_capture: false`. Coverage is date-bounded, with `point_in_time_reconstruction: false` and an explicit limit against intraday knowledge claims.

The added tests also cover changed URL, changed identity, changed metadata, duplicate latest sequence, rejected original bytes, a future response, tied latest capture times and direct plus matched reviews of one row. The implementation returns `AMBIGUOUS_LATEST_CAPTURE` for an unresolved tie rather than selecting a response silently. Original source paths, hashes and capture occurrences remain available in the enclosing snapshot output. Carried links retain review paths, review hashes, original hashes and original acquisition/review clocks. No material provenance loss was found.

This approval concerns the lineage projection and the verified retained-response comparison. It does not validate the economic conclusions of the assisted reviews or certify a complete market census. No repository or source-ledger files were changed during this review.

Evidence: [focused probe receipt](lineage-edge-probes.json) and [actual-response probe receipt](lineage-actual-response-probe.json).

## Final integration addendum

**No blocker in the final one-line workflow integration.** Adding `src/marketlab/intelligence_review_coverage.py` to the existing main-branch push path filter is appropriate because `scripts/build_intelligence_status.py` imports this module and includes its output in persisted status. A byte comparison confirmed that removing precisely this added path restores the previous workflow file. The schedule, jobs, steps, permissions, concurrency, budgets and failure propagation are unchanged.

The only module change since the focused probes is the explicit sentence that attachment URLs are not fetched again by lineage matching. Removing that sentence reproduces the previously reviewed module hash exactly. This clarifies an existing limitation without changing calculations. The review checks the retained original bytes and their custody. It does not certify that an unchanged attachment URL continues to serve those same bytes.

Final reviewed hashes:

- Coverage module: `0d021c10519e417da8e006c177ca5257974caf50a7e42ad9dc20a01f35ab2954`
- Tests, unchanged: `53cc1c17e996c175e4a1c775108a1d6209226f02d9d4814e68dfe8bcca884063`
- Workflow: `d84bd36bbfc74ef3a7dcdd7aea1e174adb47596fe052dd3f359b40d5b85e5cfe`

See [workflow comparison receipt](lineage-workflow-review.json). The change is ready for the parent's code freeze subject to its normal exact-head checks.
