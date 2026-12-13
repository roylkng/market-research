# First-run discovery cues routed to existing questions

**Seven matched cues. Three bounded review targets. Four low-relevance items. Zero questions resolved, facts accepted, or decisions promoted.**

Every row is an **unreviewed discovery cue**. No original attachment was fetched or reviewed in this offline join.

## Ten-symbol coverage

| Symbol | ISIN | New cues | Existing question |
|---|---|---:|---|
| SHARDAMOTR | INE597I01028 | 0 | SHARDA-CAPITAL-AVAILABILITY |
| CMSINFO | INE925R01014 | 2 | CMS-SETTLEMENT-AND-REPLACEMENT |
| PRICOLLTD | INE726V01018 | 0 | PRICOL-ENTITY-FUNDING |
| VINCOFE | INE498Q01014 | 0 | VINTAGE-DRAWABLE-CAPITAL-AND-CUSTOMERS |
| RATEGAIN | INE0CLI01024 | 1 | RATEGAIN-COMPARABLE-CASH-DELIVERY |
| GULFOILLUB | INE635Q01029 | 1 | GULF-CASH-RECOVERY |
| TEGA | INE011K01018 | 2 | TEGA-CLAIMS-AND-OPERATING-DELEVERAGING |
| SWARAJENG | INE277A01016 | 0 | SWARAJ-CAPACITY-FROM-CURRENT-VOLUME |
| VESUVIUS | INE386A01023 | 0 | RHI-VESUVIUS-SHARED-EVENT |
| FOSECOIND | INE519A01011 | 1 | RHI-VESUVIUS-SHARED-EVENT |

## Routing

All seven rows were first seen at **2026-12-13T20:32:45.242500+00:00**, or **2026-12-14T02:02:45.242500+05:30**. Publication times remain separate.

| ID | Symbol / scope | Published IST | Cue | Routing consequence |
|---|---|---|---|---|
| E01 | FOSECOIND | 2026-12-08T15:23:48+05:30 | [Copy of Newspaper Publication](https://nsearchives.nseindia.in/corporate/FOSECOIND_08122026152258_SEFiling_Advt-SpecialWindow_6.pdf) | LOW_RELEVANCE_ROUTINE. Keep visible as share administration. It supplies no common-parent transaction milestone, offer acceptance, or settlement evidence. |
| E02 | TEGA | 2026-12-08T15:30:25+05:30 | [General Updates](https://nsearchives.nseindia.in/corporate/TEGA_08122026153008_Intimation_update_on_material_subsidiary_sd.pdf) | POTENTIAL_QUESTION_EVIDENCE. Read the original for a possible legal-entity claim, restriction, or cash-obligation change. The discovery text does not establish such a change. |
| E03 | CMSINFO / STANDALONE | 2026-12-08T18:58:19+05:30 | [Integrated financials](https://nsearchives.nseindia.in/corporate/xbrl/INTEGRATED_FILING_INDAS_1764218_08122026065818_WEB.xml) | POTENTIAL_QUESTION_EVIDENCE. Compare the revised filing with the retained filing for this same scope and period, then identify any changed cash-settlement, capital-creditor, advance, or collection input. No revised amount is asserted. |
| E04 | CMSINFO / CONSOLIDATED | 2026-12-08T18:58:47+05:30 | [Integrated financials](https://nsearchives.nseindia.in/corporate/xbrl/INTEGRATED_FILING_INDAS_1764220_08122026065847_WEB.xml) | POTENTIAL_QUESTION_EVIDENCE. Compare the revised filing with the retained filing for this same scope and period, then identify any changed cash-settlement, capital-creditor, advance, or collection input. No revised amount is asserted. |
| E05 | TEGA | 2026-12-09T12:18:41+05:30 | [General Updates](https://nsearchives.nseindia.in/corporate/TEGA_09122026121707_SE_Intimation_Tega_Industries_Limited_Grant_of_Patents_Final_sd.pdf) | LOW_RELEVANCE_CONTEXT_ONLY. Retain as operating context. A patent filename supplies no evidence of operating cash, claim allocation, or deleveraging. |
| E06 | RATEGAIN | 2026-12-11T16:03:22+05:30 | [General Updates](https://nsearchives.nseindia.in/corporate/RATEGAIN_11122026160255_RG_SE_Intimation-Reg_31_111226.pdf) | LOW_RELEVANCE_UNRESOLVED_SUBJECT. A bounded original review may identify the filing type. The broad subject and filename do not establish cash delivery or shareholder-claims progress. |
| E07 | GULFOILLUB | 2026-12-11T16:23:31+05:30 | [Appointment](https://nsearchives.nseindia.in/corporate/GULFOILLUB_11122026162025_AppointmentofCSNidhiTanna.pdf) | LOW_RELEVANCE_GOVERNANCE. Keep visible in the governance lane. This cue does not resolve cash recovery, working-capital release, or investment returns. |

## Accountability

The JSON preserves every full candidate ID, exact source URL, raw row hash, response hash and row index, symbol/ISIN, clocks, question locator, and routing cue. Source bytes and canonical row hashes were verified. Both database hashes and the question-queue hash remained unchanged.

CMS standalone and consolidated revisions route to its settlement-and-replacement question as separate review targets. Tega's subsidiary cue routes to its claims and operating-deleveraging question. Neither establishes a financial change before original review.

The RateGain subject remains unresolved. The Tega patent filename remains context only. Gulf's appointment and Foseco's physical-share administration remain visible without counting as thesis progress. Exchange voice summaries were excluded from routing.

The five zero-match symbols have no new matching row in this received batch. This does not establish absence of issuer events.

Reproduce with route_first_run_events.py using the repository src directory and existing dependencies on PYTHONPATH. Inputs are local, hash-checked files. Databases open in read-only mode.
