# India capital choices: original sources

**Source observation date: 10 December 2026.** This bundle preserves 40 original payloads totaling 106,989,628 uncompressed bytes. It contains the original files, `source-originals.json`, and this README. It contains no financial-model output, extracted text, rendered page images or runtime dependencies.

| Source group | Original files | Original bytes |
|---|---:|---:|
| CCL | 7 | 36,755,306 |
| CMS | 15 | 21,738,448 |
| Competition and Vintage Coffee | 7 | 12,447,725 |
| Official market files | 2 | 223,262 |
| Pricol | 9 | 35,824,887 |
| **Total** | **40** | **106,989,628** |

## How to read the manifest

Each `originals[]` record identifies its path relative to the originals root, ZIP member name, actual byte count and SHA-256. The inventory assembly read and rehashed every original and matched the applicable capture receipts. It also performed a bounded format check, such as a JSON parse, a PDF signature check or a ZIP CRC check. A structural check does not establish the truth of a financial claim.

The 60 source aliases preserve the different source IDs, URLs, dates and capture labels associated with these 40 payloads. A shared physical path appears only once in the archive. Identical contents at different source paths remain separate requests. For example, identical empty exchange responses do not become independent economic evidence.

`capture_state` describes retained bytes. `inspection_records` separately records what a lane author or integrator actually inspected, with an evidence reference and limitations. Historical capture labels that said inspection was pending remain in the aliases. Later selected-page or selected-text inspection is recorded separately. The inventory does not upgrade every captured file to a fully verified document.

Source publication dates, reporting periods and acquisition timestamps are different fields. A freshly retrieved historical filing is still a historical observation. An empty response to a bounded exchange query does not certify the completeness of all company disclosures.

## Retrieval and processing limits

Two failed acquisition events have no payload in this archive:

- The LDC and Instanta release returned HTTP 403 to the direct request. Publisher text was inspected through web retrieval, but original publisher bytes were not retained.
- An optional historical CMS buyback-extinguishment document timed out. The separately retained June allotment filing supplies the share bridge used by the case.

The manifest keeps these retrieval failures separate from seven processing-failure records. Those include the corrected market selectors, unsuccessful web-reader routes and CMS parsing or metadata-helper failures. They do not invalidate the successfully retained payloads. Twenty-six extracted-text or rendered-PNG derivatives were identified and rehashed for classification, but their 6,670,208 bytes are excluded from original counts and archive members.

The bundle covers this session's captured sources. It does not claim custody of every older source referenced by the historical research notes. Issuer statements, rating premises, supplier marketing and prospective scenarios retain their respective limits even when exact source bytes are available.

## Rebuild and verify

From the research packet, run:

```bash
python3.12 build_source_archive.py \
  --originals-root /path/to/originals \
  --output /path/to/India_Capital_Choices_Sources_2026-12-10.zip
```

The builder reads `source-originals.json` and `SOURCE_ARCHIVE_README.md` beside itself by default. Optional `--manifest` and `--readme` arguments permit other explicit locations. It requires every original byte count and hash to match before packaging. It then checks the finished ZIP's exact member set, member counts, uncompressed bytes, CRCs and SHA-256 hashes. The ZIP has 42 members: 40 original payloads and two metadata files. It uses fixed member timestamps and deterministic ordering.

The builder refuses to overwrite an existing ZIP or receipt. Its sibling `.receipt.json` records the archive hash, source and metadata counts, metadata hashes, runtime and validation result. That is a custody receipt, not a numerical research result or an additional market trial. This bundle does not execute or modify a financial model.
