# Forecast and entry evidence recovery, 13 December 2026

Two apparent gaps were failures to join existing work across channels. This packet closes those record gaps while retaining the original clocks, forecasts and unresolved outcomes.

| Question | Recovered evidence | What remains unproven |
|---|---|---|
| Why did main show 15 assisted forecasts while the watch reported 20? | Five exact original records existed in open PR 624. Main's 3 + 12 plus these 5 produce 20 distinct members of the original 100. | Forecast accuracy. All December-quarter actuals remain absent. Original financial source inputs were not independently reviewed in this recovery. |
| Were the seven comparison entry closes unavailable? | The complete official 30 November NSE archive was already retained by H021. All seven exact symbol, ISIN and EQ rows are recovered from it. | Executable fills and dividend-inclusive investment returns. |
| Were the required TRI starting levels missing? | Official Nifty API responses retrieved on 13 December give both required 30 November TRI levels. | Complete stock action/distribution handling and future horizon outcomes. |

## Forecast reconciliation

The [supplement manifest](forecast_supplement_manifest.json) and [canonical index](forecast_index.json) retain exact source paths, SHA-256, Git blob SHA-1, original cutoff precision, PR head and file history. Each new record matches the original cohort on ISIN, financial scope, target and target period. The original 100-row register is pinned to SHA-256 `be7769872a5260c3878e6bdabc4225bf59beca7aae61647c8dca4c852c6e600a`.

| Recovered record | Original cutoff | Target scope | Assisted PAT, ₹ crore |
|---|---|---|---:|
| MARICO | 6 December, exact timestamp retained | Consolidated owner PAT | 554.00 |
| AIAENG | 7 December, exact timestamp retained | Consolidated owner PAT | 262.90 |
| ITC | 9 December, exact timestamp retained | Consolidated owner PAT | 4,249.76 |
| PFIZER | 10 December, date only | Standalone PAT | 210.68 |
| FINEORG | 11 December, described as after market close | Consolidated owner PAT | 109.72 |

All five forecast values reproduce from their retained drivers. AIA Engineering's stored core margin already contains its one percentage point freight recovery. Adding it again would double-count the assumption. Fine Organic's explicit owner-PAT wording is adapted to the canonical scope and unit without changing its original bytes. Missing exact cutoff times remain missing.

The result is **100 numerical baseline records, 38 accounting-driver records, 20 assisted records and 80 without an assisted forecast**. The separate four-name pilot is excluded from that denominator. There are no duplicate assisted identities and no observed target actuals. The five additional records remain attributed to [open PR 624](https://github.com/roylkng/market-research/pull/624) at head `79c570dd30a30f6e2451ec398fb1761add44d08d`. This recovery does not merge that PR.

These are record and arithmetic checks. They do not independently validate the financial inputs referred to in the five narratives. Source-review claims remain attributed to their originals. Git committer dates are retained metadata, not an independently authenticated historical observation clock. The recovery itself occurred before the 31 December target quarter ended. Later forecast cutoffs also have more information, so eventual accuracy differences cannot automatically be credited to better reasoning.

## Seven-name entry closure

The [27 November original comparison](originals/repository/convergence-audit-2026-11-27.json) specified the first regular NSE session strictly after 27 November and the verified final close as a research measurement mark. The retained calendar identifies 30 November. The new [entry companion](seven_name_entry_recovery.json) is append-only. The old entry and outcome nulls remain unchanged in the original document.

| Clock | Meaning |
|---|---|
| 27 November | The seven names, their two groups and the future entry rule were recorded. |
| 30 November, 12:28:22 UTC | H021's retained receipt records capture of the exact official stock archive. |
| 13 December | This recovery joins the archive to the seven-name plan and records fresh TRI/action-query retrievals. It does not backdate that join. |

The stock archive SHA-256 is `5f841ea34bd352e8d0f3f8efd58f6c62552de193740e2593cd8cd6a909f07e2c`. The full ZIP, original receipt and exact CSV rows are retained. `ClsPric` is used. Last trade and settlement values differ for some names and are not substituted.

The official TRI starting levels are **Nifty 500: 39,271.23** and **Nifty500 Multifactor MQVLv 50: 45,149.44**. Original responses and actual 13 December acquisition clocks are in [Nifty 500 receipt](receipts/nifty500_tri.json) and [multifactor receipt](receipts/multifactor_tri.json). These are total-return-index levels. They are distinct from the separately retained price-index levels.

The [bounded action-query receipt](receipts/nse_actions_verified.json) covers 30 November to 13 December. Its response contains ten rows across all issuers and no matching symbol or ISIN among the seven. This says what that query returned. It does not certify complete action clearance or historical information availability. Comprehensive distribution, split, bonus, demerger and settlement handling remains required before certifying the original economic-return comparison.

## Interim price followthrough through 11 December

The [separate interim diagnostic](seven_name_price_followthrough_2026-12-11.json) uses the same seven identities from the retained official 30 November and 11 December ZIPs. There are nine completed regular sessions after entry. The original 63, 126, 252 and 756-session outcome horizons remain immature.

| Original group | Company | 30 November close, ₹ | 11 December close, ₹ | Raw price change |
|---|---|---:|---:|---:|
| Conditional candidate | HDFC Bank | 874.30 | 867.65 | −0.76% |
| Conditional candidate | ICICI Bank | 1,685.10 | 1,674.00 | −0.66% |
| Conditional candidate | CMS Info Systems | 208.11 | 207.81 | −0.14% |
| Conditional candidate | R Systems | 239.50 | 270.12 | +12.78% |
| Other reviewed | Infosys | 1,184.40 | 1,204.00 | +1.65% |
| Other reviewed | TCS | 2,600.20 | 2,646.60 | +1.78% |
| Other reviewed | Power Grid | 279.75 | 265.45 | −5.11% |

| Descriptive reference | Raw price change |
|---|---:|
| Four conditional candidates, equal notional mean | +2.81% |
| Other three reviewed, equal notional mean | −0.56% |
| All seven, equal notional mean | +1.36% |
| Nifty 500 price index | −0.67% |
| Nifty500 Multifactor MQVLv 50 price index | −0.61% |

R Systems drives the positive four-name mean. The remaining three conditional candidates all declined. This is a short, selected comparison with different sector exposures. It does not demonstrate selection skill. The measurements exclude stock distributions, costs and execution effects. They are not portfolio returns, total-return-relative excess or evidence that the conditional cases were bought.

## Reproduce without network or source changes

From the repository root:

```bash
python3 research/integrated/intelligence-implementation-2026-12-13/recovery/verify_recovery.py --repo .
```

The verifier checks the packet inventory, original five Git blobs, immutable 100-row register, exact full forecast identities, numerical baselines, driver arithmetic, distinct denominators, official raw rows, final-close fields, calendar, TRI/action receipts and unchanged original null outcomes. It reproduces both companions in check mode and writes no source files. [The packet manifest](packet_manifest.json) records exact bytes for every published packet file except itself.

The status reader can explicitly import the two companions:

```bash
python3 scripts/build_intelligence_status.py --help
# Add these options to the normal status command:
--supplemental-forecasts research/integrated/intelligence-implementation-2026-12-13/recovery/forecast_supplement_manifest.json
--entry-recovery research/integrated/intelligence-implementation-2026-12-13/recovery/seven_name_entry_recovery.json
```

The operational lesson is concrete: source presence, original observation and integration into a decision record are different states. Counting across channels requires an explicit, identity-checked import. Successful integration resolves a process defect. It does not create an observed investment outcome.
