# Independent executable-research review of PR 620

## Scope and decision

Reviewed base artifact head: `e49c5e366e595940c8eb2ee50483571fdcbcc349`.

No material blocker found in the reviewed executable-research scope. The accounting correction has passed independent review. Merge remains conditional on fresh CI on the exact final head. This review does not claim that every statement in the 362-file research change has been independently source-verified.

The review covers the forecast pilot, 100-name scale register and twelve-case supplement, their calculators and scoring controls, the latest four-case verifier, custody of its retained originals, syntax and path portability of all 49 changed executable files, and the new targeted CI step.

## Executed checks

| Check | Observed result |
| --- | --- |
| Supplement regression tests | All 10 existing tests passed. |
| Supplement calculation | Parsed JSON exactly matched the published scorecard. Original register SHA256 pin passed. |
| Frozen pilot wrapper | Passed arithmetic, missing-outcome, synthetic partial-outcome and rejection checks. No observed real outcomes. |
| Frozen scale wrapper | Reproduced 100 baseline rows and three assisted cases. Identity, denominator, missingness and rejection checks passed. No observed real outcomes. |
| Four-case verifier, disposable copy | Four exact model outputs, 24 scenario IRRs, 24 entry values, 24 screen values and 38 packet-local links passed. |
| Exact new CI run block | Passed. All 69 pre-existing files in the four checked packets were byte-preserved. Node output stayed temporary. |
| Changed executable files | Python AST parsing and Node syntax checks passed for all 49 files. No captured absolute workspace path found. |
| Retained-source custody | Rehashed 92 source records with 91 distinct SHA256 values and 210,771,402 unique bytes. No missing file, size mismatch or hash mismatch. |

Local execution used Python 3.12.14 and Node 24.22.3. CI declares Python 3.11 and Node 24, so the remote run remains the final environment check.

## Frozen inputs and inference limits

The supplement keeps the predetermined twelve attempted identities, scope, target period, original error denominators and published information cutoff. It validates source chronology and outcome metadata, retains missing cases, and compares methods on the same observed rows. Real December 2026 outcomes remain absent. These are prospective forecast records, not demonstrated forecasting skill or return alpha.

The older pilot and scale scorers have a disclosed date-validation limitation: their syntactic date checks do not enforce all of the stricter calendar, as-of and units checks now present in the supplement. The supplement README already calls out that limitation. Preserve the original forecast bytes. A later real-outcome evaluation of those older cohorts needs a separately reviewed intake or dated validation correction.

The four-case verifier checks numerical consistency and local references. Its count of retained originals is not proof of independent verification of every source claim. The separate custody review verifies file bytes only. MPS source S19, the AJNR editorial, is correctly marked as web-text-only, with null local bytes and hash, and is excluded from the complete-original manifest.

No acquisition workflow or report generator was replayed against the published packets. The four-case verifier writes a receipt, so both this review and the new CI run it on a disposable copy.

## CI review

The added step addresses the concrete discovery gap: the project's pytest configuration discovers `tests/`, while the supplement's ten tests live under `research/`. It explicitly invokes only the reviewed calculator checks, redirects Node output to `RUNNER_TEMP`, compares the supplement output to the frozen scorecard, and copies the four-case packet before verification.

`actions/setup-node@v7` exists at tag commit `949feb2413d6458794dcd2491c4babbbce0c15c1`. The official README documents Node 24 and the disabled automatic package-cache input used here.

Reviewed local CI file SHA256: `7b7fdd535a0a46b547c366fbdf401e3e31d9c2b4cab1aa33ad33e2bc449b78d9`.

## Accounting manifest review

The nine additions preserve all original 69 trial records, all 77 source-feasibility paths and the family definitions. All six result-artifact blobs and three forecast source blobs match the recorded Git hashes. The duplicate R Systems copy and revised Accelya snapshots retain their parent calculation groups. Every new independent-market-trial and independent-validation-evidence increment is zero.

The existing category contract supports numerical reproducibility under SOLVER_STABILITY, the observed HG009 replay as a retrospective combination diagnostic, and forecast calibration under RISK_MODEL. The replay acknowledges that price outcomes were opened. It does not claim new preregistration or independent evidence. All three forecast records are pending, have zero completed outcomes and null result paths, p-values, support and alpha-family membership.

The pilot's four names are disjoint from the 100-name cohort. All twelve supplement names belong to the original 100 and are disjoint from its first three assisted cases. The manifest correctly groups the scale protocol and supplement under one parent cohort while preserving the pilot's separate normalization.

The final generated summary also passed independent review. Every original family output and both supported/failed lists are exactly unchanged. All category, state and object counts agree with the manifest. Both digests were independently recomputed. The unchanged builder, imported from the exact-head originals with a local left-to-right sum binding, reproduces the entire original summary and the entire new summary. This binding addresses the observed local runtime summation difference and is absent from the repository patch. The final Python 3.11 CI run remains required.

The final manifest accounts for 78 records plus 77 source-feasibility paths, totaling 155 research objects. Those are accounting objects, not independent investment evidence. All 136 result paths from the full, untruncated remote inventory are represented.

- Manifest canonical SHA256: `741768cf679fdeff2ac3f8c6a9ccdc79d89ed8c989722f7fa2b9fe8a1fa5706d`
- Summary canonical SHA256: `2795d00e47d1b9a1f688066b687b163056f916dbf2590a471469640acb8a3266`

## Final bounded approval

Approve the reviewed executable-research, CI and accounting changes subject to fresh CI on the exact final remote head. No remaining material blocker was found within this scope. No production, frozen forecast or published case file was changed by this reviewer.

## Review receipts

- `forecast_runtime_review.json`
- `ci_research_review.json`
- `static_review.json`
- `source_custody_review.json`
- `accounting_manifest_review.json`
- `accounting_summary_review.json`
