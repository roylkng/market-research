# Broader followthrough audit | 14 December 2026

**The exact retrieved scorecard contains 92 unique symbols and 128 research episodes. Every endpoint is 10 December 2026. The 11 December filename is not a price endpoint. A separate earlier 98-symbol universe remains unreconciled.**

This audit uses the imported scorecard and the two retained 13 December report handoffs. Prices, original research eligibility and linked source documents were not freshly verified. It belongs in the visual brief as a dated accountability record, kept separate from the seven-name comparison ending 11 December.

## Exact source

- File: `India_Company_Performance_Scorecard_2026-12-11.csv`, physical data rows 2–129, 34 columns.
- SHA-256: `e68f3e395c2f0e021905a8c753eaf654036b2e1e879fd41bbecbb4663be6336a`.
- Size: 98,708 bytes. Version: 0. Exact CSV remains unchanged.
- Library ID: `libfile_fde3_f-ec975a196e8c819197a538c39fdd9fee_d62412b8c5c48191a01a108615518001`. Resolved file ID: `file_00000000434c821197633f1067f7e890`.
- All row references below are physical CSV lines, including the header as row 1. There are no multiline data records.

## Reconcile the earlier 98-symbol description

Capacity and Cash, Handoff line 43, refers to a prior 98-symbol scorecard but provides no exact filename, ID or link. Consumables and Special Situations, Evidence limits / handoff line 91, says the historical scorecard remains unchanged, without naming a 98-symbol universe or an exact file. Neither identifies whether it means this retrieved CSV or a different universe. The 92-symbol count is specific to these retrieved bytes. It does not prove every earlier 98-symbol description was wrong or that six securities disappeared from one unchanged universe.

## Denominators and research scope

| Episode | Rows | Unique symbols within episode |
|---|---:|---:|
| first_assessment | 92 | 91 |
| first_positive | 11 | 11 |
| later_revision | 24 | 18 |
| earlier_development | 1 | 1 |

The 92 first-assessment rows cover 91 symbols. TDPOWERSYS has one main-history and one supplement assessment. ARVIND is the separate development symbol. Revisions and first-positive events are additional episodes for already covered names.

| Scope | Rows | Unique symbols within scope |
|---|---:|---:|
| ASSISTED_DISCRETIONARY_MAIN_HISTORY | 110 | 76 |
| PUBLISHED_OPEN_PR_SUPPLEMENT | 17 | 17 |
| SEPARATE_DEVELOPMENT_ANALYST_PF001 | 1 | 1 |

TDPOWERSYS and JASH occur in both main history and the supplement. Scope-level symbol counts therefore cannot be summed. The 24 revisions cover 18 symbols. Repeated episodes are correlated observations, not independent trials.

The first-assessment action groups are 59 WATCH_WAIT, 14 PASS, 5 ACTIVE_UNDERWRITING, 5 CONDITIONAL_POLICY_CANDIDATE, 4 SPECIAL_SITUATION_PASS, 2 CONDITIONAL_RESEARCH_CANDIDATE, 2 PRICE_CONDITION_WATCH and 1 ECONOMICS_ONLY_CONDITION. These are 92 assessment rows, not 92 purchases.

## Coverage and timing

| Measure | Exact count |
|---|---:|
| Matched-reference followthrough | 111 / 128 episodes |
| Symbols with at least one matched result | 79 / 92 |
| Unmatched or no-forward-session episodes | 17 / 128 |
| Of these, no subsequent completed session | 7 |
| Other unmatched episodes | 10 |
| Raw quote changes, including nonmatched references | 120 |
| Reference dates before declared decision date | 78 |
| Reference dates before first-recorded IST calendar date | 83 |
| First-positive events with proxy results | 10 / 11 |
| First-positive flags active at proxy | 9 / 11 |

Matched-reference windows span 1–21 completed sessions. All 128 rows end on 2026-12-10. First-assessment reference dates span 2026-11-09 to 2026-12-10. The separate development row has an earlier September anchor. The audit does not average these heterogeneous windows.

Earlier reference prices can be valid research valuation anchors. The 83 observations are limitations for a post-recording trading-performance claim, not automatically errors in the research.

**Timing example:** HDFCBANK row 79 has decision date 25 November and reference price ₹817.80 dated 23 November. Its reference-to-endpoint change is +4.43%. The imported 26 November proxy change is −0.93%. Both values are dated CSV outputs. The difference shows why an earlier reference-price gain cannot be presented as a post-publication trading result. The CSV does not contain the proxy entry price needed to independently reproduce the proxy calculation.

All 113 nonempty proxy dates are later than the IST calendar date of first recording. That is a useful timing check, not evidence of an actual fill or a complete execution convention.

## All first-positive episodes

“First positive” is the source episode label. These remain conditional research or watch dispositions. All returns below end on 10 December. The proxy returns are imported, not independently reproduced from a proxy entry price.

