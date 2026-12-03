# Rational independent economic and numerical challenge

**Status: PASS for the stated conditional arithmetic. No required numerical correction.** The `WAIT_FOR_PRICE_OR_EVIDENCE` disposition is consistent with the model and its unresolved evidence. This review does not establish an investment return forecast, close the governance gate or rank Rational against the user's portfolio alternatives.

## What was independently checked

The standalone [review script](independent_review.py) imports no author functions. It rebuilds cash through a Decimal excess-treasury ledger and solves investor returns with a discount-factor polynomial. All 30 annual rows, both terminal conventions, per-share cash, terminal sensitivity, reverse-growth conditions, required multiples, costs, dividend haircuts and dated currency translation agree within the recorded tolerances. There are **3,193 checks and zero failures**, not 3,193 independent observations. The largest numerical difference is approximately `1.11e-11`. Separate temporary-directory execution reproduces `results.json` and `annual-cash-paths.csv` byte for byte under Python **3.12.14**.

The inspected issuer statements support these decisive bridges:

| Bridge | Independently checked result, EUR million |
|---|---:|
| September inventory + trade receivables − trade payables | 136.925 + 200.569 − 37.130 = **300.364** |
| Opening current and noncurrent income-tax liabilities less tax receivable | 25.712 + 0.907 − 3.255 = **23.364** |
| TTM CFO less gross capex, lease principal and interest paid | 288.153 − 42.196 − 12.444 − 1.467 = **232.046** |
| Working first-period narrow working-capital investment | **37.335**, including the **15.243** initial step omitted from v1 |

Source scope is RAT01, FY 2025 annual report, and RAT02, nine months to September 2026. Cash statement and interim balance pages were visually inspected. Annual notes independently confirm that interest receipts are investing cash flow, interest and lease principal are financing flows, and tax payments are already in operating cash flow. The model correctly keeps interest receipts separate and does not subtract the noncash tariff provision release from CFO again. The exact provision release remains undisclosed. The EUR 3.6 million illustration must not become a reported fact.

## Material economic challenges

**The main sensitivity is the durability and valuation of operating cash.** At an 8% discount rate, the modeled operating terminal value supplies **79.5% of five-year PV and 67.4% of ten-year PV**, before adding terminal excess cash. The current 30.2x multiple is an analytical ratio using normalized forward funded cash. Its denominator deliberately excludes the one-time initial NWC step. It is not a separately observed consensus multiple.

| Dependent working-case sensitivity | Five-year EUR IRR | Ten-year EUR IRR |
|---|---:|---:|
| Published 20x terminal convention | 1.72% | 5.45% |
| Retain current analytical 30.2x | 9.33% | 9.02% |
| Double fixed growth capital from 0.25 to 0.50 per incremental revenue | 0.58% | 4.79% |
| Maintenance 2.5% of sales, nonlease depreciation still 2% | 1.09% | 5.11% |
| Additional EUR 100 million opening-cash haircut | 1.45% | 5.35% |
| Recover only half the ending excess cash | 1.14% | 5.12% |

The working assumptions imply a **31.4% after-tax incremental return proxy**: `25% × (1 − 26%) / (0.25 + 0.24 + 0.10)`. This is an assumption-derived ratio, not measured project ROIC. It omits project timing and separate measurement of expensed capability investment. Funding the assumed capex does not prove that new factories, service capacity and products can earn those returns. Independent customer payback, repeat paid preference and actual incremental capital productivity remain the superior evidence targets.

The opening EUR 432.414 million cash bridge is arithmetically correct. The interim asset mix, capital restrictions and December availability are not fully verified. The haircuts are allowances whose sufficiency remains unproven. Their relatively small return effect does not excuse relabeling the bridge as reported distributable cash.

Lease treatment is internally consistent only while the assumed operating margin pays full cash rent, the depreciation addback excludes right-of-use depreciation and terminal margins continue to pay rent. A second lease-liability deduction would double count this treatment. The 26% tax assumption is an analytical future cash-tax proxy. The narrow NWC proxy also requires the explicitly stated neutral net flow from omitted operating assets, liabilities and provisions.

The payout rule is funded by total available cash, not necessarily by that year's funded owner cash. Success-period-one dividends exceed that period's funded cash by about EUR 3.9 million and consume opening excess treasury. This is permitted and remains funded. The success scenario also improves terminal assumptions, so its return is not a pure operating comparison. Personal taxes and actual trading/access costs remain outside the base results.

## Custody and reproduction limits

[review-results.json](review-results.json) records exact hashes for the reviewed model, report, decision, source ledger, draft archive and review script. The [source-custody receipt](source-custody-receipt.json) records the actual prepublication rehash of all **17 captured originals**. Portable reproduction verifies receipt and source-ledger consistency without claiming to rehash unavailable originals. No author file was changed. The v1 reconstructed calculator reproduces the retained result. This supports computational consistency, not exact custody of the original draft calculator. Its input/result bytes and reconstruction limitation remain separately disclosed.

Run `python3.12 review/independent_review.py` with **Python 3.12.14**, which the script checks explicitly. The numerical review uses the executing interpreter for isolated author reproduction. The packet verifier can separately rehash retained source originals when their directory is explicitly provided. Every scenario and sensitivity remains dependent on the same assumptions. Independent market-trial and validation-evidence increments are both **zero**.
