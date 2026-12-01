# Independent KFin model review

Reviewed on 2026-12-01 by a separate research agent. Scope: the authored assumptions, calculator, annual cash schedule and saved outputs. This review establishes internal consistency after corrections. It does not validate future growth, margins, the Ascent purchase formula or shareholder returns.

## Findings and corrections

1. **Material option-reserve unit error corrected.** The first version charged ₹24.5176 crore for 2,501,792 options at ₹980. The intended gross reserve is ₹245.175616 crore. The calculator now derives the reserve as option count × fixed reference price / 10,000,000. Starting usable treasury is ₹205.453384 crore after the ₹30 crore restriction allowance and option reserve. This is an intentionally conservative gross economic allowance, not an actual payable or an option fair-value calculation. It grants no strike proceeds and can overlap options exercised since March or costs already embedded in future compensation margins.

2. **Terminal cash now funds required cash-buffer growth.** The first version capitalized owner cash before the annual increase in its required operating buffer, although interim distributions funded that increase. The revised terminal base subtracts the buffer increase. Required cash is not also added as surplus at exit. Lease obligations are not deducted again because cash lease expense is already paid.

3. **Pre-completion Ascent claims are explicitly allowed for.** Annual note 42 supports anticipated-acquisition accounting and 100% consolidation but does not establish rights to all cash before the remaining shares are acquired. The revised model subtracts a gross cash allowance using beginning-period residual stakes of 49%, 49%, 32.667% and 16.333% of Ascent EBITDA after the tax proxy in years 1–4. It takes no maintenance or growth-capex offset. This is a conservative scenario allowance, not an assertion of contractual dividends. It ends after the modeled full acquisition, avoiding a perpetual minority haircut.

4. **Funding language narrowed.** The algorithm withholds distributions toward future purchase payments. It does not have enough opening cash to prefund every future payment immediately. Future operating cash completes funding when payments are due. The revised economic-contract statement reflects this. Following this review finding, the author also changed `forecast_clock` to describe a distribution reserve target. That final wording-only change does not alter any numerical output, calculator, results or annual schedule.

## Final reproduced outcomes

All outcomes below use the same 30× terminal owner-cash multiple, ₹980 reference price, 0.5% entry and exit costs, and the revised option, minority and buffer treatment.

| Case | Five-year modeled IRR | Ten-year modeled IRR | Annual funding failure |
|---|---:|---:|---|
| Slower | -8.84% | -0.05% | None in modeled periods |
| Working | -0.72% | 7.29% | None in modeled periods |
| Successful international scaling | 6.31% | 12.80% | None in modeled periods |
| Working with ₹500 crore additional purchase payments | -1.33% | 7.04% | None in modeled periods |

The original pre-review output is superseded. The direction of the conclusion survives the corrections. Stronger international operations can create substantial value, but a strong business outcome is still needed for a strong shareholder outcome at the reference price.

## What was independently checked

The reviewer rebuilt the model in memory without modifying the authored inputs or calculator. The rebuilt object exactly matched the saved `results.json`. Across 60 annual rows, covering the three main cases and three sensitivities, cumulative opening cash plus operating cash less purchase payments and distributions reconciles to closing cash. Revenue components sum correctly. Minority allowances end after period four. All modeled purchase payments finish before both terminal dates. No external debt or equity is inserted.

For both horizons, terminal value equals the multiple times owner cash after buffer growth. Distributions and exit proceeds enter the shareholder cash flows once. The operating buffer is excluded from excess cash. The IRR discounted cash-flow residual is below ₹0.0000001 per share. The historical H1 bridge subtracts cash PPE, software and both lease components. Its book-tax and SBC adjustment is labeled a diagnostic.

## Remaining economic limits

- ₹700–1,100 crore Ascent payments are scenario inputs, not a disclosed contractual floor or ceiling. EBITDA-linked pricing can transfer some operating upside to the seller. The actual formula still matters.
- The tax rate, tax-depreciation ratio, future leases, cash compensation, software expenditure and working-capital ratios are modeled proxies. A 28% tax assumption is not a jurisdiction-by-jurisdiction cash-tax reconciliation.
- A 30× terminal multiple is a common comparison assumption. The 20/30/40/60× sensitivities are necessary context. None is independently established as a future market price.
- Funding passes annual period-end tests, not intrayear liquidity or legal upstreaming tests. Zero minimum headroom above the buffer mainly reflects the policy of distributing surplus, not proof of a real liquidity breach.
- No test result establishes that international growth, high margins and lower capital intensity will occur together. The success case remains an explicitly favorable operating combination without an assigned probability.

## Reviewed model snapshot

| File | SHA-256 at review |
|---|---|
| assumptions.json | `6f5503ad4bd6b4830e12000df1ca665adf4af3438a76bd10882def672a024527` |
| calculate.py | `96b05546c6d0d3896604a5d49a16f896c9ea6b9e392b88659a0c9b3fa5e1fa38` |
| results.json | `8a7269438cb38c1522c464a92a36db6b174e14c85836de2b3afc313e1d7d361c` |
| annual.csv | `e2410fe4df2270d130cb4073ad00b755ff46de95b6d955179054c656006f2324` |

These hashes identify the reviewed local model state. They are not proofs of original corporate source verification.
