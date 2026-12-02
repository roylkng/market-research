# Accounting and packet verification review

Date: 2 December 2026, IST
Reviewer: Rishabh lane author, acting on the separate accounting assignment
Decision: **PASS for dependent artifact accounting and numerical reproduction. No blocking scope error found.**

This review does not create independent market evidence. It checks the explicit accounting addition, preservation of previous research records, and the limited scope of the packet verifier and CI call. The company and global economic reviews remain separate.

## Base and authorized changes

The comparison base is main commit `df3d378da19849a163b5f9f9e3604c302ffcceae`. Before editing, the working manifest was identical to that base. The active branch is `research/global-outlook-20261202`.

Read [the RTA001 contract](../../../RTA001_GLOBAL_RESEARCH_TRIAL_ACCOUNTING_V1.md), its existing manifest, summary builder and coverage validator before classification. Added nine explicit records to [the trial manifest](../../../rta001-trials-v1.json) and rebuilt [the summary](../../../rta001-summary-v1.json). The nine paths below were reviewed individually. Filesystem inventory was used to check coverage, not to infer statistical classifications.

All additions use `SOLVER_STABILITY`, `CALCULATION_OR_REVIEW_ARTIFACT`, the common parent group `INTEGRATED-GLOBAL-20261202`, and contemporaneous calculation accounting. All have null primary support, null nominal and accounting p-values, no FDR family, no opened realized return outcomes, zero independent market-trial increment and zero independent validation-evidence increment.

| Record suffix | Artifact within this packet | Accounting meaning |
|---|---|---|
| `01-CALC` | `outlook/results.json` | Conditional global return, currency and multiple arithmetic |
| `02-CALC` | `pricol/results.json` | Author financed ownership and valuation calculation |
| `03-CALC` | `rishabh/results.json` | Current author v1.3 financed owner-cash calculation |
| `04-CALC` | `global-discovery/results.json` | Bounded earnings, cash-bridge and reverse-requirement diagnostics |
| `05-CALC` | `rishabh/superseded-draft-v1/results.json` | Exact retained initial draft before tax and deposit corrections |
| `06-CALC` | `rishabh/superseded-draft-v1.1/results.json` | Exact retained expanded draft before those corrections |
| `07-CALC` | `rishabh/superseded-draft-v1.2/results.json` | Exact retained draft after tax correction and before the deposit correction |
| `08-CALC` | `reviews/review-results.json` | Separate Pricol reviewer calculations and dependent sensitivities |
| `09-CALC` | `reviews/rishabh-review-results.json` | Separate Rishabh reviewer reproduction and dependent terminal-claim probe |

Every suffix is prefixed by `INTEGRATED-GLOBAL-20261202-`. The first four and last two records are `COMPLETE_NUMERICAL_REPRODUCTION_ONLY`. The three exact retained drafts are `SUPERSEDED_PRE_REVIEW_DRAFT`. The manifest records each result's Git blob SHA and explains its dependence and limitations. All nine hashes were recomputed from current bytes and matched before this review was written.

The Rishabh drafts are retained originals with their calculators, inputs and ledgers. They are not reconstructed substitutes. The Wärtsilä basic-EPS proposal was never an executed model or saved result, so no fictional draft was added for it.

## Preserved invariants

| Measure | Base | After addition | Check |
|---|---:|---:|---|
| Explicit manifest records | 124 | 133 | Nine dependent artifacts appended |
| Previously existing records | 124 | 124 | Every field and record order identical |
| Source-feasibility result artifacts | 77 | 77 | Exact list and order identical |
| Total accounted research objects | 201 | 210 | Arithmetic count only |
| `SOLVER_STABILITY` records | 53 | 62 | Other category counts identical |
| Numerical reproduction result state | 31 | 37 | Six current or review artifacts |
| Superseded draft result state | 20 | 23 | Three preserved drafts |
| Independent market trials added | 0 | 0 | Explicit zero on each new row |
| Independent validation evidence added | 0 | 0 | Explicit zero on each new row |

All manifest fields other than the appended `trials` entries are identical to the base, including the FDR-family definitions, source-feasibility list, backfill notes and capital restriction. The summary's FDR-family objects, nominal-support list, unsupported-primary list and governance conclusion are identical to the base.

