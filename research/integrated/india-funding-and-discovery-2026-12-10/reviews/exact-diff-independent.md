# Independent review of the frozen publication diff

**Result: PASS within the scope below. CI on the published head and merge remain pending.** No material discrepancy was found in the frozen content. This review does not establish investment validity, a fully funded forecast, calibrated probabilities or permission to allocate live capital.

Reviewer: `/root/vintage_funding_case`. Review date: 10 December 2026. Final content and local publication artifact recheck: `2026-12-10T17:21:21.635747+00:00`.

## Exact content reviewed

| Identity | Frozen value |
|---|---|
| Base commit | `97f68225b9eb8a9367f3faee57ca3210f42fba7a` |
| Staged tree | `a74f8bbc115c373c408329c992fc5fd6575fb932` |
| Canonical content manifest SHA256 | `103e32aee88f028bd4e3982c9072dc72c5572f584db425750ae882c883358718` |
| Reviewed paths | 108, comprising 103 new packet files and five shared files |

The canonical digest is SHA256 of the fingerprint's `files` array encoded with sorted JSON keys and separators `(',', ':')`. I independently checked the complete path set, every staged blob's size, SHA256, Git blob SHA1 and file mode, and equality of each working file with its staged blob. The final recheck confirmed the same base, staged tree and all 108 file contents. [Snapshot pins and checks](exact-diff-pins.json) preserve the reviewed identity.

The five shared files are `.github/workflows/ci.yml`, `research/integrated/README.md`, `research/integrated/decision-journal.md`, `research/rta001-summary-v1.json` and `research/rta001-trials-v1.json`. There are no staged scratch originals or binary deliverables. This note and its snapshot pins are additional review outputs written **after** the 108-file freeze. They are not represented as part of that frozen tree. I did not stage or alter any reviewed file.

## Preservation and execution accounting

The prior decision journal's entire 135,380-byte prefix is unchanged. All 210 prior registry objects are exactly preserved in order. Registry keys outside `trials`, including the FDR configuration and live-capital boundary, are unchanged. The summary's existing FDR families are unchanged.

The eight appended rows match all eight result artifacts in the new packet, including their staged result SHA256 and Git blob SHA1. These include four author attempts, three completed independent arithmetic reconstructions and the failed first independent discovery attempt. The superseded discovery author draft and failed reconstruction remain visible. No attempt was erased or promoted into independent market validation. New rows carry zero independent market or validation increments and no calibrated p-value or FDR claim.

The accounting gate history is retained truthfully:

| Attempt | Result |
|---|---|
| `PYTHONPATH=src python3 scripts/validate_rta001_coverage.py`, system CPython 3.12.16 | Failed the summary identity check. Two existing BY q-values differed only at floating-point rounding precision, which also changed the derived summary hash. No content was changed. |
| `PYTHONPATH=src work/india-capacity-value/rta-venv/bin/python scripts/validate_rta001_coverage.py --repo-root .`, CPython 3.11.18 | Passed with **218 explicit records and 276 of 276 result artifacts accounted for**, `coverage_complete=true` and `live_capital_allowed=false`. |

The passing summary SHA256 is `eadfb7809a4902d3e89e12a14b6697e846e11ee01c9eb6638896ebf9c34b7a2a`. The failed wrong-runtime gate is a review event, not an additional financial-model execution. CI already separates Python 3.11 accounting from CPython 3.12.14 research reproduction.

## CI, final verifier and retained receipts

The workflow diff adds exactly five lines to invoke this packet's `verify_packet.py` with `sys.executable` and `check=True` inside the existing CPython 3.12.14 research block. The existing Python 3.11 accounting/test setup and research interpreter assertion remain intact. The addition changes no schedules, secrets, other protocol gates or live-capital authority.

I read the complete final verifier, its specification and the independent verifier review. The final verifier SHA256 is `4e70620dae79512c3f7d1e152393a0fa950185d04c22954dcafb41127fbd95e6`. The specification SHA256 is `572ed0dc15a6e14b26b88eed7d1f384b853994a362d7dc02fa240526d21e75fc`. All 62 declared pinned files and the declared archival copies match their recorded bytes and hashes. The specification's eight unique attempt paths match the complete result inventory.

