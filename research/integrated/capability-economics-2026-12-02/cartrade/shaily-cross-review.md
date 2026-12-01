# Independent review of the Shaily model

Reviewer: CarTrade underwriting researcher. Date: 2 December 2026 IST. Files reviewed read-only in the sibling Shaily lane: inputs.json, calculate.py, results.json and README.md.

## Result

No arithmetic or finite-financing blocker was identified. A read-only full build under Python 3.12.14 exactly matched the saved results.json. An independent opening-to-closing cash reconciliation across the scenario rows had no material residual. Working normalized-cash returns reproduced at −4.012899% over five years and +3.064540% over ten. Success reproduced at +7.744727% and +13.423567%. Adverse reproduced at −21.130846% and −7.845776%. Failed commercialization reaches the model's hard cash failure in year 2 and receives no conventional horizon IRR.

## Economic checks

Capacity is constrained by nameplate capacity and assumed effective utilization. Additional capacity is paid for one year before the volume requires it. The year 11 and year 12 lookahead prevents a year 10 exit from benefiting from unfunded subsequent capacity. The disclosed India and Abu Dhabi projects are distinct from later additional capacity.

Taxes, working capital, capitalized development, maintenance, expansion, quality costs, legacy claims and mandatory principal repayments precede distributions. New debt pays half-year interest, including the final draw used to close a financing need. Incremental project borrowing and equity are capped. The fixed rescue issue price is not altered when reverse entry prices are calculated.

Customer advances remain inside working-capital obligations. The prior-record dividend is deducted from opening cash, with a sensitivity for the uncertain overlap with other financial liabilities. No separate royalty value is added on top of healthcare revenue. Lease cash is modeled without a duplicate lease-debt deduction.

The normalized terminal uses unlevered cash and deducts financial debt once. Excess cash is added once and earns no separately capitalized treasury yield. The preserved-entry EV/EBITDA comparison uses the same entry convention at exit. The narrative distinguishes that premium-retention case from the normalized-cash multiple.

## Material limitation discussed with the author

Terminal growth capex at 45% of incremental revenue is an assumed mature capital-efficiency ratio. It is not an observed contractual cost and need not equal the device-capacity formula used during rapid expansion. The separate continued-growth valuation is therefore important. The narrative explains that normalization can mechanically release cash by reducing growth, and shows the return change explicitly. This is a model assumption to monitor, not a discovered arithmetic error or a reason to replace the whole case with an unsupported point estimate.

The healthcare revenue per device is a blended planning proxy. It does not establish the selling price or royalty rate of an individual device. The independent recall evidence is presented at product/lot scope, and the note avoids asserting that Shaily manufactured or caused the affected lots without evidence. Project debt, future equity and quality/exit costs remain assumptions.

This review verifies the internal financing and valuation logic. It does not independently repeat the entire source-capture process, establish forecast probabilities, give a legal or product-safety opinion, or authorize an investment.