The alpha-feature family still has 12 registered records, nine completed adjusted records and three pending or unadjusted records in its inclusive view. Its preregistered sensitivity remains seven completed and five pending or unadjusted records. Both views retain zero significant records under BH, BY, Holm and Bonferroni. The H021 direction family remains two registered, zero completed and two pending records. No p-value or multiplicity outcome changed.

Only six summary fields changed: category counts, explicit record count, result-state counts, total accounted objects, manifest semantic digest and summary semantic digest. The repository-wide `*result*.json` coverage check reports **191 existing and 191 accounted result artifacts**, 133 manifest records, 12 registered AE001 trials and four canonical registered hypotheses. The 210 accounted-object total includes manifest records without a standalone result file, so it is not the result-file count.

At verification time the only tracked changes relative to the base were the two accounting files and the parent's five-line CI addition. No frozen H, PF, HG or AE protocol, source code, test, registry, schedule or prior result file was changed by this assignment. Nothing was staged or committed.

## Executed checks

Created an isolated task virtual environment under the work directory with Python **3.11.18** and PyYAML **6.0.4**. The managed interpreter and project dependencies were not modified.

Executed successfully from the repository root, using that interpreter:

```text
PYTHONPATH=src <task-python-3.11.18> scripts/build_rta001_summary.py
PYTHONPATH=src <task-python-3.11.18> scripts/validate_rta001_coverage.py
```

The coverage result was `coverage_complete: true`, `live_capital_allowed: false` and summary semantic SHA-256 `9ae2eef9ac7b1e51078fbde3703a79204c9c009b2d8e3a29eb2f98956b5e03fc`.

Also executed the packet's [verifier](../verify_packet.py) under its required Python **3.12.14** runtime. It reproduced **nine calculators and 16 result or ledger outputs byte for byte**, including the three superseded drafts and both review calculations. The current ledgers contain 247 Pricol rows, 134 Rishabh rows and 90 global-discovery rows, totaling **471**. It confirmed that the original packet files were unchanged by the run.

This review run used the CI-equivalent mode without `--verify-local-originals`. It checked the declaration of **90 original source records** and recorded **four entries without original custody**. It did not reread or rehash those 90 downloaded originals in this run. The four uncaptured records are the World Bank landing-page response, UN population press-release response, Treasury yield-page response and Schneider share-count capture. The latter was independently read through the web tool during the global review, which is distinct from original-byte custody. The verifier explicitly reports `local_original_hashes_reverified: false` in this mode. Separate source-custody checks are not implied by numerical reproduction.

## Verifier and CI scope

The verifier runs an explicit list of calculators in a temporary copy of this dated packet, compares their outputs with the reviewed bytes, counts ledger rows, and checks the original packet remains unchanged. Its optional original-custody mode verifies byte lengths and SHA-256 values. The CI call does not depend on machine-local original-source paths and does not claim to rehash them.

The CI change consists only of invoking this verifier from the existing assisted-research step. It uses the already configured Python 3.12.14 research interpreter. The older accounting and test runtime remains on Python 3.11, and the existing lint, test, accounting, hypothesis-registry and frozen-research checks remain present. No source acquisition, portfolio change, trading action or statistical promotion is added.

The verifier's published status is `PASS_NUMERICAL_REPRODUCTION_ONLY`, with explicit zero increments for independent market trials and validation evidence. The checks establish reproducibility and accounting coverage. They do not establish that scenario assumptions, commercial claims or future equity returns are correct. No blocking scope error was found.

## File identity at review

| File or digest | SHA-256 |
|---|---|
| Manifest file bytes | `908cb71500a0f602a7e95cdebbe25adc20f1a159961567137f6e5070c3aa35fc` |
| Summary file bytes | `0cf6f72a92414907de7107e41b8b2c49da4651593c4efd4666a3128588974e0b` |
| Manifest semantic digest from summary | `dbdcdd3414c22afecf10ca368eb1ae6735fb10d0a9e4de5cb921a14b47201860` |
| Summary semantic digest | `9ae2eef9ac7b1e51078fbde3703a79204c9c009b2d8e3a29eb2f98956b5e03fc` |
| Packet verifier file bytes | `53747cbe993b6e841e6b15e98bba7bf8b66c2dc6edf7ff49a24b51f978b22bb5` |
| CI workflow file bytes | `aa1ec399b0e0268efde031edff502f35b1de067537ef3e131389fd80d4deddfe` |

File-byte and semantic digests are different measures and are labeled separately. The review and underlying records do not authorize live capital.
