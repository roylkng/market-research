# India: price, financing conditions and opportunity cost

Assessment: **10 December 2026 IST**. All company prices in this packet use the **completed 9 December NSE session**. The user has directed research back to the Indian market. This means Indian-listed businesses, including those earning revenue overseas, rather than assuming that every company's economics are domestic.

## Current references

The original NSE UDiFF archive was freshly downloaded, opened and filtered for the EQ series. `ClsPric` supplies the close. Last trade and previous close are different fields. The exact rows, security identifiers and source hash are retained in [price-rows.json](price-rows.json). The archive covers the market, but eleven extracted prices do not constitute eleven new underwritings. [M1]

| Company | NSE symbol | ISIN | 9 December close |
|---|---|---|---:|
| Ajanta Pharma | AJANTPHARM | INE031B01049 | INR 3,265.40 |
| Kirloskar Pneumatic | KIRLPNU | INE811A01038 | INR 630.00 |
| RateGain | RATEGAIN | INE0CLI01024 | INR 650.20 |
| Pricol | PRICOLLTD | INE726V01018 | INR 635.05 |
| CCL Products | CCL | INE421D01022 | INR 985.95 |

The last two are continuity references only. Their December 8 operating decisions and calculations retain their original dates and assumptions. No updated Pricol or CCL return is inferred from this table.

## A growing economy does not eliminate the price paid

NSE's December 9 index file reports Nifty 50 at **25,963.35**, Nifty 500 at **24,307.75**, and trailing P/E ratios of **21.15** and **22.71**. Midcap 150 is **28.51**, Smallcap 250 **32.95**, Pharma **48.89** and Capital Goods **41.37**. Index composition, accounting and loss treatment differ. These are market context, not fair-value multiples for Ajanta or Kirloskar. [M2]

November's total-return dashboard reports Nifty 50 **+13.48%** and Nifty 500 **+11.44%** for the month, while their one-year total returns were **+0.82%** and **+2.81%**. A strong month and modest annual result can coexist. Neither predicts the next return, and company-specific waits do not imply avoiding diversified market exposure. [M3]

The RBI raised the repo rate by **50 basis points to 6.00%** on December 4 and retained calibrated tightening. Its FY27 real-GDP forecast is **7.5%**, with CPI inflation forecast at **5.3%** for the year and **6.3% / 6.1%** in Q3 / Q4. These are attributed central-bank forecasts. They are not company revenue forecasts. [M4]

**Research inference:** Faster nominal demand can coexist with more costly financing, pressure on customer budgets and competitive capacity additions. Ajanta's demand must translate into collected contribution after distribution, R&D and manufacturing costs. Kirloskar's orders must turn into accepted equipment and collections. RateGain's refinanced balance sheet still requires operating delivery. A common India growth premium would obscure these differences.

## The alternative is a real opportunity cost, not a universal hurdle

The December 9 Treasury-bill auction cut-off yields were **6.1449% for 91 days**, **6.6486% for 182 days** and **6.7478% for 364 days**. These are annualized pretax short-tenor quotations. They cannot be rolled unchanged over a five- or ten-year equity horizon. They also carry different tax, reinvestment and market-price characteristics. [M5]

The company cases show conditional returns at several terminal valuations and entry preferences. No return threshold is assigned to the user. Diversified Indian equity, existing candidate businesses and liquid government instruments remain alternatives for a later portfolio decision using actual holdings and constraints.

## Source custody

Five original payloads were captured and hashed this session. The index CSV's byte count differs from the earlier source-operation capture of the same date. The retained December 9 Nifty 500 close agrees, but this is not a claim that every old and new row is identical. No prior source file or frozen experiment was rewritten. [Source manifest](source-manifest.json)

- **M1:** [NSE completed equity archive, 9 December](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261209_F_0000.csv.zip).
- **M2:** [NSE index closes and valuation fields, 9 December](https://archives.nseindia.com/content/indices/ind_close_all_09122026.csv).
- **M3:** [NSE Indices November 2026 dashboard](https://www.niftyindices.com/Index_Dashboard/Index_Dashboard_NOV2026.pdf).
- **M4:** [RBI December 4 monetary-policy resolution](https://www.rbi.org.in/scripts/bs_pressreleasedisplay.aspx/BS_PressReleaseDisplay.aspx?prid=64116).
- **M5:** [RBI December 9 Treasury-bill auction result](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?fn=2757&prid=64156).
