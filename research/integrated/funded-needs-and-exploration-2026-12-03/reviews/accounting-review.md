# Accounting and reproduction review

**PASS for numerical reproduction and complete artifact accounting.** Reviewed against base commit `a5feddf110d18e2034e829dd341f11d7d9260883` on `research/funded-needs-exploration-20261203`. This receipt covers the files and hashes in [accounting-review.json](accounting-review.json). It does not certify later publication additions, the business assumptions or future returns.

## Reproduction

[verify_packet.py](../verify_packet.py) declares seven entrypoints: the Rational and Veralto author calculators, their two independent numerical reviews, Rational's retained v1 result and Veralto's two retained draft results. It uses **Python 3.12.14**, deletes each generated target in a temporary copy, executes the explicit script and compares complete output bytes with the saved artifact. The original packet remains unchanged.

Both default reproduction and the explicit source-original mode passed. **Seven saved result JSON files and four annual CSVs reproduce byte for byte.** Each current company ledger has 30 rows. The Rational numerical reviewer additionally runs two isolated author-code comparisons internally. The seven-entrypoint count is not a count of independent observations or market trials.

Legacy mappings are explicit: Rational v1 and Veralto's initial executed calculator generate `model-output.json`, which is compared with their retained `model-results.json`. Rational's v1 script also generates a temporary annual CSV, but no archived prior CSV exists. Its bytes are therefore not claimed to have been preserved. The Rational v1 input and result bytes are retained. Its calculator was reconstructed by reversing recorded patches, so reproduction does not establish exact prior calculator custody. Both Veralto draft bundles match their original provenance records.

The separate original-source mode rehashed **42 retained files across 48 source records**: Rational 17 of 19, Veralto 13 of 15 and exploration 12 of 14. Six records explicitly lack original-byte custody. Default reproduction checks manifests and static review receipts without claiming a new source-original rehash. Hashes establish byte identity, not economic truth or independent corroboration. Detailed execution output is in [accounting-reproduction.json](accounting-reproduction.json).

## RTA001

Exactly seven records were appended: two current author outputs, two dependent reviewer outputs and three superseded numerical drafts. All **133 prior records remain unchanged and in order**. The 77 source-feasibility entries, all FDR-family objects, supported/unsupported primary lists and governance conclusion remain unchanged. New rows have null primary support and p-values, no FDR family, no realized return outcome and zero independent market-trial and validation-evidence increments.

| Accounting measure | Before | After |
|---|---:|---:|
| Explicit manifest records | 133 | **140** |
| Total accounted objects | 210 | **217** |
| Actual and accounted result files | 191 | **198** |
| SOLVER_STABILITY records | 62 | **69** |
| Complete numerical-reproduction states | 37 | **41** |
| Superseded draft states | 23 | **26** |
| Source-feasibility records | 77 | **77** |

These are accounting counts. They do not enlarge the independent market-evidence set. The as-of date advances to 3 December. Only the expected counts and semantic hashes change in the rebuilt summary.

The summary was rebuilt with **Python 3.11.14 and PyYAML 6.0.4** through the designated accounting runtime. Coverage passes with 198 actual files and 198 uniquely accounted paths. All seven new Git blob identities were separately checked because the summary builder does not validate that field. `git diff --check` passes.

Exact commands, result paths, source counts, old-record preservation checks and reviewed hashes are retained in the JSON receipt. No CI, journal, current entrypoint, packet README, registry or frozen-protocol edit was made by this review. This agent did not stage or commit changes.
