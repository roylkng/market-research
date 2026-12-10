# Independent CCL review

**Disposition: pass the bounded capital-choice analysis. No material arithmetic defect found. Its conclusions must retain their conditional scope.**

This review reconstructs the two principal physical strategies and four financing variants using Decimal arithmetic. It does not import or run the author's calculator. One review invocation is retained in `execution/v1`, with [the compact output](execution/v1/review-results.json), source/input hashes and [execution receipt](execution/v1/run-receipt.json). The preserved [review program](review.py) uses CPython 3.12.14.

## What was independently established

| Question | Independent finding |
|---|---|
| Is customer demand matched? | Immediate ownership and the three-year bridge each deliver 92,100 tonnes over the same 20-year calendar. The bridge covers 1,800 tonnes in year two, 1,800 in year three and 1,500 in year four while the later plant ramps |
| Is the unit conversion correct? | Tonnes × 1,000 kg × rupees/kg ÷ 10,000,000 rupees/cr. The mature ₹220/kg owned EBITDA assumption gives ₹112.2cr EBITDA at 5,100 tonnes |
| Is working capital fully represented? | Owned raw inventory, WIP/finished inventory, supplier advances and receivables, less raw supplier payables, produce ₹160.810685cr at mature volume. Contracted finished coffee carries its purchase-cost inventory, full sales receivables and supplier credit. The deposit is separate |
| Is the timing consistent? | The next operating year's working capital is funded one period in advance. Working capital and deposits are released at the common final horizon under the stated full-recovery assumption |
| Is financing actually repaid? | Both term and working-capital debt end at zero. The term loan is repaid in seven equal installments. Negative working-capital debt changes repay the revolving facility, including its full outstanding amount at exit |
| Does the bridge beat immediate ownership at working terms? | At 10%, cash-only NPVs are −₹154.152338cr for build-now and −₹164.343640cr for the matched bridge. The bridge needs approximately ₹95.355944/kg retained spread before fixed oversight to match build-now at the ₹220/kg owned assumption |
| What makes owned investment worthwhile? | Zero 10% NPV requires about ₹280.321153/kg mature owned EBITDA under these exact costs, tax, replacement, working-capital and terminal conventions |
| Is the favorable countercase preserved? | At ₹300/kg owned EBITDA, the 10% NPVs are +₹50.29cr for immediate ownership and +₹17.04cr for the bridge. Higher contribution can reverse the working-case conclusion |
| Does the current stock price reconcile to the cash illustration? | The 10-year, 10% cash growth, 10% investor return and 20x exit illustration requires ₹442.021925cr starting fully funded cash before dealing costs and about ₹445.72cr with 0.5% entry/exit costs. The separately reconstructed ₹408.729cr diagnostic remains before growth and principal |

The execution made 3,672 numerical comparisons against the retained author output and annual ledger. The largest absolute difference was approximately ₹5.55 × 10⁻¹³ crore. Those comparisons are dependent verification, not additional independent investment observations or evidence of forecasting skill.

## Economic interpretation

**The comparison repairs a genuine strategic omission.** A temporary production bridge followed by a gradually ramping owned plant can require contract availability for several years. Calling it a one-year bridge without showing the later shortfall would understate the cost of customer continuity. The author's one-year bridge with a slow ramp explicitly leaves 3,300 tonnes unserved. Its faster-ramp case restores volume by assuming a stronger first operating year, which remains a separate capability assumption.

The two-year outsourcing-and-stop case earns a small positive finite NPV but abandons 86,700 tonnes of later modeled opportunity. It is useful as an option comparison. It is not a like-for-like replacement for the full growth strategy. The simple 50% JV halves both capital and cash entitlement, so splitting ownership alone does not improve underlying project returns.

The working-capital build is economically preferable to a flat unexplained allowance. It still depends on a specific contract structure. In this case the outside manufacturer owns and funds the beans until delivery of finished coffee. A tolling arrangement in which CCL owns the raw coffee would need a different working-capital schedule. Likewise, full customer recovery, immediate cost pass-through, no decommissioning cost and no additional preproduction operating cost are assumptions, not protected outcomes.

Two valuation details need to remain explicit:

1. **Financing-case NPVs use the same discount rates as the cash-only comparison.** The lower capital call is useful, and interest, taxes and principal are charged correctly. The resulting higher equity NPV does not by itself establish risk-adjusted enterprise value creation from borrowing. The author's main economic comparison correctly uses cash-only NPVs.
2. **The owned EBITDA/kg sensitivity changes selling realization while raw and processing costs remain fixed.** Receivables change with that realization. It is therefore a contribution/price scenario, not a pure factory-efficiency change. The approximately ₹280/kg checkpoint must be interpreted on that basis.

Zero base plant salvage at the common horizon penalizes the younger delayed asset. The author includes a positive salvage sensitivity and identifies its after-tax cash convention. Sustaining investment is funded, but the model denies extra depreciation tax benefit on that expenditure. Those choices can depress the calculated return. In the other direction, constant nominal operating costs, full working-capital collection and no closure cost can favor it. The conclusions should not be presented as a measured plant IRR or an assertion that CCL destroys value.

The favorable ₹300/kg case matters because the working ₹220/kg is not observed project profitability. The existing business, already installed capacity, customer qualification and future better-priced contracts can support an investment thesis not captured by this one hypothetical plant. Conversely, the presence of undrawn credit cannot validate low project contribution or finance every simultaneous use of cash.

## Source and claim boundaries

All seven local source originals match the author's recorded SHA256 values. That is byte-custody verification, not independent acceptance of every disclosed statement. I separately read the December rating's liquidity and competition discussion, including PDF pages four and five. It supports substantial group undrawn limits, the Vietnam working-capital component and continuing sensitivity to working-capital demands and debt-funded capex. It is not a plant sanction letter.

The root competition note was read. Its Tata historical capacity disclosure, later expansion wording and current solubles-volume observation have different dates and scopes. They support a real competitive response without proving that a particular factory is currently commissioned or that industry demand is exhausted. The LDC source has web-text inspection but no retained publisher bytes. That limitation must remain visible.

Actual new-project cash prices, customer orders, contract renewal, liability allocation, borrowing eligibility and lifetime contribution remain unverified. The review accepts them as declared scenarios for a decision comparison. It does not grant a purchase clearance for CCL or certify the completeness of the source search.

## Presentation and accounting

The preserved author's `total_principal_cr` field means **term-loan principal only**. Its schema note properly corrects the broad label without changing historical execution bytes. Working-capital repayment is separately present in the annual ledger and was independently reconciled to advances. Do not label this field as total debt service.

The final free-text semantic finding in the preserved reviewer output abbreviates the cost-inclusive cash reference incorrectly as ₹445.7171cr. Its structured `group_reverse_cash` calculation correctly gives ₹445.7177599958528cr, or ₹445.72cr rounded. This is a narrative precision error, not an arithmetic discrepancy. The actual executed output and its receipt remain unchanged.

One independent review result artifact was created. There was no author replay and no failed review execution. The original files were not edited. To reproduce the review, invoke `review.py --output-dir <new-empty-directory>` from the repository with CPython 3.12.14. Add `--check-originals` when the captured raw files are present. Custody checks are recorded in the receipt, while deterministic numerical comparisons remain reproducible without those optional original files.
