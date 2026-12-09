# Author review: Wärtsilä funded cash case

Assessed 9 December 2026. Final numeric version is **v3**. Disposition remains **WAIT_FOR_PRICE_OR_EVIDENCE**. This is a full conditional underwriting case with unresolved evidence gates, not an allocation or trading instruction.

## Corrections were retained

Three author model executions occurred. The arithmetic code is unchanged across them. The source perimeter and normalization were corrected before delivery.

1. **v1 used 123 of continuing-group nonlease D&A.** The forecast operating perimeter contained only Marine and Energy. The addback incorrectly retained 15 of disposed Portfolio depreciation, amortisation and impairment. Exact inputs, code, output, CSV and then-current narrative are preserved in [the v1 archive](drafts/v1_before_depreciation_scope_correction/receipt.json).
2. **v2 used 108.** The independent reviewer derived Marine 120 − 90 + 87 = 117 and Energy 36 − 24 + 24 = 36 from Q3 2026 segment disclosure. Total core depreciation, amortisation and impairment was 153. Subtracting all continuing ROU depreciation of 45 removed the disposed Portfolio perimeter. Exact numerical files and a copy of the distinct v2 independent receipt are preserved in [the v2 archive](drafts/v2_before_impairment_allowance/receipt.json). The live narrative had not yet been synchronized at that moment, so the archive receipt says so.
3. **v3 uses an assumed 101.** Core D&A includes impairment. Starting operating margins are treated as normalized indicative post-IFRS 18 assumptions, so an impairment already excluded from those margins must not be added back twice. The model subtracts a 7 allowance from 108. FY2025 total impairment comparability adjustments of 35 included 30 identified Portfolio impairments, leaving at most 5 outside Portfolio. All 2 of the nine-month 2026 continuing adjustment is also reserved. The model takes no credit for the uncertain earlier nine-month core allocation. This overcovers the rounded rolling-period uncertainty. It does not claim that the issuer disclosed an exact 101 recurring nonlease depreciation figure.

The separate Q3 2025 original identifies 17 of MES impairment out of 19 total impairment adjustments. A preliminary, unexecuted proposal to subtract the residual 2 in the rolling allowance was rejected because its complete segment allocation was not established. That reasoning correction produced no model output and no fourth author execution.

| Executed version | Working five-year cash IRR | Working ten-year cash IRR |
|---|---:|---:|
| v1 initial | 10.0815% | 10.1410% |
| v2 core perimeter | 9.5223% | 9.8612% |
| v3 final | 9.2573% | 9.7283% |

The first source correction reduces the working five-year result by about half a percentage point. The additional normalization allowance reduces it further. The judgment remains conditional and price sensitive through all three versions.

## Independent review

The reviewer reconstructed the equations without importing the author's calculator. Separate v2 and v3 executions are retained. The current [v3 receipt](../customer-value/wartsila-review-v3-results.json) reports:

- 30 core annual rows and 51 dependent rows, including the partial funding-failure row.
- Both five-year and ten-year terminal conventions, all investor flows, entry references, multiple sensitivities, FX transforms and CSV identity.
- 6490 numeric comparisons, zero reported errors and maximum absolute difference 7.27595761418e-12.
- Zero independent market trials or predictive validation evidence.

The numeric pass does not validate source accounting judgments, capital productivity, margin realization, customer payback or future market prices. Those remain substantive assumptions and review questions.

## Accounting and funding decisions

