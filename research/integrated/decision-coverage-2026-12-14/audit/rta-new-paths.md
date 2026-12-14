# RTA audit: decision-coverage-2026-12-14

**Required delta: add four source-feasibility artifact paths. Keep all219 trial accounting records unchanged.** No alpha/return outcome or independent market trial was opened by this pass.

## Baseline and proposed accounting

| Measure | Verified baseline | After four source entries |
|---|---:|---:|
| Explicit trial accounting records |219 |219 |
| Source-feasibility result artifacts |79 |83 |
| Total accounted research objects |298 |302 |

The checked-in baseline summary exactly matches `build_rta001_summary(manifest)`. An in-memory append of the four source paths leaves the full trial list and FDR-family summary unchanged. Counts are accounting objects, not independent market trials. No registry or summary was edited by this audit.

## Exact paths requiring registration

Append each following full relative path to `source_feasibility_results`, not `trials`:

- `research/integrated/decision-coverage-2026-12-14/breadth/LANCER-2026-11-06-results-pages.json`: derived source-page extraction.
- `research/integrated/decision-coverage-2026-12-14/breadth/LANCER-2026-11-06-results-receipt.json`: HTTP acquisition receipt.
- `research/integrated/decision-coverage-2026-12-14/breadth/PETRONET-2026-09-30-results-pages.json`: derived source-page extraction.
- `research/integrated/decision-coverage-2026-12-14/breadth/PETRONET-2026-09-30-results-receipt.json`: HTTP acquisition receipt.

These four are the complete current set of unaccounted `research/**/*result*.json` paths. No already-accounted result path is missing. Existing Tega and Elgi result-acquisition receipts from the prior market-transitions packet are already among the79 and must not be registered twice. Other new decision, claims, coverage and source-manifest filenames do not match this gate, and this bounded pass introduces no new outcome-bearing protocol requiring a trial entry.

## Array-wrapper compatibility is now resolved

Initially the two `-pages.json` artifacts were arrays, which the canonical summary script rejects because each source artifact must be a JSON object. The breadth agent has now wrapped both arrays in `pdf-page-text-extraction-v1` objects without renaming or excluding covered paths. I independently reconstructed each original array with its recorded serialization and matched the original SHA256 and byte count. The referenced original PDFs also match their hashes. Both acquisition receipts remain unchanged. All four current files are accepted by the canonical object loader.

PETRONET’s13 extracted text pages are empty. That is retained extraction evidence, not a successful semantic read. The financial review relies on the separately retained visual evidence. Source registration does not promote the extraction into validated financial facts.

The controlling precedents are `docs/research-protocol.md`, the RTA001 classification contract read from the current HEAD Git object, `scripts/validate_rta001_coverage.py`, `scripts/build_rta001_summary.py`, and their coverage tests. The contract places source/timestamp/schema/coverage work without alpha/return outcomes in SOURCE_FEASIBILITY. The existing14December accounting note already uses this list for acquisition receipts. After root updates the explicit registry, rebuild the checked-in summary and run the unchanged coverage gate. Do not alter filename rules, FDR families, p-values or frozen studies.

## Narrow code recheck requested by root

The new HTTP URL classifier correctly treats the NSE `-` marker, blanks, incomplete schemes and plain text as unresolved attachments while preserving the reported value. Five targeted regression cases passed. A fresh read of the actual retained snapshot produced **276 received,19 reviewed,200 unreviewed with URL,57 missing URL and0 review errors**. The denominator reconciles exactly. No material blocker found in this narrow change. Module hash and exact observations are retained in the companion JSON.

## Tega source-scope spot-check

I compared the decision and claims map with the closing disclosure, ICRA and CRISIL pages, and the October allotment original. No material scope overclaim was found in that bounded check. The packet correctly distinguishes pre-closing preference dividend timing from executed legal terms, the seller’s conditional USD120m cap from a current payable, and the October cash subscription from settlement of the ordinary-share put. June management debt definitions and pre-Molycop March cash notes remain unsuitable substitutes for a September instrument/accounting and cash-upstreamability bridge. This spot-check does not certify every approval vote or all11 published originals.

Exact file hashes, baseline summary anchors, reconstruction checks and proposed classification records are in `rta-new-paths.json`.
