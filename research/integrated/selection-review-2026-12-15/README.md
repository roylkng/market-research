# Does promotion improve on discovery?

15 December 2026 IST · Assisted Indian equity research · Price observations through 14 December

**Keep the business research. Test the decision to promote a company separately.** The five names advanced for conditional policy review beat the index in four cases. Only ICICI Bank exceeded the average price change of the other companies evaluated with the same delayed entry date. This is a reason to measure the selection step prospectively. Three overlapping start dates cannot distinguish a selection problem from sector exposure, noise or a horizon mismatch.

## Who beat which alternative?

The table assigns each candidate the mean price change of the other first assessments sharing its proxy date, then averages across candidates. Positive gaps favour the candidates. Returns are price changes in percent and differences are percentage points. These are research labels, with no purchases or subsequent trading assumed.

| Original conditional group | Count | Price change | Nifty 500 | Other reviews | Gap vs index | Gap vs other | Beat other mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| Policy review | 5 | +0.59% | +0.49% | +3.14% | +0.10 | −2.56 | 1/5 |
| Research watch | 4 | +5.32% | +1.68% | +2.11% | +3.65 | +3.22 | 2/4 |
| Both, descriptive only | 9 | +2.69% | +1.01% | +2.68% | +1.68 | +0.01 | 3/9 |
| Both excluding R Systems | 8 | +0.79% | +0.89% | +2.80% | −0.10 | −2.01 | 2/8 |

The 28 other reviews are unique. Their weights change with the dates of the candidates included. The policy subset draws on 17 of them. On 23 November both R Systems (+17.86%, research watch) and Roto Pumps (+17.18%, other review) began from the same proxy date. Crediting the first while ignoring the second would flatter the process. Neither move establishes a business outcome.

| Proxy close | Other reviews | Other mean | Policy candidates | Research watches |
|---|---:|---:|---|---|
| 23 Nov | 11 | +1.74% | None | CAMS +5.57%, CMS +0.62%, R Systems +17.86% |
| 26 Nov | 4 | +3.70% | HDFC Bank +1.51%, ICICI Bank +4.18% | None |
| 1 Dec | 6 | +1.90% | Garware −6.86% | None |
| 2 Dec | 7 | +3.21% | RateGain +2.08%, FIEM +2.02% | IndiaMART −2.77% |

**Sensitivity.** On 10 December the policy gap was −2.74 points. On 14 December it was negative on all three policy dates. It was −3.15 against first WATCH/WAIT labels alone, −2.30 against date medians, −1.22 dropping the strongest alternative each date and −1.01 excluding Garware alone. Weight each date equally and the gap is −3.59 for policy and −1.53 across both groups. All variants were selected after seeing outcomes. They share issuers and calendar risk, so counting them as independent trials would overstate evidence.

## What the two extreme observations mean for valuation

These are price sensitivities of the linked models. We have not refreshed earnings, rebuilt merger terms, verified every subsequent filing or changed the prior business assumptions. No probabilities or capital decisions follow. [Repricing calculator](reprice.py) reproduces all eight Garware and three R Systems original returns before changing the reference.

**R Systems at ₹280.93.** Holding the [20 November model](../discovery-continuation-2026-11-20/fresh/README.md) distributions and 20 November 2031 endpoint fixed, the base annualized return falls from 10.59% to **7.32%**. Downside and upside now give −9.00% and +16.81%. The base uses 6% growth, 19% cash EBITDA margin and 12× forward owner cash. A 10% illustrative discount rate gives ₹250.29 on 14 December. That is a valuation sensitivity, not a replacement for the original ₹210–220 review zone. Keep the price or evidence watch. Look for organic growth near 8%, normalized cash margin near 19.5% and dilution consistent with the model. Higher headline EBITDA driven by currency would not resolve that question. Actual days divided by 365.25, before personal tax and trading costs.

**Garware at ₹7,057.50.** The same price looks attractive or demanding depending on how much expansion can be repeated. The [1 December funded model](../option-economics-2026-12-01/garware/README.md) retains dividends, cash, financing, annual periods and terminal multiples. The 10% rate below is a sensitivity only. No personal taxes or extra trading charges are added.

