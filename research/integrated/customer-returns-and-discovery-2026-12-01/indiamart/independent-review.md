# IndiaMART independent source and model review

Reviewed 1 December 2026 by the RateGain research lane, independently of the IndiaMART model author. Scope: selected treasury and employee-claim source facts, cash funding, reserve treatment, terminal value and return arithmetic. This is not a full customer, legal or management review. The reviewer changed no model, inputs or results.

**Conclusion:** the final model is internally consistent with its stated assumptions. It funds contract-liability movements, selected working capital, capex, leases, compensation, strategic spending and reserve growth. The final correction values income on the required reserve while adding only excess cash separately. No duplication of surplus cash or its future income was found. Working returns at ₹1,557.90 are **9.1733% / 9.2808%** over five / ten years. These are scenario returns, not expected returns or proof that the price meets the user's policy.

## 1. The reserve-income correction is economically coherent

During the forecast, treasury income is 3.5% after tax on beginning cash above the ₹100 crore base operating reserve. This income enters cash and distributions once. At exit:

`Business value = 20 × (next-year funded core owner cash + income on the required invested reserve)`

`Equity value = business value + end-of-year cash above the required reserve`

Only income on the required reserve above ₹100 crore enters the multiple. The required reserve principal is not separately added to equity. Conversely, surplus cash principal is added, and income on that surplus is not capitalized into business value. This closes the prior omission without capitalizing the full treasury income stream alongside surplus cash.

The terminal income uses the end-of-exit-year reserve, which is the beginning reserve for the forward year. The forward core cash flow separately pays the next year's reserve increase. This timing agrees with the annual model's use of beginning cash for yield.

| Working valuation component | Five-year exit | Ten-year exit |
|---|---:|---:|
| Next-year core funded owner cash, ₹ crore | 499.0492 | 661.6710 |
| Required-reserve income included, ₹ crore | 40.4259 | 52.2912 |
| Total forward cash capitalized, ₹ crore | 539.4752 | 713.9622 |
| Business value at 20x, ₹ crore | 10,789.5030 | 14,279.2436 |
| Excess cash added once, ₹ crore | 2,455.6672 | 3,515.0595 |
| Terminal share value before exit cost | ₹2,159.09 | ₹2,900.65 |

The 3.5% yield is an analyst assumption, not a guaranteed reinvestment rate. The amount invested remains subject to market, maturity, credit and liquidity risks. Treating the liquidity reserve as investable is also an assumption. The zero-yield, 5%-yield and reserve-fraction sensitivities show the consequences of changing those choices. Capitalizing required-reserve income at the same 20x as the core business is a valuation convention, not a legal or accounting requirement.

## 2. Entry normalization and retrospective versions

Opening required cash is ₹1,114.498 crore, comprising ₹100 crore plus 50% of ₹2,028.996 crore contract liabilities. The investable reserve generates assumed annual after-tax income of **₹35.50743 crore**. The working entry denominator is consequently:

`₹249.179367 crore normalized core cash + ₹35.507430 crore reserve income = ₹284.686797 crore`

The resulting entry multiple is **27.174794x**. The ₹249.179367 crore component excludes the one-time opening contract-liability-ratio and selected-NWC resets. Because working first-year revenue is flat, it can be interpreted as recurring cash with a stable starting balance sheet. It must not be called actual first-year funded cash. The latter is **₹101.306247 crore before treasury income**, after the forecast transition. Retaining the corrected entry multiple produces working returns of **14.4986% / 11.6797%**. This exposes the effect of valuation rather than treating the 20x choice as a business fact.

The following versions were independently recomputed in memory from the final calculator. They are retrospective assumption variants, not separate investment trials. No model file was changed to run them.

