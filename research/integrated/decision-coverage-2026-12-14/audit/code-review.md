# Independent audit: assisted announcement review coverage

**Verdict before fixes: hold publication for the custody and failure-isolation defects below.** This is an implementation review, not investment validation. No repository files were edited. Root has acknowledged the first two findings and is preparing fixes. This report records the code observed before those fixes and does not certify subsequent revisions.

Audited files: `src/marketlab/intelligence_review_coverage.py`, its integration in `scripts/build_intelligence_status.py`, `tests/test_intelligence_review_coverage.py`, and the operating documentation. Exact file hashes are preserved in `probe-results.json`. The coverage module SHA256 was `df50e8931d2ec67d5d3a4906d37cea8f51195371dc02f69386ffebc3c68da09f`.

## Concrete findings and reproductions

| Priority | Finding | Observed reproduction | Required behavior |
|---|---|---|---|
| P1 | A malformed row can abort every status lane. | Add `NaN` metadata to one feed row while preserving the successful receipt/hash. Snapshot insertion occurs before canonical row validation. Final rendering raises uncaught `ChangeError`. A nonempty list in `symbol` separately raises uncaught `TypeError` in distinct-symbol counting. The NaN case also aborts integrated `status.build`. | Validate canonical input before committing snapshot state. Retain usable feed/row custody and explicit row errors without permitting a malformed row to abort independent manifests or status lanes. |
| P1 | Original bytes are not bound to their acquisition URL/clock. | Replace ALPHA's original reference with unrelated nonempty PDF bytes and its correct hash. Keep ALPHA's declared row URL. The review is counted with no errors. No original acquisition receipt is required or inspected. | Require a hashed original acquisition receipt. Compare successful response status, source byte hash, requested URL and capture clock to the row and original reference. This is receipt consistency, not independent source authentication. |
| P2 | An empty review is accepted. | Supply an empty review file with its matching SHA256. Assisted reviewed count remains1. | Reject an empty review record while preserving the source row in backlog. The original is checked for emptiness already. |
| P2 | Missing identity/URL metadata can become an accepted review. | `attchmntFile=' '` is treated as missing in unreviewed rendering but accepted by `_review` because whitespace is truthy. The row becomes reviewed and disappears from the missing-URL count. `seq_id=null` is coerced to `'None'` and accepted. | Validate source scalar types and nonblank URL/identity before review eligibility. Preserve the original source fields and visible issues. Missing URL must remain in the denominator. |
| P2 | A malformed review collection discards a valid feed denominator. | Set `reviews=null` on the otherwise valid feed/receipt fixture. Manifest becomes rejected and snapshot_count becomes0. | Preserve valid received-row denominator even if all review proposals or their container are unusable. Otherwise narrow the documentation's all-valid-feed denominator claim. |
| P2 | One clock contradiction is not checked. | Feed capture11:00UTC, row dissemination11:30, original11:31, review11:32, manifest11:33. Counted as valid review. | Flag dissemination after the capture of a response containing that row. Retain row custody but do not silently certify its clock chain. Also name elapsed time as dissemination-to-review when `exchdisstime` is the actual field. |
| P2 | A legitimate repeated acquisition loses later evidence. | Identical feed bytes captured again at11:04, followed by a distinct11:05 review. The later manifest is rejected solely because the first receipt captured at11:00. | Share one byte denominator but preserve multiple acquisition occurrences. Validate each review against its bound receipt. Distinct successful captures of identical bytes are not inherently contradictory. |
| P2 | Copied paths inflate review-record counts. | Copy identical original and review bytes to new paths with the same reviewer and clocks. Row coverage remains1 but review_records becomes2. | If the intended claim is content-level deduplication, exclude storage paths from the review identity and preserve paths as provenance. Alternatively label the metric as distinct manifest records, not unique reviews. |

The first nine scenarios plus integrated failure are executable in `probe_review_coverage.py`. Results are in `probe-results.json`. Whitespace URL and null sequence reproductions are in `additional-probe-results.json` and their isolated fixtures. All fixtures are under this audit directory.

## Identity, conflicting reviews and generic titles

There is **no current-price or security-master join** in the inspected implementation. Preserve that separation. The output's `isin` is the exchange row's `sm_isin`, not a verified current security identity. Four selected old-feed/current-EQ mismatches reported by the breadth reviewer make this a current disclosure issue. Carry source-row ISIN, document/current-identity evidence and an explicit join-disabled status separately. Do not replace the expected custody ISIN with a newer identifier.

Opposing review records remain side by side, without majority vote or latest-wins selection. That is appropriate. Different snapshots remain non-additive. Generic subjects are currently the exact normalized labels `General Updates` and `Updates`. This is a defined metadata count, not an exhaustive ambiguity or materiality classifier. Routine rows and missing attachments remain visible in the baseline case.

## Validation and integration note

The existing bounded test run passed **24 tests in0.46s** across `test_intelligence_review_coverage.py` and `test_intelligence_status.py`. The independent cases above still reproduced, so passing that suite does not cover these defects.

The previously standalone status script now imports the marketlab package and transitively requests through the news-routing module. A plain `python scripts/build_intelligence_status.py --help` failed with missing marketlab in the default environment. Adding `PYTHONPATH=src` then failed on requests in that environment. The repository verification venv plus `PYTHONPATH=src` works. This is a deployment/documentation dependency check, not proof the established scheduled environment is broken. Ensure the actual entry point uses the declared installed package/dependencies, or keep the metadata routing dependency lightweight.

No pricing, forecasts, source acceptance ledger, frozen study or portfolio action was modified by the reviewed projection or this audit.
