# RTA001 accounting integration

Review date: 8 December 2026. Scope: two executed dependent numerical artifacts, their identity and global accounting. This is not an investment-outcome review.

| Added artifact | Actual new executions | Independent market trials | Independent validation increment |
|---|---:|---:|---:|
| [Price-only sensitivity](../price/results.json) | 1 author execution | 0 | 0 |
| [Independent arithmetic review](price-review-results.json) | 1 reviewer execution | 0 | 0 |

The reviewer directly checked six Pricol discounted-cash identities and three CCL reverse-cash identities. These checks belong to one review execution. There was no author replay, new operating scenario or retained replay copy. Security identity, completed closing prices and copied price rows were checked against original NSE ZIP bytes. The review does not supply independent economic or future-return validation.

Both records use the existing `SOLVER_STABILITY` category and contemporaneous dependent-calculation convention. Return outcomes remain unopened. Primary support, nominal p-values, FDR-accounting p-values and family membership are null. The entries carry exact SHA-256 and Git blob identities.

## Preservation

The baseline registry SHA-256 was `0764d270c06c4a3beb2905f75730157ec18582a1e32618b57e430f26f51ea700`.

All 174 existing records retain their contents, serialized record bytes and order. Every other manifest field, including the 77 source-feasibility records, existing FDR families and live-capital restriction, is unchanged. The date was already 8 December. The append produces 176 explicit records and 253 total accounted research objects, including 105 `SOLVER_STABILITY` records.

The [machine-readable receipt](accounting-receipt.json) records exact before/after manifest and summary hashes, the old-prefix hash, artifact hashes, commands, exit codes and coverage. The registry diff contains only the two appended records.

## Build and coverage

The repository summary builder and coverage validator both completed successfully. Coverage accounts for **234 of 234** result artifacts, with no missing or duplicate paths. Existing FDR family outputs are exactly unchanged. No company model, frozen protocol or return outcome was rerun or modified.

The final accounting build uses CPython **3.11.18**, matching the existing RTA workflow's Python 3.11 series. Initial builds under 3.12.16 and 3.12.14 produced two final-digit differences in historical Benjamini–Yekutieli q-values. Those builds were rejected for final publication. The receipt preserves the runtime mismatch and its resolution. No statistical input or algorithm was patched.

Use Python 3.11 for these accounting commands:

```bash
PYTHONPATH=src python3 scripts/build_rta001_summary.py
PYTHONPATH=src python3 scripts/validate_rta001_coverage.py
```

The summary-runtime checks are bookkeeping verification, with no additional investment trials or valuation executions. Root review of the exact registry diff remains separate from this author integration.
