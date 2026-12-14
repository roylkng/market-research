# Source and method audit: 14 December 2026

**Assessment date: 14 December 2026, India time.**

> **Dated correction, 14 December evening IST:** the seven-name 20/60/120-session wording retained below is incorrect. The unchanged original plan specifies **63, 126, 252 and 756 trading sessions, with 252 primary**. The [explicit correction and new observation](../market-transitions-2026-12-14/performance/horizon-label-correction-2026-12-14.md) preserve this earlier report as historical evidence. Its nine-session immaturity conclusion remains valid. Do not reuse its horizon labels.

**Goal:** connect changing market evidence to dated judgments, decisions and observable outcomes. Identify what changed, why it matters and whether our earlier judgment held up.

**Status: `PERSISTENCE_AND_NEWS_VERIFIED_WITH_PARTIAL_INTAKE`.** Recovery is published and recent news acquisition works. Reviewed evidence, complete decision links and mature outcomes remain insufficient to establish stock-selection skill. Prior company dispositions are unchanged.

## What is actually activated

| Component | Verified result | Practical meaning |
|---|---|---|
| Source history | 13 recovered snapshots, 638 unique originals. Active state advanced from `e39eb657` to `fa669703`. | Earlier evidence and its original clocks survive. |
| Implementation | [PR647](https://github.com/roylkng/market-research/pull/647) merged as `6973c831`, with 11 successful workflows. | Recovery, extraction and accountability changes are deployed. |
| First daily run | [49160187783](https://github.com/roylkng/market-research/actions/runs/49160187783) failed overall but persisted child state `a624b15a`. | Useful partial intake was retained and independently checked. |
| First intake | 39 financial originals added. Active period records rose from 831 to 903, all unreviewed. Four planned news items were deferred, with zero news bytes downloaded. | Acquisition increased. Accepted investment evidence did not automatically increase. |
| News ordering repair | [PR648](https://github.com/roylkng/market-research/pull/648) merged as `eae34a49`, with successful current-head CI. | Existing lossless report archiving and checkpoint saving now happen before news admission, as well as afterward. |
| Second daily run | [49161868021](https://github.com/roylkng/market-research/actions/runs/49161868021) persisted `f01a0cc3`. Four news PDFs acquired, 2,249,055 bytes, with no news failures or deferrals. | Persistence and news are verified. Overall workflow still failed because financial intake remains partial. |

The [activation record](source-activation-and-merge.json), [first receipt](runtime/first-run/verification-receipt.json) and [second runtime receipt](runtime/repaired-run/verification-receipt.json) preserve both runs. The second added 39 financial originals and 78 extraction versions. Its 979 active periods remain unreviewed. News published on 12–13 December was captured around 02:19 IST on 14 December. Three readings have quoted passages. EMIL requires manual review. All four remain unreviewed, with zero verified economic events.

The first run exposed an ordering defect. A [retained-state replay](runtime/first-run/news-headroom-replay.json) reduced conservative news admission from **90,221,345 to 56,814,382 bytes**, below the unchanged **83,886,080-byte limit**, after existing archiving and checkpointing. Source hashes and the logical database survived. This closed-state replay excludes transient SQLite WAL. The separate second run establishes actual acquisition. Budgets and acceptance rules were unchanged. UTKARSHBNK's unsupported XBRL context remains excluded and still surfaces the partial-intake failure.

## What improved, and what remains missing

The [method assessment](method-change-assessment.md) identifies three substantive changes.

First, capture, extraction, report generation and publication have separate clocks. Both financial runs processed a **3 November queue first seen on 7 November**. Fresh retrieval demonstrates backlog processing. Four recent news PDFs narrow the coverage gap without establishing comprehensive current-market coverage. The archive-host repair routed 1,681 eligible discovery rows and preserved 227 exclusions. It did not validate company conclusions.

Second, 27 structured files reconcile into 78 dated primary records, with 20 assisted forecasts in a fixed 100-company cohort. Four pilots remain separate. There are 76 records without a mapped source cutoff, 15 without a mapped price date and **zero accepted complete-identity decision-to-forecast links**. Missing metadata requires repair, without proving underlying evidence absent.

Third, recovered originals and superseded judgments remain visible. Later clarification appends an update, preserving what was known earlier and making errors inspectable.

## How earlier companies are performing

The [broader audit](broader_followthrough/broader-followthrough-audit.md) covers **92 symbols and 128 episodes**, ending **10 December**, despite the scorecard's 11 December filename. It has 111 matched reference episodes across 79 symbols and 17 unmatched episodes. The earlier 98-symbol description remains unreconciled.

Assessments include watches, passes, revisions and conditional candidates. Eighty-three reference dates precede the first recorded India date. HDFC Bank's imported reference change is +4.43%, versus −0.93% from its later proxy at the same endpoint. CONTROLPR was withdrawn before its proxy session. CAMS and HDFC Bank have later status changes. These are not a reconstructed purchase history.

Retained official NSE bytes support **11 December closes for all 11 first-positive symbols**, including RateGain ₹647.45, CMS ₹207.81, Pricol ₹632.30 and R Systems ₹270.12. These dated observations do not refresh recommendations. Pricol's original missing outcome remains unchanged. Exact 10 December original bytes were not found, so no new one-session return was calculated. See the [quote record](conditional_quote_observations/conditional-quotes-2026-12-11.md).

The separate seven-name 30 November entry recovery ends 11 December, only nine completed sessions later. Its 20, 60 and 120-session outcomes remain immature. Samples, clocks and provenance must remain separate. A defensible portfolio return or predictive hit rate is not established.

## Shared next questions

The [evidence queue](next-evidence-queue.md) turns recurring company questions into common research tasks. The two retained 13 December reports cleared none of these five conditions.

| Case | Next material evidence |
|---|---|
| Sharda Motor | Restrictions on treasury assets and committed customer-program cash. |
| CMS | Settlement, collection and replacement-spending reconciliation. |
| Pricol | Cash, credit, guarantees and permissions by legal entity. |
| Vintage | Received funding and borrower-specific eligibility against obligations. |
| RateGain | Comparable operating results connecting growth to cash and remaining claims. |

Gulf Oil, Tega and Swaraj extend these questions. IFGL remains a comparator. Vesuvius and Foseco share transaction risk with distinct security terms.

The initial [event-to-question routing](event_routing/first-run-question-routing.md) matched seven new cues across five watched issuers. Two CMS scopes and Tega's subsidiary update became three potential review targets. Four other cues were low relevance. At this triage stage, all were unreviewed and no question was resolved.

## CMS review completed with no promotion

The [two-original CMS review](cms_revision_followthrough/cms-revision-followthrough.md) closes the document-review step. The checked consolidated H1 operating cash of ₹177.255 crore and asset cash payments of ₹149.442 crore repeat the retained case. Separate standalone values are not substituted. Neither filing provides the missing FSS settlement, statutory-to-management spending or named-cohort collection bridge. The prior conditional disposition is explicitly preserved, with zero questions resolved. The exact revision delta remains unknown without preceding same-scope XMLs. This assisted review does not change the automated ledger's unreviewed counts or create a forecast.

## The next decision-to-outcome gate

Extend the completed CMS no-change review into a measurable thesis loop when material evidence arrives: retain the source, establish its identity and clocks, record exactly which assumption changes, and append the resulting dated decision or explicit no-change judgment. Link an identified forecast, target and horizon before observing its outcome. Evaluate mature results with eligible entry conventions, benchmarks and relevant corporate actions, retaining withdrawals and missing outcomes.

Track completed evidence-to-decision links, publication-to-review latency, overdue reviews, forecast coverage and mature forecast error. The next proof is a reviewable decision whose subsequent outcome teaches us something.

The later CMS review also has a [common flat decision record](cms_revision_followthrough/decision.json). The existing reader parses it without a new adapter, preserving its source cutoff, quote date and no-change disposition. It appends one record to the retained 78-record, 27-file snapshot. The combined scope is 79 records across 28 named files, with no new forecast link. The original snapshot and its counts are unchanged.

## Reproduce and inspect

The [runtime provenance map](runtime/provenance-map.md) resolves original receipt paths, exact Git-state locations and intentionally omitted large containers. Verification receipts remain byte-identical. The generated brief is self-contained. Its [render validation](brief-validation.json) checks source fingerprints, arithmetic, structured counts, HTML structure and JavaScript behavior. A pixel-level browser render was unavailable and is not claimed.

Run from this packet directory:

```bash
python render_brief.py --receipt activation-receipt.json --queue next-evidence-queue.json --prices inputs/seven-name-price-followthrough.json --status inputs/decision-forecast-status.json --broader-audit broader_followthrough/broader-followthrough-audit.json --quotes conditional_quote_observations/conditional-quotes-2026-12-11.json --output Investment_Intelligence_2026-12-14.html
```
