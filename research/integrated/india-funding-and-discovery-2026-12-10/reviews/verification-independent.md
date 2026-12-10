# Independent semantic review of packet verification

**10 December 2026. Reviewer: india_fresh_discovery, independent of the verifier author. Verdict: PASS within the declared reproduction and custody scope.**

I reviewed the verifier, its frozen specification, the omitted source-I/O blocks in the original review programs, and all three retained verification receipts. I found no mechanism that converts a numerical mismatch into success. I did not run another economic model or another verifier test.

The specification's actual filename is `verification-pins.json`, rather than the provisional `verification-spec.json` name used in the task description.

## Exact artifacts reviewed

| Artifact | SHA-256 |
|---|---|
| Final `verify_packet.py` | `4e70620dae79512c3f7d1e152393a0fa950185d04c22954dcafb41127fbd95e6` |
| Frozen `verification-pins.json` | `572ed0dc15a6e14b26b88eed7d1f384b853994a362d7dc02fa240526d21e75fc` |
| Earlier verifier, retained unchanged in the verification history | `80967250c869324f11020d160effb5af17b47134ac9cb025b4169e406d8f6895` |
| Final default receipt `attempt-v003.json` | `beac987244989adb5b1ed17a30c4bbbcff0e78718c403dfc3cebcd3f1732c40b` |
| Earlier optional-custody receipt `attempt-v002.json` | `f1dbbbe733395a87a030ec616c965b75b4016c728209142b7e60a7a37372c6c3` |
| Earlier default receipt `attempt-v001.json` | `e4969b2968a79a1d212bdd05a018e0c4f68bc6882f6d66dc27182fe22f2a6359` |

The only requested correction was to enforce the stated CPython implementation as well as version3.12.14. The final code checks both, records `python_implementation`, and checks the specification's runtime value. I inspected the exact before/after diff. It changes no adapter, numerical statement, output comparison or source verification logic. The original implementation was recovered by reversing those three edits and its bytes match both earlier receipts' pre-existing hash. [Implementation history](verification/implementation-history.json) preserves this provenance and the archival snapshots.

Runtime identity here means CPython implementation and version, with the build text recorded. It does not claim a hash-identical interpreter binary across machines. Numerical byte comparison remains an additional reproduction gate.

## All eight arithmetic attempts remain represented

| Attempt class | Included executions | Expected result |
|---|---|---|
| Author | Vintagev001, discoveryv001, discoveryv002, Pricolv001 | Four successful reproductions |
| Independent review | Vintagev001, discoveryv002, Pricolv001 | Three successful numerical reproductions |
| Failed independent attempt | Discoveryv001 | Its original failure must recur |

The verifier requires eight unique run entries and equality between their result-path inventory and every `results.json` in the packet. It checks62 pinned files,63 receipt declarations, author pins and exact archived copies. Persistent pins are checked again after temporary replays.

Discovery's failed attempt remains a failure record with exit1, no complete numerical results and an empty annual ledger. Its replay must raise **AssertionError at line99 on `assert selected - release == ex_wc`**, and must not emit complete result or ledger files. A different failure, unexpected success or missing assertion does not pass. This preserves the original source-rounding boundary rather than disguising the first attempt as successful.

## Adapter boundary and comparisons

The adapters compile a temporary in-memory AST from hash-pinned original program bytes. They do not alter the frozen files.

| Adapter | Omitted original lines | What is omitted | What remains |
|---|---:|---|---|
| Discoveryv001/v002 | 54–78 | Source-file hashing and reading the original NSE ZIP | All financial formulas, strict or rounded cash identity, market-row identity/close/volume/turnover checks, annual arithmetic, author comparisons and failure assertions |
| Pricolv001 | 66–85 | Source-payload hashing and parsing/checking original market rows | All39 numerical comparisons, five accounting identities, tolerances, errors, author byte pins and status logic |

The exact removed AST hashes and line bounds are checked against the specification. Discovery receives pinned cached market rows. Pricol's two retained prices are checked separately against the pinned common market reference. These are explicitly retained observations, not fresh market reads.

Successful numerical outputs must be byte-identical, except for the Pricol result's two declared custody arrays, `source_originals_rehashed` and `reference_prices`. The generated arrays must be empty, their retained counterparts must contain20 and2 entries, and the remaining JSON must be exactly equal. Numerical values, comparison outcomes, error lists and status are not normalized away. Discovery's generated source-hash list must likewise be empty and its generated receipt must report zero original rehashes and zero comparison failures.

## Original-byte and archive honesty

Default verification reports zero actual original paths hashed and no actual archive check. It validates retained declarations and cached observations. The source manifests and earlier provenance inventory remain checked dependencies, so the default is a repository verifier without scratch originals, not a standalone script requiring no supporting files.

The preserved optional attempt used `--originals` and `--archive`. It checked73 actual original paths and all75 members of the exact173,032,746-byte ZIP, including CRC, member set, sizes and hashes. That receipt belongs to the earlier verifier implementation, whose optional-custody logic is unchanged in the final version. The final default attempt does not borrow those actual-read counts or claim to repeat that optional check.

The source archive hash is `69bfce3503ca15622e47d96c1566afd2d6791b8b3d6b12c880224639cee8fd35`. Source semantic review remains false in both modes. Numerical reproducibility and byte custody do not establish economic truth, funding availability, calibrated investment performance or new independent market-validation units.

## Residual limits

All three verification attempts are retained separately. The failed arithmetic attempt is preserved separately from these verifier attempts. No frozen company case, author run, independent arithmetic review or source manifest was changed by this audit. The review approves the verifier's bounded semantics and the exact final hashes above. It does not create another investment decision or authorize capital.
