# Final publication and continuity review

**PASS for the reviewed publication scope. No blocking issue remains.** The review uses base commit `a5feddf110d18e2034e829dd341f11d7d9260883` and branch `research/funded-needs-exploration-20261203`. Exact reviewed files and hashes are recorded in [publication-review.json](publication-review.json).

## Independence and scope

This reviewer authored the Rational case and polished the visual-brief generator. This is therefore a publication, navigation, accounting and source-claim consistency review. It is **not an independent Rational economic review**, a new forecast validation or a second independent market observation. The separate [Rational economic and numerical challenge](../rational/review/review.md) and [Veralto challenge](../veralto/review/README.md) retain their own reviewer scope and limitations.

The authored change set contains the new dated packet plus six existing files: the root entrypoint, current integrated handoff, appended decision journal, CI workflow and two RTA accounting files. No company calculator, input, result, source ledger, staging state or commit was changed by this publication review.

## Consistency checks

| Area | Result |
|---|---|
| Decisions and reference prices | Both cases remain `WAIT_FOR_PRICE_OR_EVIDENCE`. Rational uses EUR 630.50 and Veralto USD 120.05, each with a completed 2 December secondary closing reference and an explicit non-executable-price limitation. |
| Working returns | Rational 1.72% / 5.45% and Veralto 6.30% / 7.12% match the saved five- and ten-year outputs at the displayed precision. Retained-current sensitivities match 9.33% / 9.02% and 9.73% / 8.64%. |
| Terminal conventions | Rational's primary scenarios change the terminal multiple with growth and required-return assumptions. Its working comparison is 20x. Veralto's primary comparison is 25x. Both notes and the visual brief retain the current-multiple alternatives and valuation-dependence warning. |
| Costs and currencies | Rational includes 0.5% entry and exit costs and Veralto 0.25% each. Personal taxes and actual implementation costs are excluded. Quote-currency returns and hypothetical INR translation are distinguished. No 12% hurdle is relabeled as user policy. |
| Financial and customer claims | The overview preserves equipment-plus-workflow versus equipment-only payback, voting attribution versus economic ownership, customer authorization versus payment, and analytical opening cash versus an observed December balance sheet. |
| Research status | Numerical reproduction is not called investment validation. The new leads remain bounded discovery. HF01-HF12 remain prospective and unresolved. No company-specific wait is promoted into an all-market cash recommendation. |

Two compact currency labels in the new overview and appended journal were identified during review and corrected by the root author. No numerical change was required.

## Numerical execution and accounting

The exact CI addition invokes the packet's [verifier](../verify_packet.py) through the existing pinned Python 3.12.14 research runtime. It adds a gate without removing an earlier gate. Executing that verifier during this review passed. Seven declared entrypoints reproduced seven result JSON files and four annual CSVs. Each current company ledger contains 30 rows. Generated outputs remained in temporary copies, and the original packet was unchanged.

The [accounting review](accounting-review.md) remains current against every recorded file hash. Independently comparing the manifest with the review base confirmed that all **133 previous RTA rows remain unchanged and in order**. All 77 source-feasibility entries, backfill notes and FDR-family objects are unchanged. The only summary changes are the expected date, counts and semantic hashes. All seven appended result Git blob identities match their current files.

The final accounting has 140 explicit records, 217 accounted objects and 198 actual and accounted result files. Four new completed reproduction artifacts and three superseded drafts do not add market evidence. New rows have null primary support and p-values, no FDR family, no realized-return outcome and zero independent market-trial or validation-evidence increments. Capital authority remains false.

The Rational v1 reconstruction limitation is retained. Its inputs and numerical result are preserved bytes, but the calculator was restored by reversing recorded patches. Reproduction does not establish independently captured prior script custody. Its generated historical CSV was not archived and is not represented as a preserved original.

## Source custody and final artifacts

The final [source-custody receipt](../source-custody.json) matches the ZIP actually present at review. The archive contains **52 source records and 43 usable originals**, split as Rational 17, Veralto 13, exploration 12 and market context 1. This review independently rehashed all 43 originals and checked their actual lengths. It also rehashed all 107 manifest-listed artifact members, checked the source manifest itself and passed the ZIP CRC check across 108 entries.

The three retained challenge, error and stale payloads and two derived non-support text files remain explicitly excluded from claim support. The nine source records without usable original custody remain identified. Qualified secondary prices and vendor claims are not upgraded to independent corroboration. Missing HTTP retrieval timestamps remain unknown, rather than being replaced with verification times.

The exploration review's earlier 11-original statement is preserved as history. Its append-only addendum freshly verifies the current 12 originals. Both the prior-prefix hash and current complete review hash match. Current source ledgers match the archive snapshots.

The PDF and ZIP hashes and sizes agree across local artifacts, the [delivery receipt](delivery-receipt.json), source custody and [visual review](visual-review.json). The final PDF uses the reviewed generator and current model hashes. All nine final page rasters match the previously inspected preview. The root author additionally inspected final pages 1, 4 and 6. This review does not repeat the remote save operation or claim independent visual authorship. The delivery receipt retains filenames, hashes and success status without private service identifiers.

## Navigation, history and unrelated scope

Relative Markdown paths and heading anchors resolve after adding this review. Existing root and integrated-handoff anchor sets remain present. The prior decision journal is an exact byte prefix of the new file, so the new decision is appended rather than rewritten. Earlier decisions, accounting history and frozen protocols are preserved.

While review was in progress, `origin/main` advanced to `3574fff11ea9b7f4813d9ee815a552db729625c6`. Its six changed prospective source and readiness paths are disjoint from this authored change set. They are outside this review's substantive scope and must remain preserved when integrated. This receipt does not claim that the subsequent merge has already occurred.

`git diff --check` passes. No deletion, unrelated authored modification, new trade authority, portfolio weight, paid service or independent recurring schedule is introduced by this packet. Later edits to reviewed files or numerical artifacts require a new scope check against the hashes in the JSON receipt.

## Staged whitespace clarification

The earlier passing `git diff --check` statement refers to the unstaged diff available at that review point. After all 65 intended files were staged, the full raw `git diff --cached --check` exited with code 2 and reported 124 trailing-whitespace warnings. These are exclusively the standard CRLF line endings in four CSV outputs, with 31 warnings per file and one warning on every line.

Every affected staged line ends in CRLF and has no space or tab before that ending. No other raw warning was identified. Running `git -c core.whitespace=trailing-space,space-before-tab,cr-at-eol diff --cached --check` exited with code 0 and produced no output. The full staged change set therefore passes the whitespace check when standard CRLF endings are recognized.

The JSON receipt records the four CSV paths, byte lengths and SHA-256 identities. Their working-tree bytes match the staged blobs and remain unchanged. This clarification changes only these two review receipts. It does not normalize CSV output or change models, inputs, sources or accounting. No staging or commit was performed by this reviewer. The remote full CI run remains the outstanding publication gate.