The verifier requires the specified CPython implementation and version. Temporary replay adaptations remove only pinned source-I/O blocks and retain the financial calculations and assertions. The failed discovery attempt must fail at its identified source-rounding assertion, not merely fail somewhere. Successful financial outputs must match retained results under the declared comparison rules. Pricol's two custody-only array exclusions are explicit and bounded. Replays do not overwrite historical attempts.

The retained verifier receipts distinguish the earlier implementation's portable and optional source/archive checks from the final implementation's portable check. The final implementation receipt identifies the final code hash and explicit runtime. Optional custody receipt evidence covers 73 actual original paths and the 75-member archive, including hashes and CRC. Portable mode does not claim it reread originals. The recovered earlier implementation is labelled reconstructed provenance, not a new historical execution. [Independent verifier review](verification-independent.md) and [implementation history](verification/implementation-history.json) explain these boundaries. I did not add optional numerical replays during this exact-diff review.

## Economic and source consistency

The integrated README, review index, final six-page local PDF and shared handoff preserve the conclusions and limits from the completed [discovery](discovery-independent.md), [Vintage](vintage-independent.md), [Pricol](pricol-independent.md) and [integration](integration-independent.md) reviews.

Sharda is a research priority with an unresolved treasury discrepancy and a growth-funding boundary. Treasury and retained cash are credited only if still unspent after funding growth. Its historical cash diagnostic is not a forward owner-cash forecast, and HEDA receives no unsupported free value. The 18% H1 and 27% Q2 value-added shares retain their distinct periods. Stylam's possible borrowing classification remains a cash-quality question, not proved fraud. Shivalik's current source evidence does not establish an unobserved new reporting perimeter or completed CFO handover. Pending corporate actions are not applied to the dated prices and share counts.

Vintage's issued shares, known warrants, cash already spent and prospective exercise receipts remain separate. Its funding sensitivity labels operating cash, working capital and reserve assumptions explicitly. Reverse economics require distributable owner cash after funding, reinvestment and obligations. Additional equity would change the known-warrant-only denominator. Pricol's guarantee authorization and scheme language do not establish cash receipt, lender commitment or a funded post-split forecast. CMS's existing numerical return cases remain conditional and unchanged. No new source ID, unit conversion or summary conclusion contradicts the reviewed underlying evidence.

## Links and publication receipts

I checked 95 local-link occurrences across 23 new packet Markdown files and the added shared Markdown lines. No local target is missing. Display mathematics and fenced code were excluded from link parsing. The 41 external targets were inventoried, not represented as newly tested remote availability.

The local PDF and source archive were independently rehashed against the frozen [publication metadata](../publication-artifacts.json):

| Artifact | Local bytes | Local SHA256 |
|---|---:|---|
| Six-page PDF | 61,928 | `045b0bac8db29fcb6ddebe59c7f1a25e8397af74d943f77e2ff73dd301f1dde3` |
| Original source archive | 173,032,746 | `69bfce3503ca15622e47d96c1566afd2d6791b8b3d6b12c880224639cee8fd35` |

Both local files match. Publication metadata records save responses without claiming independently verified remote byte identity. In particular, the returned PDF size is 86,897 bytes, different from the inspected local PDF. That transformation is disclosed. The source archive records 76 aliases deduplicated to 73 original payloads, plus inventory and readme members. Custody checks are not presented as semantic validation of every issuer claim.

The retained publication checks disclose initial PDF/presentation corrections, the early missing-`PYTHONPATH` accounting failure and the three CRLF CSV whitespace warnings. Their command-scoped CRLF-aware check is recorded as passing without rewriting historical CSV bytes. This review adds the separate wrong-runtime accounting failure above. CI completion and merge completion must be established later against the actual published head, not inferred from these local checks.
