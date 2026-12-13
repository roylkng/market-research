# Common record for new assisted company decisions

**13 December 2026.** New assisted decisions should use the existing flat format supported by `scripts/build_intelligence_status.py`. This avoids adding a separate importer for each future company note. Historical records and frozen experiments remain unchanged.

Store the record as `decision.json` in the dated company packet. Preserve the original assessment and append a new dated packet when the judgment changes. Use these fields consistently:

| Field | Meaning |
|---|---|
| `symbol`, `isin` | Exact security identity. Keep an unresolved ISIN null until checked. |
| `decision_date_ist` | When the assessment was made, with timezone when the time is known. |
| `research_disposition` | The actual dated conclusion, retaining conditions. |
| `source_cutoff_ist` | Latest information admitted to this judgment. Do not substitute the write time. Keep null when it cannot be established. |
| `reference_price.date`, `.value`, `.currency`, `.source` | The specific market reference, its units and original evidence. A reference close does not imply a fill. |
| `next_decisive_evidence` | The observation most likely to change the decision and why. |
| `review_due` | A real dated review commitment, or null when review is event-driven. |
| `forecast_link` | An explicit forecast reference including ISIN, accounting scope, target and target period, or null. A symbol match is insufficient. |
| `supersedes` | Prior dated record path, if this updates an earlier judgment. Preserve the older record. |
| `material_change`, `evidence` | What changed, its original source and actual observation clock. Separate facts, attributed claims and assumptions. |

Every record should still state the decisive uncertainties in the accompanying case. Missing factual evidence may justify a specific retrieval task. Future demand, competition and execution remain scenario uncertainties with observable tests. Do not turn every uncertain future input into an indefinite prohibition on reaching a dated investment judgment.

The current projection preserves explicit fields and source pointers. It does not automatically accept forecast links, resolve contradictory same-day judgments, infer missing cutoffs or combine scenario returns into a ranking. New field names require an explicit reader change or remain unparsed and visible. The research queue and investment judgment remain distinct.