| Unchanged operations | Exit multiples, 5y / 10y | 5y annualized | 10y annualized | Entry consistent with 10% over 10y |
|---|---|---:|---:|---:|
| Repeat expansion, working | 35× / 30× | 17.35% | 13.54% | ₹9,670 |
| Slower repeat expansion | 30× / 25× | 10.50% | 9.08% | ₹6,493 |
| Announced capacity, 3% annual realization growth | 35× / 30× | 12.90% | 7.60% | ₹5,676 |
| Announced capacity, flat realization | 35× / 30× | 9.88% | 4.86% | ₹4,401 |

The capacity cases still assume a 25% EBIT margin at maturity and premium exits. They are optimistic in those respects. Retain conditional review. Monitor actual qualified sales, yield, cash spent and channel costs relative to the ₹191 crore line and its claimed ₹450–500 crore sales potential. The [1 December leadership change](https://nsearchives.nseindia.com/corporate/GRWRHITECH_01122026131831_GHFL_Changes_in_Management_Signed.pdf) makes delivery and controls under the new chair worth tracking, with no inference of effectiveness from appointment alone. Preserve the separate December trading-control and October boiler follow-ups. Neither a lower quote nor a short-period loss resolves them.

## Change the next decision

1. Freeze the alternatives at the time of review, including rejected companies and the best comparable business. Record sector, size, leverage, liquidity, valuation and the reason for choosing one over another. A bank versus a software exporter is a weak control.
2. For each promotion, specify one operating claim with a reporting period, baseline, failure condition and expected link to funded per-share cash. Score the business forecast independently of price. If the business works but the share lags, revisit entry expectations before revising the discovery logic.
3. Preserve the original decision and separately log changes before execution. Compare candidates against the broad total-return index, matched alternatives and a simple valuation baseline after dividends, corporate actions and realistic costs. Record cash drag only for a defined portfolio with an explicit allocation rule.
4. For new orders, test size against equity, payment delays and replacement obligations before adding to the shortlist. [Pace and Dynacons](contracts.md) illustrate the difference. Keep diversified exposure and cash allocation separate from individual company reviews.

## Reproduction and limits

[Inputs and public record links](inputs.csv) · [Per-company results](results.csv) · [Replay](replay.py) · [Earlier seven-company comparison](../market-transitions-2026-12-14/performance/price-followthrough-2026-12-14.md)

The 11 December research scorecard contained 128 episodes across 92 symbols. Its 11 first-positive labels in main history include a withdrawal before the proxy (Control Print) and one with no original forward session (Pricol). Freeze the remaining nine, including recovered FIEM, irrespective of later reversals. Exclude open PRs, development records, duplicate first assessments of positive names and later revisions. Keep all remaining main first assessments on the four proxy dates irrespective of action. The WATCH-only sensitivity uses original labels even if subsequently revised. A proxy is the first trading close strictly after the record's India calendar date. It is not proof of delivery or an execution price.

The input columns retain the earlier 10 December endpoint, delayed price change and excess from the scorecard. Extend each growth factor by the 14 December close divided by the 10 December close. Extend the corresponding Nifty 500 price series by 24,223.10 / 24,111.90. The [10 December level](https://www.finduniya.com/market-summary/2026-12-10) also reconciles to the archived 30 November level and the earlier scorecard's −1.139411% change. The [14 December stock archive](../market-transitions-2026-12-14/performance/BhavCopy_NSE_CM_0_0_0_20261214_F_0000.csv.zip) and [index](../market-transitions-2026-12-14/performance/ind_close_all_14122026.csv) are retained. The 37 joins are unique NSE CM/STK/EQ/F1 observations by symbol on 14 December. ISIN in inputs describes that endpoint only. Historical identity, splits, distributions and corporate actions across the full windows have not all been independently reconciled. Earlier rounded inputs can affect final decimals.

Run python3 replay.py, python3 reprice.py and python3 contracts.py here. This exploratory comparison uses overlapping, very short windows ending on a common date. It neither opens a frozen outcome nor changes the registered seven-name 63/126/252/756-session horizons, whose primary 252-session measurement is still immature. Market-wide discovery recall and after-cost selection skill remain unknown.
