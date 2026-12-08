# Entry-price-only sensitivities

Research date: 8 December 2026. These dependent calculations isolate the effect of the verified completed NSE close. They are neither observed investment returns nor probability-weighted forecasts, and they do not refresh the operating cases.

## Price and identity

The retained [NSE archive](nse-bhavcopy-20261208.csv.zip) and [capture receipt](nse-bhavcopy-20261208.csv.zip.receipt.json) provide the completed 8 December CM EQ rows. The calculator checks the archive bytes and hash, then requires an exact match between the archived CSV row and each copied JSON row.

| Symbol | ISIN | Completed close, INR | Price used by original case, INR |
|---|---|---:|---:|
| CCL | INE421D01022 | 986.45 | 918.90, 30 November |
| PRICOLLTD | INE726V01018 | 632.60 | 611.85, 1 December |

The source URL is [NSE's 8 December bhavcopy](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261208_F_0000.csv.zip). Original bytes were captured on 8 December at 17:22:36 UTC. Close, last price and settlement price remain distinct fields.

## Pricol

The calculator reads the [2 December stored results](../../global-outlook-and-discovery-2026-12-02/pricol/results.json). For adverse, working and success, it selects only the central 16x Autotech / 14x retained illustration at five and ten years. It replaces the initial INR 611.85 payment with INR 632.60. Every later dividend and terminal receipt remains identical, including dilution, funding assumptions and issuer costs already embedded in those receipts.

For annual cash flows indexed from zero to H, the price-only IRR solves:

`0 = -632.60 + sum(receipt[t] / (1 + IRR)^t, t=1..H)`

The original annual indices are retained. There is no seven-day calendar aging, date roll or XIRR. This answers what the original hypothetical receipt path would yield at a different initial payment. It is not a new investment interval beginning on 8 December. The technology funding shock remains exhausted with null IRRs and no invented continuation.

The inherited investor return basis is before personal tax and dealing costs. Issuer cash taxes, leases, interest, capital spending and primary issuance fees are already charged in the original path. No new fee assumption is introduced. Hypothetical borrowing and equity funding remain assumptions, not confirmed commitments.

| Conditional case | Original five-year IRR | Price-only five-year IRR | Original ten-year IRR | Price-only ten-year IRR |
|---|---:|---:|---:|---:|
| Adverse | 3.69% | 3.00% | 5.47% | 5.12% |
| Working | 19.11% | 18.32% | 14.45% | 14.07% |
| Success | 28.23% | 27.38% | 19.83% | 19.43% |
| Technology funding shock | Null | Null | Null | Null |

## CCL

The calculator retains **133,527,920 issued shares from the prior case**. This is not a freshly verified current capitalization table. It reads the [original CCL results](../../option-economics-2026-12-01/fresh/ccl-results.json) and recomputes only three reverse requirements using a ten-year horizon, an illustrative 10% annual return and a 20x terminal owner-cash multiple. Annual owner-cash growth remains 5%, 10% or 15%.

With `q = (1 + growth) / 1.10`, the starting annual cash requirement is:

`F0 = (986.45 * 133527920 / 10000000) / (sum(q^t, t=1..10) + 20*q^10)`

Year-one cash is `F0*(1+growth)`. The terminal multiple applies to year-ten cash. All annual cash is distributed at each year end, and gross cash is not separately added. F0 must already be after necessary replacement and growth capital, working capital, leases, issuer taxes, debt servicing and employee claims. The original formula contains no shareholder personal-tax or dealing-cost adjustment. No new fee assumption is added.

| Annual funded owner-cash growth | Original starting requirement, INR crore | Price-only starting requirement, INR crore | Price-only year-one requirement, INR crore |
|---|---:|---:|---:|
| 5% | 602.29 | 646.57 | 678.90 |
| 10% | 409.00 | 439.06 | 482.97 |
| 15% | 278.43 | 298.89 | 343.73 |

The historical INR **408.729 crore** annual maintenance-and-tax diagnostic is carried unchanged in a separate object. It precedes growth investment, incremental working capital, debt principal and distributions. It is not evidence that any fully funded reverse requirement is met. This calculation does not rerun project economics or the company cash bridge.

## Reproduction and preservation

Run `python3 research/integrated/commitments-and-capacity-2026-12-08/price/calculate.py` from the repository root. Only the standard library is needed. The script hashes seven legacy files before and after execution, checks that every later Pricol receipt is identical and verifies the inherited CCL equation against its stored rows. Hashes are retained in inputs and results. Neither original calculator is imported or run.

The one new `results.json` is a dependent sensitivity artifact, with zero independent market trials and no validation-evidence increment. It requires independent review. An identical replay is allowed. A materially changed result cannot overwrite this artifact until the earlier variant is preserved. No accounting registry or handoff is modified here.