| CSV row | Symbol | Decision | Reference date / ₹ | Reference change | Proxy date / change | Active at proxy | Imported latest research status |
|---:|---|---|---|---:|---|---|---|
| 78 | CAMS | 2026-11-21 | 2026-11-20 / 724.65 | +1.36% | 2026-11-23 / +1.71% | Yes | Later changed to PASS |
| 79 | HDFCBANK | 2026-11-25 | 2026-11-23 / 817.80 | +4.43% | 2026-11-26 / -0.93% | Yes | Later changed to WATCH |
| 80 | ICICIBANK | 2026-11-25 | 2026-11-23 / 1,585.50 | +4.70% | 2026-11-26 / +3.04% | Yes | Conditional ten-year, 8% illustration |
| 81 | GRWRHITECH | 2026-11-30 | 2026-11-27 / 7,580.00 | -3.78% | 2026-12-01 / -3.75% | Yes | Conditional policy review, control follow-up |
| 82 | CONTROLPR | 2026-11-30 | 2026-11-30 / 623.80 | -2.75% | 2026-12-01 / -3.58% | No | Withdrawn before next regular session |
| 83 | RATEGAIN | 2026-12-01 | 2026-11-30 / 662.10 | -1.57% | 2026-12-02 / +1.54% | Yes | Conditional policy review |
| 84 | INDIAMART | 2026-12-01 | 2026-12-01 / 1,557.90 | -2.70% | 2026-12-02 / -2.09% | Yes | Conditional research case |
| 85 | CMSINFO | 2026-11-20 | 2026-11-19 / 204.60 | +3.66% | 2026-11-23 / +3.00% | Yes | WATCH: cash-conversion conditions remain |
| 86 | RSYSTEMS | 2026-11-20 | 2026-11-19 / 242.50 | +12.38% | 2026-11-23 / +14.34% | Yes | Priority WATCH, conditional price/operating case |
| 87 | FIEMIND | 2026-12-01 | 2026-11-30 / 2,094.50 | +1.94% | 2026-12-02 / +3.51% | Yes | Conditional policy review, recovered narrative |
| 88 | PRICOLLTD | 2026-12-10 | 2026-12-10 / 635.45 | Missing | Missing / Missing | Missing | Conditional funding case, no forward session |

CONTROLPR row 82 was withdrawn before the next regular session and has `positive_stance_active_at_proxy=False`. The revision is row 102. It does not belong in an active-at-proxy denominator. Pricol row 88 has no subsequent session, so its result remains missing. CAMS later changed to PASS at row 97 and HDFCBANK to WATCH at row 95. An active flag at the first proxy does not establish continued holding eligibility.

CMS and R Systems retain explicit watch conditions in their original action labels. None of the nine active-at-proxy flags establishes an unconditional order. There is no combined first-positive return or winner-only sample in this audit.

## All revision episodes

| CSV row | Symbol | Decision date | Original revision action |
|---:|---|---|---|
| 89 | FDC | 2026-11-19 | WATCH_PRICE_BUSINESS; prior tender-entry PASS remains |
| 90 | COSMOFIRST | 2026-11-20 | WATCH_PRICE_AND_REGULATORY_EVIDENCE |
| 91 | MEDIASSIST | 2026-11-20 | PASS_CURRENT_PRICE |
| 92 | MSTCLTD | 2026-11-22 | PASS_CURRENT_PRICE_CONDITIONAL_REOPEN |
| 93 | POWERGRID | 2026-11-22 | CONDITIONAL_PRICE_AND_EXECUTION; lower-price condition220 |
| 94 | TCS | 2026-11-26 | PASS_CURRENT_PRICE after consolidated cash closure |
| 95 | HDFCBANK | 2026-11-29 | WATCH_EVIDENCE_GATE |
| 96 | ICICIBANK | 2026-11-29 | CONDITIONAL_BUY_10Y_8PCT |
| 97 | CAMS | 2026-11-29 | PASS_CURRENT_PRICE |
| 98 | CMSINFO | 2026-11-29 | WAIT_CASH_ECONOMICS |
| 99 | MPSLTD | 2026-11-29 | WAIT_PRICE_AND_DURABILITY; earlier annual CFO research-source correction retained |
| 100 | ROTO | 2026-11-29 | PASS_CURRENT_PRICE_WITH_SEPARATE_EVIDENCE_GATE |
| 101 | GRWRHITECH | 2026-11-30 | BUY_CANDIDATE_FOR_POLICY_REVIEW, price-only refresh |
| 102 | CONTROLPR | 2026-11-30 | WAIT_FOR_FINITE_SUPPORT_OR_PRICE, supersedes conditional candidacy |
| 103 | JASH | 2026-12-01 | Recovered full-case WAIT |
| 104 | RATEGAIN | 2026-12-01 | Retain conditional candidate |
| 105 | RATEGAIN | 2026-12-08 | Retain conditional candidate; original-loan repayment evidence clears stale execution wait |
| 106 | PRICOLLTD | 2026-12-08 | Active underwriting / WAIT_FOR_EVIDENCE |
| 107 | CCL | 2026-12-08 | Active shortlist awaiting capacity economics |
| 108 | RATEGAIN | 2026-12-10 | Conditional purchase candidate retained |
| 109 | CMSINFO | 2026-12-10 | WATCH_CASH_CONVERSION_AND_RENEWAL; conditional purchase candidate |
| 110 | CCL | 2026-12-10 | Active shortlist; no completed group shareholder-return forecast |
| 111 | RATEGAIN | 2026-12-08 | Conditional business candidacy remains; above reviewed12percent working entry illustrations |
| 112 | JASH | 2026-12-10 | WATCH_ACQUISITION_FUNDING_AND_CASH_AT_PRICE |

