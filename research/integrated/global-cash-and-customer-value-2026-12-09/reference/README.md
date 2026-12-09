# Prices, currencies and opportunity cost

Assessment: **9 December 2026**, India time. The [structured reference record](prices-and-market.json) preserves the actual dates and security scope. Company conclusions use the relevant full case and its explicit operating assumptions.

## Quote identity and clocks

| Business | Security | Reference price | Completed local session | Evidence quality |
|---|---|---:|---|---|
| Wärtsilä | Nasdaq Helsinki WRT1V ordinary, ISIN FI0009003727 | EUR 25.55 | 8 December 2026 | Issuer investor-page quote at 18:29 EET, corroborated by Investing.com and StockAnalysis completed-close rows. Supporting issuer and Investing.com HTML retained. |
| Tencent | HKEX 00700 ordinary, HKD counter | HKD 347.60 | 9 December 2026 | Rawfin quote at 08:08 UTC, marked closed and attributed to Yahoo Finance. Secondary price, with original HTML retained. |

The issuer-hosted [Wärtsilä quote](https://www.wartsila.com/investors?hostName=www.wartsila.com) was confirmed in direct original HTML. One web-open cache returned a stale 1 December page, which is not used as 8 December evidence. This is issuer-hosted confirmation, not an original exchange daily-close file.

The Helsinki session was still trading when observed. Its history tables already contained a 9 December row under a price or close heading. That row was intraday and is excluded. Tencent's RMB counter 80700 is the same class on a different currency counter. An ADR is not used.

The official HKEX daily quotation calendar linked through 8 December when captured. The requested 9 December file returned HTTP 404, and the live official quote page returned an unpopulated shell. Those responses are not price evidence. The reference remains explicitly secondary rather than silently substituting an earlier official price. The price dates are asynchronous, and neither reference is an executable fill.

Tencent's 4 December [share movement filing](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1204/2026120401690.pdf) confirms **9,090,558,139 issued ordinary shares and zero treasury shares as of that date**. Its [November monthly return](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1204/2026120401692.pdf) reconciles cancellations and new option-exercise shares. These counts are distinct from diluted weighted-average shares and outstanding employee claims. The scoped HKEX title list showed no later filing at observation. It is not a guarantee against every unreported or subsequently published change.

## Currency treatment

The [ECB reference page](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) displayed **8 December** rates when captured:

| Currency | Units per EUR |
|---|---:|
| USD | 1.0846 |
| CNY | 7.2381 |
| HKD | 8.4939 |
| INR | 100.3690 |

Wärtsilä's operating and quote currency is EUR. Tencent reports in CNY and trades here in HKD. The models convert CNY cash at the explicit reference cross and do not mistake HKD for CNY. USD is the overseas comparison base. Constant FX is a scenario convention, not a forecast. A change in the USD value of the operating currency changes the dollar value of future cash. Any INR translation is a separate layer.

## What the stock decision must compete with

The [MSCI ACWI profile](https://www.msci.com/indexes/index/892400/msci-acwi-index?outputType=chromeless) displayed 30 November trailing P/E **19.52**, forward P/E **14.80**, dividend yield **1.66%** and **2,413 constituents**. ACWI covers developed and emerging markets. The forward denominator is estimated earnings. Neither earnings yield nor dividend yield is an expected total return, and sector composition prevents a direct cheapness ranking against an individual company.

[FRED's ten-year Treasury series](https://fred.stlouisfed.org/series/DGS10) displayed a **7 December 5.01% nominal USD yield**, updated on 8 December at 15:16 CST. This is the observation actually read. It is not described as an 8 December yield, a cash-account rate or a guaranteed interim bond return. It is also not a risk-free INR alternative.

The analytical choice is between concentrated exposure to these businesses, diversified exposure, other researched companies and liquidity. A company-specific WAIT does not imply that the entire market allocation belongs in cash. No position sizing or new universal return hurdle follows from this comparison.

## Source custody

[source-manifest.json](source-manifest.json) records thirteen direct responses, of which nine contain inspected supporting original bytes. The other four are an unavailable quotation, two blocked responses and a challenge page. Their retained hashes identify failed or non-supporting responses, not verified facts. StockAnalysis, FRED and the MSCI profile additionally have readable web-tool evidence. Their web extraction receipts are retained separately from original-source custody in the evidence archive.
