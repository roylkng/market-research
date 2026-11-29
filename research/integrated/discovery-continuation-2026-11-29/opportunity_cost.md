# Opportunity cost and market-reference conventions

Prepared 29 November 2026 IST. Equity and sovereign references are dated **27 November 2026**, the preceding trading session. This overlay applies to the new cases without rewriting the earlier bank conclusions.

## The hurdle is a preference, not evidence of compensation

| Indicative sovereign reference | Repayment | Quoted YTM | Annual-effective analytical conversion |
|---|---|---:|---:|
| CCIL 4Y–5Y, 6.53% GS2031 | 7 September 2031 | 7.1521% | **7.2800%** |
| CCIL 9Y–10Y, 6.94% GS2036 | 11 May 2036 | 7.2805% | **7.4130%** |

The dated rows were rechecked in [CCIL's table](https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields), and complete HTML bytes were recaptured at 04:50:28 UTC on 29 November. SHA-256: `aa5dbbab2b15132f328b776cadb0aac34afc111083f8ed1665b5bc38dd25559a`.

The maturity dates are supported by RBI's [2031 security notice](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63832) and [2036 security notice](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63042). RBI's [government-securities primer](https://m.rbi.org.in/commonman/English/scripts/FAQs.aspx?Id=711) describes semiannual coupons and a 30/360 calculation basis. These primary texts were rechecked through web retrieval. Original-byte custody of those RBI pages belongs to the [earlier overlay](../decision-deepening-2026-11-28/opportunity_cost.md), unless a fresh receipt is separately recorded.

The conversion is `100 × ((1 + quoted YTM / 200)^2 − 1)`. It is a mathematical convention adjustment, not another traded quote. The bonds have approximately 4.78 and 9.45 years remaining at the reference date, so they are close horizon comparators rather than exact five-year and ten-year matches.

An 8% gross nominal preference is only **0.5870 percentage point** above the near-ten-year annual-effective sovereign reference. An equity model clearing 8% by a small amount is therefore not enough to establish compelling compensation for uncertain cash flows, terminal prices, business disruption, dilution or illiquidity. Equally, this research does not impose a universal 10% or 12% hurdle. The tables show the price consequences of all three preferences.

These are **deterministic equity scenarios**, not probability-weighted expectations. The gap between a central equity path and a bond YTM is not a measured equity risk premium. Bond YTM discounts contractual coupons and principal, while compounded wealth also depends on reinvestment. Early sale creates duration risk. Equity dividends and terminal proceeds are uncertain. Both sets of figures are before personal tax and costs, with different tax treatment and inflation exposure. CCIL yields are indicative and not executable orders.

## Prices and identity

The [official NSE bhavcopy ZIP](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip) was recaptured at 04:47:24 UTC. SHA-256: `bcccf336c474fc1ba098a210dc13eba11a2d20f2b5cbc99ec1720ca4dddf7124`. The extracted 3,756-row CSV has SHA-256 `2c2af4f26d7e76098e5e9ddcb6654fafdf6eb418b64a5f3cd8c80aed21a5685e`.

Exact security ISINs and the **EQ** series were matched. The **ClsPric** field was used, rather than the last trade or an aggregator's rounded screen price. [market_reference.json](market_reference.json) retains source receipts and selected original rows. Current prices do not by themselves update a company model whose cash-flow scope or share count is stale. Each full case separately reconciles those inputs.

The wider discovery table is deliberately bounded. It does not establish the state of all Indian equities or prescribe the user's cash allocation. Diversified market exposure and the earlier bank cases remain separate comparisons. No index valuation or expected market-return claim is refreshed by this file.
