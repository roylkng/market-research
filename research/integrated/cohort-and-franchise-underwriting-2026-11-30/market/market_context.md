# Market reference for the cohort and franchise cases

All current company entry prices use the NSE EQ **30 November 2026 completed close**, field `ClsPric`, from the retained official bhavcopy. The file was retrieved at 12:27 UTC, after the Indian cash-market close. It is not the last-trade field and does not inherit the earlier packet's 27 November price date.

| Company | NSE symbol | Close, INR |
|---|---|---:|
| Prudent Corporate | PRUDENT | 2,879.00 |
| Rainbow Children's Medicare | RAINBOW | 1,261.40 |
| Control Print | CONTROLPR | 623.80 |
| Garware Hi-Tech Films | GRWRHITECH | 7,553.50 |

Source: [NSE capital-market bhavcopy](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261130_F_0000.csv.zip). The retained response is SHA-256 `5f841ea34bd352e8d0f3f8efd58f6c62552de193740e2593cd8cd6a909f07e2c`. Selected complete source rows are in `selected_prices_20261130.json`.

## Diversified exposure and cash remain separate decisions

The [official NSE index file](https://archives.nseindia.com/content/indices/ind_close_all_30112026.csv) reports Nifty 50 at 26,150.55 and Nifty 500 at 24,389.8 on 30 November, with one-day changes of 2.12% and 1.84%. The reported trailing P/E ratios are 21.3 and 22.79. Nifty Midcap 150 and Smallcap 250 report P/E ratios of 28.6 and 32.54. A trailing ratio is not a predicted investment return. Index construction, constituent mix and risk differ from any selected stock.

The [CCIL indicative-yield page](https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields), observed on 30 November, still contains data dated **27 November**. The 91-day and 364-day T-bill cutoffs are 5.8846% and 6.6387%. The indicative 9-10-year G-sec yield is 7.2805%. These dated yields are not guaranteed realized returns. Bond price changes, reinvestment, fees and the investor's taxes matter.

The business models' 8%, 10% and 12% comparisons are alternative return preferences. They do not create a common minimum hurdle for all sectors, an asset-allocation instruction or an automatic cash recommendation. A narrow stock-specific WAIT can coexist with diversified equity participation under the user's existing policy. This packet does not know or change portfolio weights, deploy capital, or update frozen paper positions.

Original price, index and yield responses are retained in the companion source archive. Source timestamps, hashes and dated limitations remain explicit in the JSON files.
