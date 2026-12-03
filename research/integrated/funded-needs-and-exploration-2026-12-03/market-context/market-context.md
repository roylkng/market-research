# Broad-market opportunity-cost context

Prepared for the 3 December 2026 research review. This context prevents a company-specific WAIT decision from becoming an unsupported decision to hold the whole portfolio in cash.

## Dated observations

| Reference | Observation date | Verified value | Scope |
|---|---|---|---|
| MSCI ACWI | 30 November 2026 | 2,413 constituents, trailing P/E **19.52x**, forward P/E **14.80x**, P/B **3.56x**, dividend yield **1.66%** | Developed- and emerging-market large and mid caps. Approximately 85% of the global investable equity opportunity set |
| US 10-year nominal constant-maturity Treasury yield | 1 December 2026 | **5.06% per annum** | Published in the Fed's 2 December H.15 release and cross-checked on FRED |

Sources: [MSCI ACWI](https://www.msci.com/indexes/index/892400/msci-acwi-index), [Federal Reserve H.15](https://www.federalreserve.gov/releases/h15/), [FRED DGS10](https://fred.stlouisfed.org/series/DGS10).

**Current precision boundary:** the 5.06% observation is dated 1 December, not 2 December. FRED displayed a 2 December update at 3:16 PM CST and a next release on 3 December. A Treasury search cache displayed a possible 2 December rate of 5.07%, while the directly opened and captured homepage showed a March 27 widget. The selected December table rendered zero rows. The 2 December value is therefore withheld. This is the latest exactly verified rate in this bounded check, not a claim that no later official observation exists.

## What this changes

A diversified global equity opportunity set remains available even when two individual companies do not meet a chosen return hurdle. Their company-specific WAIT decisions do not establish that the index is unattractive or that cash has the highest expected return.

The Treasury observation makes financing and opportunity cost explicit. It does not establish a portfolio choice. A ten-year Treasury has duration risk if sold earlier and is not equivalent to idle cash. A US-dollar government yield is not risk-free in rupee purchasing power. Taxes, conversion costs, inflation and reinvestment assumptions depend on the investor and implementation.

The ACWI ratios describe the broader opportunity set. Trailing and forward earnings are different denominators, and neither equals cash distributable to owners. Do not infer an expected equity return by taking the reciprocal of P/E. Do not compare the dividend yield with a bond's total return. Do not directly rank ACWI P/E against the company models' terminal multiples of funded enterprise cash.

No index total-return series or investable-fund implementation is modeled here. Index statistics omit fund fees, investor taxes and tracking costs. Currency denominations on index-linked products do not establish their hedging policy or the user's realized INR return. This note supports continued comparison across opportunities, without a portfolio allocation recommendation.

## Evidence custody

Four primary-source records are mapped in `sources.json`. The Fed H.15 original HTML was captured and its dated 5.06% cell checked. MSCI's direct download returned a challenge page and FRED's direct download returned HTTP503, so their readable official web-tool content is retained separately. No static MSCI factsheet PDF was recovered in this bounded pass. The Treasury stale page and failed current rendering are preserved as limitations. FRED and H.15 are the same underlying rate series, not independent observations.
