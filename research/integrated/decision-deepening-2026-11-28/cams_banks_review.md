# Focused final review: CAMS and banks

Review date: 28 November 2026 UTC, 29 November IST. Reviewer: bank research agent, independently reviewing the root CAMS case. The root analyst separately reviewed the bank model, maturity formula and current RBI payout buckets. File fingerprints and exact calculations are recorded in [cams_banks_review.json](cams_banks_review.json).

## Finding

**No material numerical correction or change in disposition is required within this review's scope.** The CAMS memo agrees with its current model at the stated rounding. Its saved `calculations` object exactly reproduces `cams_model.py`. The complete `banks.json` also exactly reproduces `banks_model.py`. No case input, forecast, valuation or frozen document was changed during this review.

| Item checked | Reconciled result | Source or method |
|---|---:|---|
| CAMS TTM owner PAT / operating cash | ₹511.4802cr / ₹513.5328cr | FY26 minus H1FY26 plus H1FY27, consolidated originals |
| CAMS TTM cash taxes | ₹166.2049cr | ₹164.0401 − ₹82.5036 + ₹84.6684 |
| CAMS TTM selected cash | ₹311.6227cr | CFO less ₹161.3382cr PPE/software and ₹40.5719cr full lease/borrowing cash |
| CAMS pre-WC cash after cash taxes | ₹586.7610cr | ₹752.9659cr pre-WC cash less actual cash taxes |
| CAMS September issued shares | 24.8418378cr | 247,984,498 March shares + 433,880 H1 shares |
| CAMS starting diluted claims | 25.0cr assumption | Q2 owner PAT / rounded diluted EPS gives 24.9510816cr weighted proxy, with a conservative starting allowance |
| CAMS treasury pool / excess allowance | ₹875.0971cr / ₹640cr | ₹641.8296cr before rounding after disclosed/assumed deductions |
| CAMS base returns | 0.7658% at5y / 6.7999% at10y | Current executable cash-flow model |
| CAMS 10-year entry at8% /10% /12% | ₹667.65 / ₹564.52 / ₹479.52 | Same current model, memo rounds to ₹668 /₹565 /₹480 |
| CAMS reverse10-year10% hurdle | 35.6412x cash or46.2313% pre-WC after-tax margin | Separate one-variable solves, not simultaneous assumptions |
| KFin selected H1 cash | ₹161.372cr versus ₹128.513cr | Consolidated cash flow, source units million converted to crore |
| CDSL TTM owner PAT / P/E | ₹504.91cr /60.1448x | Parent-owner PAT,20.9cr shares, official ₹1,453 close |
| CDSL H1 selected cash / zero-WC diagnostic | ₹423.05cr /₹211.16cr | ₹478.16 − ₹48.97 − ₹5.47 − ₹0.67, then remove ₹211.89cr positive WC |

The official NSE EQ closes independently match ₹740 CAMS, ₹989 KFin, ₹1,453 CDSL, ₹1,593.40 ICICI and ₹857.25 HDFC. `ClsPric` was used, with security identifiers and27November date checked.

## Source and ownership checks

The CAMS annual report's bank-balance note puts ₹2.2879cr of March margin money within other bank balances. Its ECS, stamp collections and unpaid dividend accounts are instead in other current assets. The ₹67.1974cr old dividend payable to NSE Investments is outside the model's ₹875.0971cr September cash/current-investment/other-bank-balance pool. The memo correctly avoids subtracting that restricted account a second time. The October results confirm the ₹3.25 dividend and13November record date, which precede the modeled purchase. The ₹150cr operating reserve and use of March restriction detail remain assumptions, not a September treasury certification.

The CAMS cash-flow statements remove treasury interest, dividend and investment gains before operating cash. The model credits opening and retained cash once at exit, with zero assumed treasury return. Full lease cash is deducted in annual cash flows, and lease debt is not subtracted again. Employee claims affect both dividends and terminal proceeds. A parent-owner profit bridge is not confused with total group PAT.

KFin's ₹161.372cr uses consolidated CFO ₹233.374cr less PPE17.192, intangibles41.914, lease principal10.237 and lease interest2.659. Prior-period128.513 reconciles on the same basis. Ascent changes the perimeter, so this is not an organic cash-growth calculation. The ₹676.281cr other noncurrent financial liabilities and ₹550.86cr presentation cash headline are correctly distinguished. The review does not establish the precise acquisition-claim valuation.

CDSL's owner PAT bridge is ₹456.13 − ₹242.58 + ₹291.36 = ₹504.91cr. Its cash-flow original confirms the ₹211.89cr positive working-capital movement, including ₹269.43cr growth in other liabilities. The memo correctly avoids presenting either cash diagnostic as sustainable parent-distributable cash. KFin PDF48 and CDSL PDF14 were independently visually checked for the units, columns and cash-flow rows.

## Limits that remain material

**Tax allocation:** CAMS uses all reported cash taxes after removing treasury income from pre-WC cash. Tax attributable to treasury is not separately reallocated. The36.79% TTM cash-margin anchor is therefore a conservative historical after-tax cash proxy, not a clean operating tax-rate normalization. No unsupported tax add-back was made.

**Forward economics:** segment weights applied to TTM, fee erosion, platform costs, growth, acquisition budgets, minority allowance, dilution and terminal multiples remain analyst assumptions. A funded acquisition budget does not prove the assumed non-MF growth. The price PASS conclusion is a scenario-based decision, not a calibrated probability of underperformance.

**Bank boundaries:** current bank values and dispositions remain unchanged. The HDFC RWA-definition/initial-capital limitation, incomplete ICICI issued-share bridge, terminal market-return sensitivity and HDFC conduct/succession gate stay explicit. Source capture failures are not counted as completed original-PDF checks. Root review of the maturity formula and RBI buckets is documented in `banks.json`.

This was a focused source/claims and economic-consistency review. It was not an exhaustive audit of every corporate disclosure, a fresh legal opinion, a portfolio suitability assessment or an additional research workstream.

## Primary sources used

- [CAMS FY26 annual report](https://nsearchives.nseindia.com/annual_reports/AR_29393_CAMS_2025_2026_A_10969318_15062026213013.pdf), PDF305–306 and339–340.
- [CAMS H1FY27 signed results](https://nsearchives.nseindia.com/corporate/Nandhini_29102026171916_Outcome_of_Board_Meeting.pdf), covering letter and PDF7–10.
- [KFin Q2/H1FY27 presentation and financial statements](https://nsearchives.nseindia.com/corporate/KFINTECHNSE_26102026203237_Intimation.pdf), PDF20,47–48.
- [CDSL Q2/H1FY27 signed results](https://nsearchives.nseindia.com/corporate/CDSL_31102026141138_OutcomeBM31102026_Signed.pdf), PDF10 and14.
- [Official NSE27November bhavcopy](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip), EQ rows and closing-price field.