Exact original actions, current-at-scorecard labels, source URLs, dated references and IDs are retained in the JSON for every episode. Some revisions refresh prices or retain a conditional status. They are not new independent company selections.

## Unmatched and immature episodes

| CSV row | Episode ID | Recorded reason |
|---:|---|---|
| 5 | FIRST-SHEEL-2026-11-17 | INTRADAY_REFERENCE_NOT_MATCHED_CLOSE_BENCHMARK |
| 28 | FIRST-APLAPOLLO-2026-11-23 | UNPRICED_OR_UNDATED |
| 29 | FIRST-DALBHARAT-2026-11-23 | BSE_REFERENCE_RETAINED_IN_SEPARATE_SAME_EXCHANGE_RAW_DIAGNOSTIC |
| 39 | FIRST-ZAGGLE-2026-11-26 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |
| 42 | FIRST-SUPRIYA-2026-11-27 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |
| 74 | FIRST-VINCOFE-2026-12-10 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 75 | FIRST-SHARDAMOTR-2026-12-10 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 76 | FIRST-STYLAMIND-2026-12-10 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 77 | FIRST-SBCL-2026-12-10 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 88 | FIRST_POSITIVE-PRICOLLTD-2026-12-10-10 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 109 | LATER_REVISION-CMSINFO-2026-12-10-31 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 110 | LATER_REVISION-CCL-2026-12-10-32 | NO_SUBSEQUENT_COMPLETED_SESSION |
| 111 | LATER_REVISION-RATEGAIN-2026-12-08-33 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |
| 121 | OPEN-FIRST-PANAMAPET-2026-12-03 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |
| 122 | OPEN-FIRST-SEALMATIC-2026-12-04 | BSE_REFERENCE_RETAINED_IN_SEPARATE_SAME_EXCHANGE_RAW_DIAGNOSTIC |
| 126 | OPEN-FIRST-ALLDIGI-2026-12-08 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |
| 129 | DEVELOPMENT-ARVIND-2026-09-12 | ORIGINAL_REFERENCE_DIFFERS_FROM_OFFICIAL_CLOSE |

The 13 symbols without any matched result are ALLDIGI, APLAPOLLO, ARVIND, DALBHARAT, PANAMAPET, SBCL, SEALMATIC, SHARDAMOTR, SHEEL, STYLAMIND, SUPRIYA, VINCOFE, ZAGGLE. Missing outcomes are not 0% outcomes.

## What was checked

Internal arithmetic passes for all 111 reference-price changes, 120 raw quote changes, 111 price-benchmark differences and 111 cash-held-versus-TRI differences, within displayed rounding. These checks reproduce relationships between the numbers already in the CSV. They do not authenticate the underlying data.

The CSV contains 34 columns covering identity labels, research scope/episode/action, decision and reference dates, reference quality, recording timestamp, endpoint/session counts, several return variants, drawdown, proxy timing/status and three source URL fields. It does not identify the benchmark index by name, carry ISIN/exchange columns, or preserve original source bytes and hashes.

Cash-held change differs from price change in row 113 (TDPOWERSYS). The CSV has no distribution ledger, adjustment ledger or reinvestment policy, so this does not establish corporate-action-complete total returns. Alternative official-close returns, drawdowns and proxy returns cannot be independently reproduced without the missing alternative prices, full paths and proxy entry prices.

## Incremental improvement this supports

1. Freeze the scope, episode identity and eligibility denominator before subsequent outcomes arrive. Keep watches, conditional candidates, passes, supplements and development observations distinguishable.
2. Preserve the original action and later revisions. Compare a declared post-recording entry convention only when the original conditions were satisfied. Do not demand certainty about future outcomes.
3. Keep missing outcomes explicit and evaluate common predeclared horizons as they mature. Do not combine this broad 10 December endpoint with the seven-name 11 December comparison.
4. Retain source bytes, security identity, benchmark identity and corporate-action evidence with the return inputs. A portfolio claim additionally needs weights, costs, fills and exit rules.

**Brief inclusion:** show 92 symbols / 128 episodes, 111 matched-reference episodes, 17 unmatched or without a forward session, the 10 December endpoint, and all 11 first-positive rows with the withdrawal and revisions visible. This improves accountability without making a fresh-price or selection-skill claim.
