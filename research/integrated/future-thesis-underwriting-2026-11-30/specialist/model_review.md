# Model review and corrections

## Current accounting conventions

1. INR crore for money and crore shares for ownership, producing rupees per share. All source units are converted explicitly. Neuland's forfeited share capital is excluded from live shares.
2. Group financials and wholly owned subsidiary evidence are used for both active cases. There is no material noncontrolling claim in the inspected group sources. Rainbow is separate and its minority interests are not ignored in the bounded note.
3. Operating EBIT excludes other income. Garware's provisional ₹11 crore tariff adjustment concerns the benefit described as retained by the October call. Exact H1 allocation is not separately disclosed. No anticipated Q3 benefit is removed from H1.
4. Forecast EBIT includes normal R&D, channel, compensation and operating costs. Depreciation is added back once. Total capex is maintenance plus investment for sales above the previous peak, subject to spending floors. Recovery below existing peak sales does not require the same capacity to be purchased again. No extra ROIC reinvestment deduction is imposed on the same cash flow. Floor spending may cover land, R&D, qualification and new product configurations, and is not banked as guaranteed immediately fungible sales capacity.
5. Working capital begins at actual inventory plus receivables less trade payables. This is a proxy and omits other operating assets and liabilities. Additional5/10 percentage-point requirements are stress-tested in the same output artifact.
6. Restricted/earmarked cash is excluded as documented or explicitly reserved. Terminal business value receives only cash above the5% sales operating reserve. Entry EV and new-equity issue valuation use the same reserve logic. The reserve remains required operating capital.
7. Opening debt includes lease liabilities. Future total capex includes economic asset replacement, including leased assets. There is no second rental or lease-value deduction. This pro forma is not a contract-by-contract lease amortization model.
8. Debt interest is9% on average beginning/end balances, solved with funding balances. Debt is capped at1.0x EBITDA. Any residual gap requires equity at an explicitly assumed contemporaneous operating valuation, with3% issue costs. No assumption that credit/equity is already committed is made.
9. Cash earns zero in the model. Terminal cash is not also capitalized in operating earnings. Dividends are paid only from positive free cash when no new funding is required.
10. Exit multiples are operating EV/NOPAT. A constant-entry-multiple counterfactual and ±5x exit sensitivity reveal how multiple changes influence returns. Price-implied growth solvers check both a valid bracket and the achieved target.

## Review corrections

An initial internal output added all terminal cash despite retaining an operating reserve. Root review identified this inconsistency. The current model excludes the reserve from terminal surplus, applies the same convention at entry and at equity issuance, and retains the earlier output in `review_history/superseded_pre_review_results.json`. It is not a current valuation.

The initial new-equity issue calculation also used a floor of10% of present equity capitalization. This arbitrary floor was removed. Current issue valuation uses the stated contemporaneous NOPAT multiple and net financial claims after the reserve, with only a numerical ₹1 crore safeguard if the implied value is nonpositive. In the actual modeled paths that safeguard is not the economic issue-price anchor. Neuland failure dilution consequently increased from the preliminary13.6% to approximately16.0%.

An explicit conservative underwriting comparison was added for each business. This separates a plausible strong working path from the less optimistic path used to assess whether present price offers enough room. None receives a probability. These are part of the same discretionary calculation, not independent validation data.

Independent industrial-lane review identified that the failure case charged growth capex during a recovery below the starting sales base. The current calculator tracks the previous sales peak. This reduces Neuland failure cumulative capex from ₹1,699/₹3,387 crore to ₹1,567/₹3,255 crore over five/ten years, and changes its annualized returns from −24.1%/−8.7% to −23.8%/−8.6%. Early funding gaps still require about ₹386 crore of gross equity and 16.0% dilution. Working and conservative underwriting paths are unchanged. The treatment does not assume product-specific capacity, qualification spending or new-site investment is interchangeable.

## Verification

The calculator asserts the annual cash identity and nonnegative minimum reserve, debt-cap compliance and financing convergence for every company/case/year. It verifies each reverse-growth solution meets the target. Re-running from the retained assumptions regenerates all current numerical tables and cash-flow rows deterministically. Parent review examined the initial cash treatment and reverse solver.

The remaining limits are economic, not solved by more arithmetic tests: future customer volumes and margins, investment asset turns, actual cash restrictions, intrayear funding timing, covenants, unknown issue prices, contract-level lease schedules and terminal market valuation. The funding paths are conditional economic balances. They are not evidence that a future lender or investor will provide the required funds.
