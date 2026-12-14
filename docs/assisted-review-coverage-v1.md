# Source-bound assisted announcement coverage

14 December 2026. The existing intelligence status reader now includes
`assisted_announcement_review`, separate from the unchanged CC001 acceptance counts.

## Problem addressed

The evening research packet reviewed seven originals from a 276-row response, but
the operating projection could show neither those completed reviews nor the
remaining row-level work. The automated source summary still reported zero
verified economic events. Those were different measures, not interchangeable
claims of zero research or automatic verification.

The new projection makes each received row visible as an assisted original review,
an unreviewed row with an attachment URL, or a row missing that URL. Missing URLs
need source resolution. The NSE `-` marker and other unusable attachment values remain absent URLs, with the reported value preserved. Available originals need reading. A generic title does not
establish low relevance. Routine metadata is not a reason to discard a row.

## Inputs and binding

Place an `event_review_manifest.json` in a dated integrated packet, using schema
`assisted-announcement-review-manifest-v1`. Its feed reference contains a repository
path, SHA-256 and a similarly bound acquisition receipt. The receipt must identify
the same successful source bytes and actual capture clock.

Each explicit review binds the exact exchange sequence, symbol, ISIN, URL and full
row hash to retained original bytes and a separately hashed review record. It keeps
the source capture time, actual review time, reviewer, research effect and next
observable evidence. Review time must follow both publication and source capture.
No original or review byte is rewritten by the reader.

The original reference also requires a hashed acquisition receipt. Its successful
status, requested URL, byte count, raw SHA-256 and capture clock must match the
retained original and exact feed URL. The review record must be nonempty. An
`identity_note` carries any separately observed security discrepancy. The projection
always reports that it has not verified current security identity or joined prices
and forecasts. Feed identity binding is not corporate-action reconciliation.

The current manifest is a named assisted attestation. A matching PDF and valid
clock do not prove interpretation, source truth, legal identity or independent
review. The existing source-acceptance rules, schedules and frozen studies are
unchanged. No provider is configured or invoked.

## Denominators and corrections

All rows in a valid retained feed remain in that snapshot's denominator, including
routine titles, missing attachments, ambiguous identities and rejected reviews.
Invalid reviews remain errors and cannot remove a row from the backlog. A malformed
manifest stays visible without suppressing independent manifests or status lanes.

Identical feed bytes share one denominator across manifests. Repeated identical
reviews are counted once even when copied to new paths. Separate acquisition
occurrences retain their own receipts and clocks. Different reviews of the same row remain side by side.
They are not combined by majority vote or a latest-wins rule. A new dated review
can explain a correction while preserving the earlier report.

Different response snapshots remain separate. Their counts must not be added as
independent events. A later copy with changed metadata does not silently inherit
an earlier review. The raw-row hash includes all source fields for custody, while
voice summaries and attachment summaries are not interpreted as financial facts.

The existing CC001 routing function supplies only a metadata family. The new reader
does not change that function or its acquisition recipe. It does not rank expected
returns, certify an event as immaterial or infer a company relationship.

## Clock and operating meaning

The existing status command uses an IST calendar date. Manifests recorded after
that date remain `AFTER_AS_OF`. This is a bounded historical display, not a complete
intraday information reconstruction. Dissemination-to-review elapsed time describes
the retained assisted review. It is not exchange delivery latency or a claim that
the assistant monitored the market continuously.

The standard `scripts/build_intelligence_status.py` command discovers these explicit
manifests on its next execution. It writes only the requested derived report outside
the repository. Adding a source-bound assisted count does not change the upstream
CC001 semantic-acceptance count, a forecast record, a portfolio state or a trade.

## Verification

Targeted tests exercise wrong identities and URLs, altered original and review
bytes, inconsistent clocks, missing attachments, generic and routine subjects,
future manifests, repeated snapshots, retained opposing reviews and independent
failure handling. They establish projection integrity. Semantic accuracy and
investment value require separate evidence.
