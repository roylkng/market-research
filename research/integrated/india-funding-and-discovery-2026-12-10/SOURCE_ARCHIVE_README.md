# India new leads and funding: original-source archive

**Research cutoff: 10 December 2026. Scope: exact source custody, not independent confirmation of every source statement.**

The archive preserves **73 unique original payloads** and **76 source aliases**, totaling **259,874,317 original bytes** before ZIP compression. Byte-identical payloads are stored once by SHA256. Every alias, original repository path and complete lane source record remains in `source-originals.json`.

| Lane | Aliases | New captures | Prior originals reused | Original bytes before cross-lane deduplication |
|---|---:|---:|---:|---:|
| cms | 13 | 7 | 6 | 21,485,322 |
| pricol | 7 | 4 | 3 | 53,439,269 |
| vintage | 27 | 23 | 4 | 99,569,502 |
| discovery | 28 | 27 | 1 | 85,795,074 |
| common_market | 1 | 0 | 1 | 207,425 |

## Contents and interpretation

The ZIP contains two metadata files, `README.md` and `source-originals.json`, plus the original payloads under `originals/<SHA256>/<filename>`. Original PDF, HTML, JSON, XML and the official NSE equity ZIP retain their exact bytes. Extracted text, OCR, screenshots, rendered pages and numerical results are excluded from original-payload counts.

The Vintage wrong-year BSE annual report is retained and explicitly ineligible for FY26 evidence. The correct annual copies remain separate originals because their bytes differ. Prior same-day originals are labeled as reused. A repeated source alias is not a new independent observation.

Source publication dates, reporting periods, original request/capture clocks and later verification clocks are preserved separately. Discovery request timestamps record the start of the request. No download-completion timestamps were recorded there, and none are invented. Prior provenance is retained by exact-hash matches to the earlier packet's source inventory.

Retrieval failures and processing limitations are recorded apart from original payloads. They include resolved web-reader failures, the Vintage issuer-home HTTP 406, unavailable initial Python dependencies, scanned or partially readable documents, render-selection corrections and earlier parser limitations. Successful original retrieval through another route is not relabeled as a failed source download.

## Verification and generation receipt

The builder checks every listed original path, byte count and SHA256 before writing. It excludes derivative file types, rejects unsafe paths, checks PDF signatures and parses JSON. The shared original NSE ZIP receives an internal CRC check. After generation, the builder checks the exact archive member set, all member byte counts and hashes, and ZIP CRCs.

The external `.receipt.json` beside the ZIP records the actual generation start and finish, interpreter, builder hash, input metadata pins, original and archive counts, uncompressed bytes, final ZIP bytes and SHA256, and replay results. The ZIP hash stays outside the ZIP to avoid self-reference. The repository's `source-originals.json` is byte-identical to the inventory embedded in the ZIP.

This verification establishes custody and reproducibility. It does not prove business claims, lender availability, document completeness or that every page was read. Selected inspection scope remains attributed to each lane. The archive generation creates no numerical research output, independent market trial or validation unit.

## Reproduce without overwriting

Run from the repository root with Python 3.12.14. The first generation uses the four current lane manifests and the common market reference. It refuses to overwrite an existing ZIP, receipt, inventory or README.

```bash
python3 research/integrated/india-funding-and-discovery-2026-12-10/build_source_archive.py --output work/india-funding-discovery/deliverables/India_New_Leads_and_Funding_Sources_2026-12-10.zip
```

To replay the preserved inventory and README into a new destination, add `--replay` and choose a new output filename. This uses the preserved metadata bytes and exact original paths, rather than silently regenerating metadata from later edits. Each new archive execution writes a new external receipt.
