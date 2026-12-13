# 13 December: connect the existing research and evaluation loops

## Judgment

The project has substantial source, identity, discovery and prospective-evaluation machinery. Current assisted company research is not consistently connected to that machinery. Keep the evidence discipline and completed cases, repair source persistence and reconcile current decision and outcome records. Another general architecture is not the next investment deliverable.

Audit baseline: main `abc293cdabb8194a06714328b240051df8c31650`. CC001 state was separately inspected at `e39eb657820693887257664f8573b32c8671a4d2`. This is a process review, not a new stock recommendation or current whole-market valuation.

## Material observations

| Existing component | Observation | Implication |
|---|---|---|
| Source census | 2,319 EQ identities as of 1 October | A broad source foundation exists. This is not current coverage. |
| CC001 financial state | Last saved 26 November 23:22 UTC, or 27 November 04:52 IST. 218 issuers and 754 active period records, all UNREVIEWED in this lane. | Separate assisted reviews have not reconciled these flags. |
| CC001 persistence | 134,120,074 expanded bytes against 134,217,728-byte cap. Only 97,654 bytes remain. The inspected 12 December run fails during checkpoint save. | An actual operating blocker, while other research channels continue. |
| Prospective experiments | The 13 December health record contains active T004 and T012 experiments and independent source/maturity limitations. | A failed company-feed lane does not mean all experiments stopped. |
| Earnings forecasts | 100 unique baseline identities, 38 reported accounting-driver comparators, 15 distinct issued assisted forecasts inside the cohort. Four pilot forecasts are separate. | The target period ends 31 December, so target-quarter actuals are not due yet. |
| Seven-name comparison | The 27 November record retains null entry marks. | Starting evidence is overdue even though investment outcomes are immature. |
| Analyst and fund loop | One DEVELOPMENT analyst example. PF001 has zero open or closed stock positions through 11 December. | The recent assisted cases do not demonstrate stock-selection skill through this book. |

Evidence: [failed run 48946025535](https://github.com/roylkng/market-research/actions/runs/48946025535), job 150541928120. The [source census](../../ss001-d001-result-v1.json), [prospective health](../../prospective/health/latest.json), [forecast cohort](../forecast-scale-2026-11-27/forecast_register.json), [supplement](../forecast-supplement-2026-11-28/forecast_register.json), [forward comparison](../convergence-audit-2026-11-27.json) and [paper-fund state](../../paper-funds/PF001/prospective-validation-state.json) retain their own clocks and denominators.

The [10 November review](../../../docs/investment-approach-review-2026-11-10.md) moved effort from engineering toward underwriting. The [27 November convergence audit](../convergence-audit-2026-11-27.md) already identified the feedback gap. Complete those connections rather than declare another architecture.

## Read-only implementation

[`scripts/build_intelligence_status.py`](../../../scripts/build_intelligence_status.py) reads retained states and emits one derived JSON report outside the repository. It performs no acquisition, source acceptance, investment scoring or upstream write. It preserves paths, byte hashes, dates, repeated episodes and nulls. It distinguishes stale sources, unknown evidence, immature targets and overdue entry capture.

Full ISIN, accounting scope, target and target-period identities determine cohort membership. The reader preserves forecast/abstention status, reported source validity, repeated identities and unique coverage counts. Hashing a record does not authenticate its underlying facts. The separate pilot is not admitted through symbol-only matching.

The case adapter parses five dated individual decision records and lists 22 named decision files it cannot parse. Same-day records remain separate. Symbol matches to forecasts explicitly require scope/target review. This is a bounded status reader, not a complete case importer or current stock ranker.

After obtaining the exact existing CC001 export locally:

```bash
python scripts/build_intelligence_status.py --repo . --cc001-dir /tmp/cc001-export --as-of 2026-12-13 --output /tmp/intelligence-status.json
python tests/test_intelligence_status.py
```

Optional `--followthrough` reads an external retained CSV with separate provenance. No private input is included in this repository packet. Six semantic tests pass, covering stale-lane isolation, missing-versus-zero values, cohort membership, abstention/duplicate handling, maturity versus overdue capture, same-day history and input preservation. These verify reader behavior, not investment skill.

## Method and next closure order

Connect economic change, company exposure, capability, incremental investment, cash per diluted share and expectations embedded in price. Current free cash flow alone can miss productive reinvestment. Future capability alone cannot justify a price. Recoverable historical facts require investigation. Future adoption, utilization and competition require scenarios and observable milestones. WATCH needs reopening criteria and outcome tracking. Investment priority and research-question priority are separate.

Useful measured learning already exists. The [risk comparison](../../rm001-c001-result-v1.json) retained v1 after newer models were worse on its frozen primary historical comparison. That is a measured risk-model disposition, not stock alpha. Local company corrections become reusable learning when their application to other cases and later effect are recorded.

1. Restore original-source persistence and demonstrate fresh acquisition, save and restore while preserving evidence.
2. Reconcile recent assisted cases with current decisions and forecasts, preserving historical versions.
3. Recover the seven-name starting evidence if available. Preserve the original convention, recovery date and unresolved gaps.
4. Transfer one repeated lesson across a bounded comparison set and record changed, unchanged and unresolved cases.
5. Make the next update show coverage, market changes, affected judgments, decision-changing questions and matured versus pending outcomes.

No schedule, source-state branch, frozen H/PF/HG/AE protocol, forecast, outcome or live-capital policy changes. The collector remains blocked. The reader exposes this and does not claim to repair it.
