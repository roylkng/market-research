# Opportunity cost overlay: ICICI Bank and HDFC Bank

Prepared 29 November 2026 IST. Market reference: 27 November 2026. This is a standalone overlay. Audited case values and statuses are unchanged.

## Decision implication

**Preserve ICICI Bank’s `CONDITIONAL_BUY_10Y_8PCT`, with an additional explicit condition: the investor accepts the modest, uncalibrated increment over current sovereign yields. An 8% preference passing the central scenario is insufficient by itself to make the equity purchase compelling.** HDFC Bank remains `WATCH_EVIDENCE_GATE`. No new aggregate status code is introduced.

The ICICI central ten-year model produces **9.2555%**, compared with an approximately ten-year sovereign benchmark of **7.2805% quoted indicative YTM**, or **7.4130% annual effective under the standard semiannual convention**. The latter comparison leaves **1.8425 percentage points** before personal tax and costs. That is a modest arithmetic gap between two different kinds of cashflow estimates. It is not a measured expected or guaranteed equity risk premium.

## Primary observations and consistent conventions

| Reference at 27 November 2026 | Maturity | Published indicative YTM | Annual-effective conversion |
|---|---|---:|---:|
| CCIL 4Y–5Y, 6.53% GS2031 | 7 September 2031 | 7.1521% | 7.2800% |
| CCIL 9Y–10Y, 6.94% GS2036 | 11 May 2036 | 7.2805% | 7.4130% |

Source: [CCIL’s dated tenor table](https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields). Exact maturities are in RBI’s [2031 notice](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63832) and [2036 notice](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63042). These securities have approximately 4.78 and 9.45 calendar years remaining at the reference date. They are useful horizon comparators, not exact five-year and ten-year cashflow matches.

[RBI’s government-securities FAQ](https://m.rbi.org.in/commonman/English/scripts/FAQs.aspx?Id=711) specifies two coupon payments per year and a 30/360 calculation basis for Indian government bonds. The analytical conversion is `100 × ((1 + quoted YTM / 200)^2 − 1)`. CCIL labels the column YTM without restating the detailed convention. The converted figure is not an additional market quote. The table’s midnight-formatted date is treated as a date, not a trade timestamp.

| Central ten-year equity case | Model annual IRR | Gap to quoted YTM | Gap to annual-effective bond yield |
|---|---:|---:|---:|
| ICICI Bank | 9.2555% | 1.9750 pp | 1.8425 pp |
| HDFC Bank | 8.9148% | 1.6343 pp | 1.5018 pp |

Equity figures come directly from [the audited bank register](banks.json), using annual assumed dividends and mature-value terminal sale proceeds. No probability weighting is attached. An 8% preference itself exceeds the annual-effective sovereign comparator by only **0.5870 pp**. There is no universal acceptable equity increment, but that comparison makes acceptance of business, credit, dilution and terminal-value uncertainty a substantive decision.

## Economic interpretation

ICICI’s conditional case still requires 16% opening-book ROE, 12% deposit and RWA growth, the stated capital eligibility, mature growth of 6% and a terminal market required return of 10%. The arithmetic does not establish that these assumptions will be achieved or that the incremental return compensates a particular investor. If the increment is unacceptable, the appropriate response is a lower purchase price or stronger defensible economics. Raising growth or terminal valuation merely to clear a preference would manufacture the conclusion.

Bond YTM discounts contractual coupons and redemption. Terminal wealth compounded at that rate requires appropriate coupon reinvestment. Selling before maturity introduces price and duration risk, and sovereign INR cashflows retain inflation risk. Equity dividends and terminal proceeds are uncertain. Coupon, dividend and capital-gain tax treatment also differ. All displayed comparisons are before personal taxes and transaction costs.

[RBI’s 27 November auction](https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=64056) provides a separate curve-level check: 6.57% GS2033 had weighted-average yield 7.2638% and cutoff YTM 7.2736%. It is a different maturity and auction observation. [The 25 November Treasury-bill auction](https://www.rbi.org.in/SCRIPTS/BS_PressReleaseDisplay.aspx?prid=64040) reported 364-day weighted-average yield 6.6294% and cutoff 6.6387%. Rolling that bill does not lock a ten-year return.

## Evidence custody and rejected observation

Complete official HTML originals, extracted text and timestamped SHA256 receipts are retained under `research_evidence/market/rate_*`. The adopted CCIL HTML contains the actual 27 November rows. Its SHA256 is `ed9ed053419f1ee028808b483f648652614f284b702d5842a7c565ef9531ae3f`.

The previously surfaced **7.2650% dynamic last-trade snippet is rejected**. Direct capture returned an empty dataset, while cached search and web renderings disagreed on date. It is not used in any comparison. [The machine-readable overlay](opportunity_cost.json) records all original URLs, capture timestamps, hashes, formulas, limitations and the rejected receipt. The bank register fingerprint is recorded so this overlay can be tied to the exact audited case values.