| Treatment | Working five / ten years | Success five / ten years | Adverse five / ten years | Severe five / ten years |
|---|---:|---:|---:|---:|
| Zero treasury yield, no reserve income capitalized | 6.9680% / 7.8187% | 12.6998% / 12.0001% | −11.5062% / −6.3725% | −25.3089% / −15.6353% |
| 3.5% yield during forecast, reserve income omitted at exit | 7.9149% / 8.7237% | 13.5957% / 12.8428% | −10.1217% / −4.8596% | −23.0797% / −13.1146% |
| **Final: 3.5% forecast yield and required-reserve income at exit** | **9.1733% / 9.2808%** | **14.9062% / 13.4139%** | **−8.9118% / −4.2664%** | **−22.1428% / −12.6343%** |

The final result corrects excess conservatism in the earlier version. It does not add a new customer-growth assumption or capitalize income on surplus cash twice.

## 3. Treasury reconciles to the headline, but it is not all surplus

The September 2026 consolidated interim notes are in INR million. The following values convert them to ₹ crore. Notes 8 and 11 reconcile to the investor presentation's rounded ₹3,234 crore headline.

| Component | ₹ crore |
|---|---:|
| Current investments, including TREPS | 3,008.706 |
| Cash and cash equivalents | 38.061 |
| Current bank balances including earmarks | 21.644 |
| Bank deposits with more than twelve months remaining | 72.351 |
| Financial-institution deposits | 92.828 |
| **Total before earmark exclusions** | **3,233.590** |
| Unclaimed dividend, employee trust and lien balances excluded | **0.486** |
| **Model treasury** | **3,233.104** |

The ₹92.828 crore deposits comprise PNB Housing Finance ₹54.491 crore, LIC ₹21.810 crore and Bajaj Finance ₹16.527 crore. TREPS of ₹9.199 crore is already included in current investments. Long bank deposits must not also be added a second time through other non-current financial assets. Strategic investments of ₹461.538 crore plus associates of ₹346.557 crore total **₹808.095 crore** and are separate from treasury. The model gives them no exit value.

The excluded ₹0.486 crore consists of unclaimed dividends ₹0.171 crore, employee trust bank balances ₹0.236 crore and deposits under lien ₹0.079 crore. Adding back the unpaid dividend within the selected liability-based NWC calculation avoids charging that excluded cash and the corresponding liability twice.

The source balance is not entirely immediately spendable bank cash. It includes securities, deposits and accrued income. The model therefore applies a ₹150 crore realization and market-value haircut and prefunds ₹147.816 crore comprising current tax ₹31.351 crore, employee provisions ₹65.817 crore and tax contingencies ₹50.648 crore. The contingency amount is disputed exposure, not a judicial finding or a certain immediate payment. The haircut is an assumption, not a precise assessment of liquidation tax or portfolio loss.

Available opening cash becomes **₹2,935.288 crore**. After the **₹1,114.498 crore** required reserve, opening excess cash is **₹1,820.790 crore**. The ₹3,234 crore headline is therefore unsuitable as an unrestricted distribution estimate.

