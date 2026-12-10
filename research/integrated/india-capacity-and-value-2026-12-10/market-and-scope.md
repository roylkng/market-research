# Reference prices and scope

**Completed NSE session: 10 December 2026. Observation began at 19:50 IST after the session.**

The original equity archive and index CSV were captured from the exchange. [Selected rows](market-reference.json) retain the exact field values. The price used is `ClsPric`, not the last trade. No row represents an executed investment.

| Case | Exchange symbol | Verified ISIN | Completed close, INR | Use in this packet |
|---|---|---|---:|---|
| CCL Products | CCL | INE421D01022 | 993.10 | Capital-choice analysis and bounded reverse valuation |
| Pricol | PRICOLLTD | INE726V01018 | 635.45 | Explicit funding and investment-pace scenarios |
| CMS Info Systems | CMSINFO | INE925R01014 | 212.08 | Updated cash and renewal case |
| RateGain | RATEGAIN | INE0CLI01024 | 651.70 | Continuity observation only |
| Kirloskar Pneumatic | KIRLPNU | INE811A01038 | 662.25 | Continuity observation only |
| Ajanta Pharma | AJANTPHARM | INE031B01049 | 3315.90 | Continuity observation only |

RateGain, Kirloskar and Ajanta's earlier return figures retain their original 9 December price convention. They are not silently carried over to these new prices. HDFC Bank, ICICI Bank and TCS rows are retained as market observations, with no new operating forecasts or individual decisions.

## Opportunity cost remains visible

| Index | Completed level | One-session price change | Published aggregate P/E |
|---|---:|---:|---:|
| Nifty 50 | 25,719.45 | -0.94% | 20.95 |
| Nifty 500 | 24,111.90 | -0.81% | 22.52 |
| Nifty Bank | 63,869.55 | -0.66% | 14.12 |
| Nifty Midcap 150 | 22,787.60 | -0.77% | 28.29 |
| Nifty Smallcap 250 | 18,130.70 | -0.67% | 32.73 |

These are different universes with different sector composition, growth, earnings cycles and risk. Their multiples are context, not interchangeable fair-value anchors for the three companies. The daily changes exclude reinvested distributions and do not establish a future return or a reason to change portfolio allocation. A stock-specific evidence wait does not imply that diversified Indian-market participation is unattractive.

## Acquisition correction and coverage boundary

The first local parser expected `PRICOL`, whereas the verified security trades as `PRICOLLTD`. It also expected uppercase index labels. Both assertions failed after the original bytes had already been saved. The corrected parser read those same bytes, selected the actual symbol, normalized index-name case and verified both session dates. The failed parser and initial receipt remain preserved in `reviews/`. This was a local selection mistake, not an exchange data defect or a company identity change.

Official archives: [NSE equity ZIP](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261210_F_0000.csv.zip), [NSE index CSV](https://archives.nseindia.com/content/indices/ind_close_all_10122026.csv). Raw-byte hashes, observation times and exact selection scope are in [market-sources.json](market-sources.json). The web-search reader could not open the index CSV, but direct acquisition succeeded. No browser scrape or secondary quote replaces the retained exchange rows.

This continuation preserves the original research framework, earlier decisions, portfolio restrictions and frozen experiments. It does not alter an automated schedule or place an order. PR624's separate discovery continuation was read at head `933ff52d40ce96bc3038356e1ed70bbf97690076`, covering other event and capital-allocation cases. Its work remains separate from this packet.