| Topic | Author treatment and limit |
|---|---|
| Continuing perimeter | Marine and Energy revenue and margins. Portfolio and consolidated storage removed. Segment rounding difference of 1 is retained explicitly. |
| IFRS 18 | Current indicative 12.3% and 15.3% margins and terminal targets use the same post-change presentation. The CFO slides do not supply a complete comparable-versus-reported restatement. Formal March 2027 restatement is a future gate. |
| Joint ventures | No JV profit, cash dividend or asset value is added. Valo cash support is an explicit use with zero terminal value. |
| Opening cash | September 2,469 excludes 246 held-for-sale storage cash. It is a dated opening proxy under zero uncaptured interim net cash flow, not verified December liquidity. |
| Advances | Existing runoff is a cash use separate from incremental growth working capital. Remaining advance balances are assumed replenished through ongoing contracts. No assertion that all original obligations have been discharged. |
| Fixed capital | Total capex is the maximum of the sales envelope, maintenance plus program floor, and maintenance plus growth need. The 280 announced program is not added twice. Paid-to-date overlap remains unresolved. |
| Leases | All continuing ROU depreciation of 45 and FY2025 consolidated principal plus interest of 57 are proxies. Exact core-only allocation is unavailable. The full cash rent is charged and no second terminal lease debt deduction is made. |
| Share compensation | Expense remains an economic cash charge and receives no addback. No new dilution assumes cash settlement or equivalent repurchases within that charge. Accounting grant-date cost does not guarantee future market-price repurchase funding. The additional 0.25% annual uncompensated dilution probe remains separate. |
| Other claims | Normal warranty, pension and other employee expenses stay in margins. Additional warranty and Valo support are stressed. Actual future payment schedules and pension cash are not fully reconciled. |
| Debt | All 319 nonlease principal is repaid in year 1, with 4% interest and 1% fee allowance. This synthetic acceleration is not an assertion that every contract can be prepaid at that price. No new debt funds core paths. |
| Reserve | Higher of 600 or 10% of sales. This is an analytical operating reserve, not a disclosed covenant. |
| Terminal | Next-year owner cash funds 3% ongoing growth, capex, working capital, rent, tax and reserve growth. Only excess retained cash is added. Neither historical advance inflows nor the 0.52 special dividend is perpetuated. |
| Failure | A joint capital-cycle shock breaches the assumed reserve and stops before any terminal valuation. It is not equated with legal insolvency because actual committed facilities may be available. |

## Evidence limits that can change the decision

The next full annual report after Valo closes should reconcile continuing cash, advance deliveries, remaining capex, JV support, warranty and pension payments, leases, ordinary distributions and debt terms. The service thesis needs paid renewal economics and contribution after performance risk, with independent buyer evidence. New power-equipment capacity must be tested against actual customer demand, competing turbines, storage, grid connections and flexible computing.

The capacity source's +35% and +30% technical increments are retained separately. Its 2.2x output statement uses 2025 operational output as the base. No 65% sum or quantified utilization bridge is asserted without an established common denominator.

## Reproduction and payload identity

Author numerical runtime: **CPython 3.12.14**, standard library, `math.fsum` for additive financial aggregation. Executed command from repository root:

```bash
/workspace/scratch/1e14f1e75cd7/work/global-cash-20261209/runtime/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12 research/integrated/global-cash-and-customer-value-2026-12-09/wartsila/calculate.py
```

| Current numerical file | Bytes | SHA-256 |
|---|---:|---|
| [inputs.json](inputs.json) | 12,741 | `14d2d2437b69c54525a990caa0be1b555aad6487156750cda134614fb1a3301c` |
| [calculate.py](calculate.py) | 16,359 | `8b723ea28060a31c10f5d27037171aa8e695f69a355fef5c2bc2bd7df92c3818` |
| [results.json](results.json) | 183,097 | `d2b17315ba36c455ce71efa72ae53b695cae9a929f72a60fc20a912c15be7c79` |
| [annual_ledger.csv](annual_ledger.csv) | 41,101 | `1e7cd2b49ad933f494cc58c390bbcb83e435e91725742464b46e1a266786fb01` |

[sources.json](sources.json) records 15 original payloads totaling 73,166,642 bytes, with URLs, exact capture times, absolute and packet-relative paths, source roles and limitations. The complete payloads are supplied to root for durable archiving. Source hashes establish retained bytes, not the truth of an issuer assertion.

Execution accounting for this lane is **three author model executions plus two separate independent reviewer executions**. A duplicate copy of the v2 review receipt in the archive is not another execution. One reviewer's invalid historical runtime path failed before Python or output creation. Formatting the note and source manifest did not rerun the model. All cases and sensitivities are dependent on one valuation exercise, adding no independent market observations.