Sources: [27 October 2026 condensed consolidated statements, notes 8, 11, 12, 16, 17, 18, 25 and 31](https://nsearchives.nseindia.com/corporate/INDIAMART_27102026152536_FinancialStatementsOct2026.pdf), [Q2 FY27 presentation, balance sheet and cash-use slides](https://nsearchives.nseindia.com/corporate/INDIAMART_27102026154148_InvestorPresentationQ2FY2026.pdf). The presentation filename says FY2026, while the document body is Q2 FY27.

## 4. Contract liabilities and service funding

The source describes contract liabilities as cash received ahead of services. They are not automatically equivalent to financial debt. The model carries them into annual cash flow through their actual assumed movement. As the advance-to-revenue ratio falls, cash is consumed. Required cash also changes, which can release part of the liquidity buffer. These are separate and offsetting effects, not a second cash receipt.

Selected opening other NWC is **−₹43.827 crore**. The model pays to transition this to 1% of revenue. At the terminal date, the forward cash measure includes changes in contract liabilities, other NWC and the reserve. It therefore does not assume that growing prepaid revenue or reserve requirements are free. Subtracting the entire opening contract liability again as a debt-like liability would create a different, potentially duplicative valuation convention unless the associated service and collection cash flows were adjusted.

The 50% reserve is an analyst liquidity choice. It is not a disclosed escrow requirement or a measured universal cost-to-serve percentage. Contract duration, refund behavior and new collections can differ from the scenarios. All four main paths remain above their assumed reserves, but the adverse and severe paths still destroy shareholder value. Surviving liquidity is not an attractive return.

## 5. Employee claims are bounded analytically, not established at 2%

The FY26 annual report states that the employee scheme provides **equity settlement and no cash-settlement option**. At 31 March 2026 it reported **427,751 SAR units** outstanding and zero ESOP options outstanding. During FY26, **25,787 SAR units produced 50,402 shares**, while **13,592 ESOP options produced 27,184 shares**. A one-unit-to-one-share conversion is therefore incorrect. A universal two-share ceiling also cannot be established from those historical exercises.

Two useful dated scale comparisons are:

- Applying the actual FY26 SAR exercise ratio to all March-end units would give approximately 836,061 shares, or **1.39%** of September issued shares. This is only a historical conversion illustration, not a forecast or maximum legal entitlement.
- The H1 interim EPS calculation adds **187,902 weighted potential shares**, approximately **0.312%** of September issued shares. It is a period-weighted accounting measure, not a complete future-claim inventory.

The September issued denominator of **60,143,148 shares** includes 4,924 shares held by the employee trust. The model uses the issued denominator and adds an analyst **2% ownership buffer**, with 0%, 1% and 3% sensitivities. That is a conservative assumption, not a source-established 2% liability or contractual ceiling.

Future compensation is fully charged inside modeled operating margins. Some overlap is possible between a generic current-claim buffer and the future service cost of existing unvested grants. The model should therefore retain its sensitivity presentation rather than claiming an exact grant-by-grant economic settlement. No nonexistent cash-backstop obligation is added.

Sources: [FY26 annual report, employee benefit scheme and note 28](https://nsearchives.nseindia.com/corporate/INDIAMART_02062026160515_Submission_of_AGM_Notice_and_AR.pdf), [H1 statements, notes 12 and 25](https://nsearchives.nseindia.com/corporate/INDIAMART_27102026152536_FinancialStatementsOct2026.pdf).

## 6. Verification and final hashes

`python calculate.py --check` reproduced the published results. Independent arithmetic checks covered all **44 annual rows** across four cases, including the forward year required by terminal valuation, and all **eight main horizon valuations**. Cash, contract-liability movement, NWC movement, reserve movement, treasury income, excess cash, terminal reserve income, IRR and 10% / 12% / 15% reverse-entry identities reconciled. Both 0.5% transaction costs are included. No model edit was made by the reviewer.

| Final artifact | SHA-256 |
|---|---|
| `calculate.py` | `3d9150419fcdc04890c0604610a155acf237522167e6a6ef610a06ddc1184989` |
| `inputs.json` | `a5016e816ab2b3dde588fa9c34651a081ef32b84d90dd22126efd13f2298240c` |
| `results.json` | `f4cafd0b327b25919891159803c4a1ebf942990e57ea19a9c7cf03f7b37d369d` |

Selected source bytes were also hashed during review:

| Original | SHA-256 |
|---|---|
| H1 consolidated interim statements | `8b3461fb3419fb928ab6aa606dee3633dd7226417a5cd299d4467b48f80a7841` |
| FY26 annual report | `88220f123e7fcace610c445e1dab29ce31f3a6441e7ae006c5033ad06c092bd6` |
| Q2 FY27 presentation | `f79f2a46976455866a07a6a4f237f97a7bd38e4bc1189135dafe855711df939f` |

Hash verification establishes the exact local documents examined. It does not independently validate every issuer statement. The future supplier funnel, ARPU, margins, investment yield and capital-allocation discipline remain assumption-dependent. No forecast calibration, independent market outcome, portfolio authority or live trade follows from this review.
