# Dated market and opportunity-cost context

Prices use the official **30 November2026 NSE completed close**, EQ series and `ClsPric`, rather than last traded price. The current public download exactly matches the previously retained bhavcopy SHA256. This is a reproducible reference, not an executable quote.

| Company | Symbol | ISIN | Close | Shares traded that day | Turnover, ₹crore |
|---|---|---|---:|---:|---:|
| Control Print | CONTROLPR | INE663B01015 | 623.80 | 28,924 | 1.80 |
| SJS | SJS | INE284S01014 | 2,169.60 | 145,652 | 31.35 |
| Vimta | VIMTALABS | INE579C01029 | 480.35 | 119,446 | 5.78 |
| FIEM | FIEMIND | INE737H01014 | 2,094.50 | 52,464 | 11.01 |
| Jash | JASH | INE039O01029 | 531.50 | 277,683 | 14.55 |

One day's turnover illustrates execution scale and does not establish normal depth, spreads or a position limit. FIEM's reference close predates its same-day sensor termination disclosure. No purchase instruction follows from these prices.

## Broad alternatives

| NSE index | 30Nov closing level | Daily price change | Reported P/E | Dividend yield |
|---|---:|---:|---:|---:|
| Nifty50 | 26,150.55 | 2.12% | 21.30 | 1.31% |
| Nifty500 | 24,389.80 | 1.84% | 22.79 | 1.17% |
| NiftyMidcap150 | 23,037.70 | 1.70% | 28.60 | 0.91% |
| NiftySmallcap250 | 17,943.45 | 0.64% | 32.54 | 0.74% |

These are observed price-index changes and reported valuation ratios, not total returns or forward earnings forecasts. They do not measure the future return on a diversified fund. The same-date indexCSV changed its collection of index rows between observations, but the overlapping selected rows above remained identical. Both capture identities and the comparison are retained.

The CCIL page observed30November still displays **27November2026** indicative yields. It reports91-dayT-bill5.8846%,364-dayT-bill6.6387%,4-5year government-security7.1521%, and9-10year7.2805%. The observation date does not make those30November yields. Short bills have reinvestment risk. A longer government bond has duration risk if sold before maturity. Taxes, dealing costs and product access differ from the equity illustrations.

The appropriate inference is that concentrated equity exposure needs a reason to bear uncertain cash flows, liquidity and execution risk. There is no universal8%,10% or12% hurdle here. Choosing WAIT for one stock does not imply changing the user's total equity allocation or holding all money in cash. Diversified exposure, other researched candidates and cash each remain alternatives under the unchanged portfolio policy.

## Sector interaction

SJS and FIEM share automotive demand and OEM purchasing risk despite differing products. Jash's expansion adds overseas project execution and collection risk. Vimta adds research-customer spending, specialist employment and instrument replacement. Control Print's recurring coding demand coexists with weaker subsidiary funding. They are not five independent diversifiers merely because their names differ.

## Sources

- [NSE equity bhavcopy](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261130_F_0000.csv.zip), fresh download30November17:44UTC, SHA256`5f841ea34bd352e8d0f3f8efd58f6c62552de193740e2593cd8cd6a909f07e2c`.
- [NSE index closeCSV](https://archives.nseindia.com/content/indices/ind_close_all_30112026.csv), fresh download30November17:44UTC, SHA256`a98fbb418060991fc2c7be2df7925da5dec984632278519ae008bb32fd25c31f`.
- [CCIL indicative yields](https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields), observed30November17:44UTC, displayed data27November, SHA256`989c65d27b0a8f1186b907833c2492bbc468933038d6b965c6e12bae38795173`.

`capture_manifest.json`, `selected_prices_20261130.json` and `index_capture_comparison.json` preserve the source identities and extracted scope.
