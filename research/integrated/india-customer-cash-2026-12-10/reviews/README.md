# Review and execution register

The review separates source evidence, economic judgment, arithmetic agreement and delivery checks. None establishes investment skill or a realized return.

| Case | Independent work | Decision-sensitive finding |
|---|---|---|
| [RateGain](rategain-economic-review.md) | Root checked the original NSE price, visually read lender-form pages and independently reconstructed 24 horizon rows with 288 numeric comparisons. | The ten-year 12% threshold is crossed by a negligible amount. Lower margin and exit valuation matter much more. |
| [Kirloskar Pneumatic](kirloskar-economic-review.md) | Root checked financial sources and rebuilt 130 annual rows using Decimal arithmetic, with 5,326 numerical comparisons. | Staged investment is funded in the annual cases. The large valuation-convention difference is explicit. Required-cash exit treatment has a smaller effect. |
| [Ajanta Pharma](ajanta/README.md) | A separate reviewer checked six reused primary PDFs, visual financial pages and price identity, and rebuilt both author versions. Each review checked 4,785 numeric quantities. | Forfeited capital resolves a false share discrepancy. Liability and capex bounds do not explain the price gap. Success with a retained valuation remains a credible conditional alternative. |

## Numerical custody and accounting

There are **eight successful result-producing executions**: two Ajanta author versions, one Kirloskar author model, one RateGain fixed-receipt sensitivity, two Ajanta independent rebuilds, and one independent rebuild for each of Kirloskar and RateGain. Ajanta also executed a deterministic author verification, recorded separately without creating a new result. Isolated replays are verification activities rather than new research hypotheses or result-producing versions.

Fifteen result-named JSON artifacts are accounted for. Eight correspond to the result-producing executions. Seven are exact archived or inherited source copies. The [execution map](execution-map.json) identifies each object and 22 exact file-copy relationships, including code, inputs and ledgers. The imported December 8 RateGain result is checked against its original repository file, not rerun as a new operating forecast.

Kirloskar's author result contains a runtime timestamp. Replay checks every other JSON field for exact equality and requires exact CSV and Markdown bytes. It does not call the timestamp-varying JSON byte-identical. All other declared result and ledger outputs reproduce exactly. The failed first Kirloskar review preserves its code and its `KeyError: '0.10'` signature, and no result file is expected from it.

The 15 dependent accounting rows bring explicit RTA records from 186 to 201. Existing rows, non-date manifest fields, source-feasibility references and FDR families are preserved. Every new independent market-trial and validation-evidence increment is zero. A review using the same evidence and assumptions is not an independent empirical observation.

## Source custody

The root rehashed **53 original payloads totaling 85,863,522 bytes**, with 48 supporting and five explicitly non-supporting or limited responses. These comprise five common market references, 20 Ajanta responses, 18 Kirloskar sources and ten RateGain responses. Shared price bytes and originals reused by reviewers are counted once. The [custody manifest](../source-custody.json) records actual paths and hashes. Source eligibility is not proof that every issuer assertion is true.

The originals accompany the standalone source archive. Repository-default replay checks numerical and accounting custody, not local publisher originals. The optional originals mode rehashes the actual captured payloads. Visual inspections and economic/source conclusions are described in the individual reviews rather than inferred from passing code.

## Reproduction

Use CPython 3.12.14 for `verify_packet.py`. Default mode replays the eight numerical entrypoints in temporary copies, checks exact archival copies, preserves the failed reviewer signature and validates current accounting coverage. `--originals-root` accepts the captured source directory. `--check-publication-baseline` additionally verifies the dated 186-row accounting prefix and unchanged FDR families. It is a publication-state check, not a requirement that later append-only research stop.

[Verification receipt](verification-receipt.json), [independent publication review](publication-review.md), [publication files](../publication-files.json). CI status belongs to the actual PR head and is checked before merge. A local pass does not substitute for that status.
