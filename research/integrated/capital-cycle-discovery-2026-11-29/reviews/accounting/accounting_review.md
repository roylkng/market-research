# TCI accounting review

Baseline: merged commit `39fbe55f3d3c4b02904e67c964a1268fb211e281`.  
Status: local manifest and summary complete. New-PR native CI remains required.

## Sole added record

`INTEGRATED-TCI-20261129-CALC` accounts for:

`research/integrated/capital-cycle-discovery-2026-11-29/tci_results.json`

Category: `SOLVER_STABILITY`, consistent with the existing contract's numerical reproducibility scope.

Registration mode: `CONTEMPORANEOUS_VALUATION_CALCULATION_ACCOUNTING`. The result artifact and its accounting record are intended to be published together. The underlying funded valuation is retrospective research. Scientific preregistration is explicitly false. Primary support, scalar p-values and FDR-family membership are null. Independent market-trial and independent validation-evidence increments are zero.

The row groups the calculations under `INTEGRATED-TCI-20261129` and references `tci.md`, which now exists. The top-level security field is anchored to `NSE:TCI / INE688A01022`.

The author confirmed the final result freeze after adding an explicit PAT/P/E comparability limitation to the narrative. Result bytes were not regenerated.

## Frozen result

- Bytes: 188,529
- Git blob SHA1: `a15c1022e44f60d66dc8dcd6f9edb8ed05dccc9d`
- File SHA256: `e9c82fdb845c29ef18e6fa0072f22915651157e6ed2c3db3464c2ab0db54972d`

## Diff and invariants

- Manifest: 28 added lines, no deleted lines. All 78 previous records, 77 source-feasibility paths, other top-level fields and FDR definitions are unchanged.
- Summary: six field replacements. Accounting rows 78 to 79, solver-category records 7 to 8, numerical-reproduction records 5 to 6, total research objects 155 to 156, and updated manifest/summary digests.
- All existing family outputs and support classifications remain exactly equal.
- Remote merged-tree inventory plus the sole new result path gives 137 accounted result artifacts, with no duplicate or missing path.
- All 12 AE001 registrations and four canonical hypothesis IDs remain covered.

## Reproduction

Executed successfully:

```bash
python3 /workspace/scratch/cf8910f564c4/review_receipts/tci_accounting/verify_tci_accounting.py --check-summary
```

The private harness verifies the unchanged source files against the merged Git tree, reproduces the entire current baseline summary with Python 3.11 sequential-float-sum semantics, then builds and compares the new summary. No production implementation was changed.

The local snapshot contains seven result artifacts, so this is not a claim that the full-checkout CLI was executed locally. Native CI must validate the full repository.

## Digests

| Item | Digest |
|---|---|
| Canonical manifest SHA256 | `fbee149b6a5e67fe0af1d465dce0dcbcc739289c5a7fc086c8f071acb3ae9b71` |
| Canonical summary SHA256 | `b2224689c4b79a2f3029a5ac205bb0775d559799321fc6aebe58ad8a1a5613fa` |
| Manifest Git blob SHA1 | `a5d8958d3a54108f2337e44c1600440d1add8ce4` |
| Summary Git blob SHA1 | `390ba62d18fe91e1665c0f968abc5a90fd8e70ec` |

The exact patch is in `accounting.patch` and the machine-readable checks are in `verification_report.json`. No remote mutation was performed.
