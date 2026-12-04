# Packet reproduction and accounting review

Review date: 4 December 2026. Base commit: `01d9fed53ece7a8820837421d003d6688ff8b498`.

**PASS within the stated scope.** The packet's actual inventory contains 13 result artifacts. Each has explicit RTA accounting, including the first Novonesis execution failure and every retained author and reviewer draft. Zero independent market trials, zero independent validation evidence and no capital authority are added.

This review covers reproduction, artifact preservation, source-custody declarations and accounting. The reviewer authored the Geberit case, so this is not represented as an independent economic review of that company. Separate company numerical reviews remain scoped to shared inputs and conditional calculations.

## Reproduction results

The [verifier](../verify_packet.py) requires Python 3.12.14 and uses only the standard library. Every calculator and review script executes in a temporary copy. Archived reviewer scripts are restored to their normal `model/review/independent_review.py` location so relative paths resolve without changing archived bytes.

Default mode checks this packet's immutable core, archive declarations and current repository result coverage. It permits legitimate later changes to other RTA rows, FDR state, source-feasibility accounting and registries. The optional `--check-publication-baseline` switch checks the dated preservation snapshot and was enabled in the final local publication run. It should be omitted from future CI for this historical packet.

| Mode | Byte-identical numerical outputs | Expected failure reproduced | Preserved but not numerically replayed | Original payloads freshly rehashed |
|---|---:|---:|---:|---:|
| Portable default | 11 | 1 | 1 | 0 |
| With actual originals | 12 | 1 | 0 | 61 |

The preserved failure is the first Novonesis execution, which exits with code 1 and `FundingError: 2028: funding shortfall after facility expiry policy`. The replay verifies the failure signature and absence of a generated `results.json`. It does not regenerate the historical failure receipt or convert the failure into a valuation.

The first archived Novonesis reviewer requires the author's `03-before-feed-deferred-reserve` model and four actual original PDFs. Default mode checks its retained script and output hashes, then reports `ARCHIVE_HASHES_CHECKED_NOT_NUMERICALLY_REPLAYED`. Local original mode provides the four verified PDFs and reproduces the exact output. The second archived reviewer has an optional source guard. Its output reproduces without originals, but the embedded historical hash declarations do not become fresh source custody.

| Result inventory | Count | Replay handling |
|---|---:|---|
| Current author results | 2 | Exact result and annual CSV bytes reproduced |
| Geberit author drafts | 3 | Exact result and CSV bytes reproduced |
| Novonesis completed author drafts | 2 | Exact result and CSV bytes reproduced |
| Novonesis initial failure receipt | 1 | Exact inputs and script checked, expected failure reproduced |
| Current reviewer results | 2 | Exact output bytes reproduced without original PDFs |
| Geberit reviewer draft | 1 | Exact output reproduced after restoring normal script location |
| Novonesis reviewer drafts | 2 | One portable, one requires actual originals for exact replay |
| **Total actual result artifacts** | **13** | Every artifact explicitly classified |

Detailed execution receipts are [accounting-portable.json](accounting-portable.json) and [accounting-with-originals.json](accounting-with-originals.json). The preservation baseline is [accounting-baseline.json](accounting-baseline.json). Final file hashes and the canonical coverage receipt are in [accounting-review.json](accounting-review.json).

The first executed wrapper made the dated global baseline check unconditional. Its exact script and two receipts are preserved under `accounting-v1-*`, with mappings and hashes in [accounting-verifier-revisions.json](accounting-verifier-revisions.json). The final wrapper separates that publication check from future CI. No company model, economic assumption or result output changed. These wrapper receipts are administrative verification artifacts, not new numerical model or market trials.

## Accounting and historical preservation

| Measure | Before | After | Interpretation |
|---|---:|---:|---|
| Explicit RTA trial records | 140 | 153 | Thirteen calculation, review or failure-receipt records appended |
| Source-feasibility result paths | 77 | 77 | Values and order unchanged |
| Total accounting objects | 217 | 230 | Administrative object count, not independent trials |
| Actual repository result JSON artifacts | 198 | 211 | Exact coverage by result paths |
| Independent market trials added | 0 | 0 | No realized market outcome introduced |
| Independent validation evidence added | 0 | 0 | Reproduction is not investment validation |

Nineteen trial records have no `result_path`, which explains why the total object count exceeds the number of result files. The new records are four current numerical outputs, five completed author drafts, three reviewer drafts and one initial execution-failure receipt. No new nominal p-value, FDR-family membership or primary-support classification is introduced.

The original 140 trial objects remain identical and in the original order. All 77 source-feasibility paths, existing FDR definitions and summary results, supported and unsupported classifications, and governance declarations are unchanged. The only existing manifest metadata change is its as-of date.

The baseline was checked against the stated Git commit before edits. All **350 selected registry and frozen H, HG, PF and AE protocol artifacts** remain byte-identical. All **198 historical result files** are unchanged against that commit. The **68 existing declared result Git blobs** and **13 new result Git blobs** match the actual files. The new records also retain SHA-256 values.

The canonical repository coverage validator passes with **153 trial records, 211 accounted result files, 12 AE001 registered trial IDs and four canonical hypothesis IDs**. The summary was rebuilt using the repository's existing implementation, Python 3.11.14 and PyYAML 6.0.4. The numerical models separately use pinned Python 3.12.14. Existing accounting code, registries, protocols and company model files were not edited by this review.

## Source scope and counts

| Lane | Public source records | Prior-research records | Captured original payloads |
|---|---:|---:|---:|
| Geberit, including its six customer-evidence sources | 22 | 1 | 16 |
| Novonesis | 26 | 0 | 25 |
| Cooling discovery | 13 | 0 | 11 |
| Customer follow-up | 10 | 0 | 9 |
| **Total** | **71** | **1** | **61** |

The 61 payloads total **140,288,995 bytes**. Local original mode rehashed every payload and checked its declared length. Geberit's six customer-evidence records are already present in its main source ledger and were not counted a second time.

The Novonesis custody count includes one context-only payload and one application shell that do not support the core underwriting claims. Capturing bytes is different from obtaining useful evidence. Source counts do not measure independent observations, verified customer outcomes or investment skill. No new HTTP acquisition is claimed by either verifier mode.

Default mode validates declarations and explicitly reports that no original payloads were rehashed. Current reviewer scripts may carry prior source hashes while remaining portable. Their deterministic output does not imply a new reading or acquisition of those sources.

## Commands

From the repository root, using Python 3.12.14:

```bash
python3.12 research/integrated/delivery-economics-2026-12-04/verify_packet.py
```

For the local publication mode used here, pass a directory containing the four lane directories and their captured payloads, and enable the dated baseline check:

```bash
python3.12 research/integrated/delivery-economics-2026-12-04/verify_packet.py --originals-root /workspace/scratch/7b209a17c4b0/work/delivery-economics-2026-12-04 --check-publication-baseline
```

The verifier can write an optional receipt only to an `accounting-*.json` file directly under this packet's `reviews` directory. It writes no company model, source, archived result or RTA file.

The canonical accounting check is:

```bash
PYTHONPATH=src python scripts/validate_rta001_coverage.py
```

## Limits and actual status

The Geberit funding and investigation gates remain open. Novonesis's adverse funding failure remains explicit. A passed replay does not establish demand, customer savings, legal outcomes, facility availability, future returns or a trading price. No allocation, trade, staging or commit was performed by this reviewer.

Root-level narrative, visual delivery, source-archive packaging and the final staged publication diff are outside this bounded review. Remote full CI remains a publication gate. This receipt does not claim that those later steps have passed.
