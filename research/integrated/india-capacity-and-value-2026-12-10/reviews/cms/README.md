# Independent CMS review

Reviewer: `ccl_matched_capacity`. Date: 10 December 2026. **PASS for the stated numerical and source scope. No material arithmetic, unit or share-denominator correction requested.** This is a dependent review of an analyst case, not independent evidence that the forecast earns its return.

## What was independently reconstructed

The review did not import or execute the CMS author calculator. It rebuilt annual sales and capex from closed-form growth factors, calculated cash taxes and customer financing, funded distributions and operating reserves, and reconstructed diluted per-share receipts. A separate discounted-cash algorithm solved returns. Fourteen annual paths were checked, covering the three core cases and the stated challenges.

The reverse-capex budget was tested with a different method. While all distributions are funded and tax depreciation remains a separate fixed proxy, a change in capex has a linear effect on retained cash and horizon owner cash. A closed-form marginal-capex calculation reproduces the author's bisection results. The complete comparison has a maximum numerical difference of less than ₹0.000000001 crore. This tolerance is arithmetic, not precision about the future.

| Decision measure | Independently reproduced result |
|---|---|
| Working return, 5 / 10 years | 9.77% / 9.60% |
| One-year ₹125 crore capex benefit, then normal spending | 10.08% / 9.70% |
| Recurring initial ₹125 crore capex, growing with sales | 15.52% / 12.39% |
| Retained current analytical operating valuation | 12.06% / 10.28% |
| Initial recurring capex allowed for 10% return, 5 / 10 years | ₹197.31 crore / ₹190.38 crore |
| Initial recurring capex allowed for 12% return, 5 / 10 years | ₹172.77 crore / ₹136.47 crore |
| Trailing cash after selected uses, before acquisition cash | ₹143.802 crore |
| Trailing operating denominator after full lease and residual finance cash | ₹545.468 crore |
| Current selected operating multiple | 5.8629× |

The calculation includes 0.5% entry and exit costs and excludes personal taxes, matching the author's convention. The current analytical multiple is not a conventional exchange EV/EBITDA quote. Lease cash is funded in the denominator and future cash paths, so the opening lease liability is not deducted a second time.

## Primary-source checks

The FY26 annual report's PDF page109 and H1 report's PDF page9 were rendered and visually inspected. Their cash, capex, lease and signed share-compensation amounts agree with the input units. H1 profit and balance-sheet pages7–8 were read as source text. In particular, the negative H1 employee-option adjustment is retained with its sign, rather than added back as a positive expense.

The June19 issuer allotment filing was read independently. It reconciles March shares164,637,541, less4,939,126 buyback shares and plus365,000 new option shares, to **160,063,415**. The original SBI capital-page image independently corroborates that denominator before and after the December2 market sale. That sale supplies no issuer capital. This is denominator corroboration, not a fresh audit of all unexercised awards.

Both RBI original HTML payloads were rehashed and their total rows parsed separately. Header units are value in thousands of rupees. Columns23/24 identify debit-card ATM withdrawals. October2026 volume420,397,672 and value₹232,892.2068 crore compare with October2025 volume463,633,544 and value₹250,321.4543 crore. The changes of−9.33% and−6.96% are correct. The series is provisional and bank/card specific. It must not be described as all cash usage, CMS revenue or a same-machine transaction series.

The source hashes and exact author input/output hashes are pinned in `input.json`. The original-byte checks ran in this review's recorded invocation. A future portable numerical replay without those originals does not repeat the visual/source adjudication. The web provider could not open the June PDF, but the already captured original was available and read locally.

## Economic challenge and retained limitations

The duration distinction is valid. A one-year spending saving mainly accumulates as terminal cash. Persistently lower spending also increases the annual cash base being capitalized at exit. Applying one fiscal year's low capex guidance forever would materially overstate the evidential support for the stronger case.

The recurring ₹125 crore path remains an **unverified capital-intensity scenario**. It may underfund physical replacement, and its separate tax-depreciation allowance can exceed current investment. Existing assets can legitimately sustain that difference for a period, but the model does not establish its duration. The author makes this limitation prominent, alongside the more demanding recurring-investment cases.

Large retained cash balances receive full par credit in the primary case and no interest income. That is a capital-allocation convention. The25% cash haircut and current-valuation alternative usefully bound it, without proving the retained funds will be returned or reinvested well.

The historical ₹143.8 crore selected residual and modeled ₹262.8 crore first-year owner cash are different. Promotion still relies on a credible cash-spend and collections normalization. This source question should not become an arbitrary demand for several more quarters or proof of misconduct. The required evidence is a sufficiently specific reconciliation of spending, customer financing and renewal contribution.

## Execution record

One successful independent numerical invocation ran with CPython3.12.14. `review.py`, `input.json`, `review-results.json`, stdout, stderr and `execution-receipt.json` preserve the calculation and its exact inputs. No earlier failed numerical review or silently discarded alternative exists. Author files were not edited. No new independent market trial, FDR evidence, portfolio decision or schedule change is created.
