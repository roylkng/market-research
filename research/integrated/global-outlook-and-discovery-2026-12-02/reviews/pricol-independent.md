# Pricol independent review

Reviewed 2 December 2026 by the global-discovery lane, independent of the case author. Scope is the funding model, ownership, terminal treatment and whether the narrative distinguishes assumptions from evidence. This is not a full independent re-underwriting of every source or a forecast-validation exercise.

**Conclusion: no blocking arithmetic or ownership error found. Promote to active underwriting is supported as a conditional opportunity. The financing and operating evidence gates remain necessary.** Baseline input SHA-256: `e4a5dc87c087bb5230c3967dfcf9d6da883d5d109e4962b33a9cb99c55bae2f8`.

## What was independently checked

Cash and debt were reconstructed from all **247 annual ledger rows**. The largest differences were below ₹0.0000001 crore. Gross issuance divided by the assumed issue price creates shares, while cash after the 2% issuance fee funds operations. Dividends and terminal equity both use the diluted count. One original share owns one share in each future entity, without double-counting a retained parent investment in Autotech. I reproduced **19.11% five-year and 14.45% ten-year IRRs** and independently solved the investor cash-flow equations.

I also rehashed and read the original scheme and actual 13 November board outcome for the 1:1 entitlement, cancellation/ownership boundary, borrowing allocation and absence of primary transaction consideration. The statement that promoter sale proceeds do not fund the companies is supported. The scheme's asset-based general-debt allocation is distinct from the illustrative 60/60 model allocation.

## The material conditions behind the return

| Issue | Independent finding |
|---|---|
| Primary capital is genuinely paid for | Working Autotech raises ₹430.39cr and retained Pricol ₹145.54cr. Legacy ownership falls to 88.80% and 93.78%. No seller proceeds or free sponsor cash enter the ledger. |
| Capital must arrive at specific times | Autotech requires about ₹185.63cr, ₹234.19cr and ₹10.57cr in model years 2, 3 and 4. Retained Pricol requires ₹34.23cr and ₹111.31cr in years 1 and 2. These dates are funding conditions, not executed subscriptions. |
| Debt caps also imply refinancing access | Autotech draws ₹80cr in each of years 3 and 4 while repaying ₹80cr scheduled principal and holding gross debt at its ₹800cr cap. Retained Pricol similarly redraws ₹50cr in year 2. A ceiling is not a committed revolving facility. This dependency should remain explicit in the integrated conclusion. |
| The ramp is economically significant | From the stated opening run-rate proxies, first-five-year revenue CAGR is **12.12% for Autotech and 19.86% for retained Pricol**. Capacity availability does not establish this utilization or customer purchasing path. |
| Valuation remains mostly a future sale | The working five-year path has no distributions and 100% terminal receipts. The ten-year path has 96.06% terminal receipts. The model pays for reinvestment, but still relies on durable terminal earnings and a buyer's valuation. |

Issue prices of ₹280 and ₹180 refer to the hypothetical future entities. They are not the current combined trading price. The author's lower-issue-price sensitivity appropriately exposes additional dilution. Minimum-cash requirements, interest on full new drawings, separate pools and finite failure stops are present. These are strengths of the model, not proof that lending or equity facilities exist.

## Additional dependent sensitivities

The reviewer held the working revenue/capital rules constant and used the author's calculation functions. These are **dependent conditional sensitivities**, not forecasts, independent trials or new empirical evidence.

| Condition | Five-year IRR | Ten-year IRR |
|---|---:|---:|
| Author working baseline, 16× / 14× exit | 19.11% | 14.45% |
| Freeze each segment's margin at its year-one level, same exit multiples | **15.15%** | **12.33%** |
| Reduce all working margins by 2 percentage points and use 12× / 10× exits | **6.12%** | **8.12%** |

The first sensitivity shows that the opportunity does not rely exclusively on margin expansion. The joint stress shows why the central outcome is not a safe yield or a return floor. The retained business ramp and future financing remain important even when margins are held flat.

## Terminal cash convention

The baseline adds all closing cash to terminal equity, including the required operating minimum. That is consistent with a conventional all-cash EV bridge, but an excess-cash valuation convention would add only cash beyond the operating minimum. Excluding the minimum reduces the five-year result to **18.86%** and the ten-year result to **14.34%**. This small convention sensitivity does not overturn the conclusion. It should not be represented as independently distributable cash already available to the investor.

No Pricol baseline file was edited. [pricol_review.py](pricol_review.py) writes [review-results.json](review-results.json), records the reviewed hashes and asserts the author files remain unchanged. It preserves the two operating sensitivities, the terminal-cash convention sensitivity and issuance timing. Python 3.12.14 was used.

The publication should retain the distinction between a **financing-feasible hypothetical path** and a **financing agreement supported by actual evidence**. The current active-underwriting classification makes that distinction and does not reject the company merely because the final allocation is unknown.
