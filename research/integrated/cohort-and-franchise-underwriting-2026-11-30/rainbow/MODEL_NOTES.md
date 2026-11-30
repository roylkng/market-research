# Deterministic model specification

## Reproduce

Run `python calculator.py` in this directory with Python 3.12.14. The calculator uses only the standard library, reads `assumptions.json` and writes the JSON/CSV outputs next to it. No network calls or random numbers occur. The published input file is the complete scenario configuration. Edit `assumptions.json` to explore alternatives. Prior numeric v 1.0 is retained under `revision_history/v1.0/`.

The model spans ten anniversary years from 30 November 2026. It is not a forecast of ten reported fiscal years. An opening within an analytical year receives half a year of operations. The funding convention aggregates annual cash flows and charges interest on opening financial debt. It does not establish intrayear cash availability, actual borrowing facilities or the timing of every contractor payment.

## Operating bridge

The starting annual operating anchor is twice H1 FY27 revenue,2,036.016 crore. Reported LTM revenue is 1,923.357 crore and is separately shown. Annualizing H1 is a current portfolio run-rate convention, not an assertion that healthcare is nonseasonal or that the trailing year earned that amount.

For each cohort:

`revenue = weighted operational beds × occupied fraction × ARPOB ×365 /10,000,000 × calibration`

The calibration factor is 1.0033103, reconciling rounded cohort data to the reported revenue anchor. ARPOB already incorporates the reported business revenue per occupied bed day. Outpatient, fertility and pharmacy revenue are not added a second time. The issuer's definitions and rounded cohort tables do not permit a clean per-service reconciliation, so this small residual is disclosed rather than described as a new revenue source.

Capacity beds differ from weighted census operational beds. The existing 1,550 mature beds support 1,202 operational beds. The 635 emerging beds support 476. The 370 new beds have 208 weighted operational beds in H1, inferred from the group total. Model operating-bed ratios of new capacity settle around 78%, with slower effective staffing under failure. Occupancy is applied to operational beds, never to the full headline capacity.

Existing cohorts are held as fixed starting groups. Their future occupancy is modeled explicitly. Hospitals are not automatically moved into a high-margin category because time passed. The 2025 acquisitions are split from organically developed emerging hospitals, with separate economic ownership. New identified hospitals and additional speculative sites have their own opening dates, ramp curves and cash budgets.

## Cost bridge and clinical capability

Doctor fees are split analytically into 14% of revenue and a fixed retainer cost per operational bed. The fixed amount is calibrated so total base doctor cost equals twice the reported H1 expense 528.236 crore. The split is not a disclosed contract formula. It exposes the important mechanism: a specialist roster has a cost before a new hospital has enough patients.

Materials are 13.6% of revenue, another 8% covers variable operating costs, and fixed non-doctor costs are calibrated to the rounded mature/emerging/new after-rent margins. The 4.89 crore remaining EBITDA rounding residual is allocated to the mature cohort. These allocations reproduce the reported group anchor, not audited site accounts. New hospitals have separately assumed staffing costs and 2% of project cost expensed before opening.

Doctor wages grow 6% in the viable paths and 7% in failure. Other fixed costs grow 5% in working/success,5.5% in underwriting and 6.5% in failure. These are explicit assumptions. Rent escalates 5%. Additional spending absorbs excess operating leverage above the scenario margin caps. The model does not let increasing occupancy and ARPOB mechanically create 40% after-rent hospital margins.

**Cash rent treatment is internally consistent.** H1 cash lease interest 43.202 plus principal 10.775 totals 53.977 crore, effectively equal to the 53.98 crore EBITDA reconciliation. Existing rent is therefore charged in operating costs and escalated. New leased hospitals incur rent. The two owned Gurugram buildings have construction capex and nonlease depreciation instead. Short-term rent is already within operating expenses. No 968.223 crore lease-liability deduction is applied again to terminal value.

## Capital and ownership

Identified new capacity totals 1,190 beds. The temporary 25 managed Indore beds generate no underwritten earnings. They are replaced by the 100 bed independent facility, not counted as 25 plus 100. The ultimate identified total is 3,745 owned/leased capacity beds plus 130 Madhukar beds already outside the operating denominator. The working path adds 600 further fully funded beds by year 8. Success funds 1,125 discussion beds by year 6 and another 800 by year 9. Underwriting gives no value to unsigned additional expansion.

Mumbai is the one retained current project with a specific disclosed total cost 90 crore and parent funding 68.4 crore. Other current budgets are assumptions informed by that anchor, hospital type, owned-versus-leased buildings and the old 450 crore NCRannouncement. They are not updated management commitments. The two NCRbuilding/equipment budgets total 410 crore before crediting existing construction and before future inflation. Previously paid land 176.652 crore is not charged again. The current 102.91 crore CWIP is credited once, using a disclosed analytical project allocation. Remaining construction costs inflate 5% per year to opening, with 30%/50%/20% paid across the two pre-opening years and the opening year. For near openings, earlier allocations fall into year 1.

Maintenance and refurbishment capex is 4.5% of revenue in working/success,5% in underwriting and 5.5% in failure. Nonlease depreciation is 5.7% of revenue, anchored to the FY26 expense and the interim portfolio. A separate 6% maintenance sensitivity is included. This simplified renewal convention may understate a concentrated equipment replacement cycle or overstate spend in newly commissioned buildings. Routine repairs already in operating costs are not added again as a separate charge.

Working capital is funded with each operating path, including a minimum inventory/receivable amount per staffed bed. The opening owner proxy is 63.93076 crore. The disclosed 65.908 crore group proxy excludes capital-goods creditors and financial liabilities. Minority buyout transfers previously funded working capital. The model does not charge that transfer as fresh working-capital investment on top of the purchase price.

Profit and routine capital are allocated to economic owners. Warangal and Guwahati start 76% owned, Nellore 64%, Mumbai 76%. The mature cohort uses an aggregate 99.7% profit allocation proxy for the small Rainbow Speciality minority, not a claim that every site has that ownership. Partial-interest partner funding is assumed proportionate. Mumbai's disclosed budget supports that treatment. A sensitivity makes the parent fund all minority maintenance and project capital without acquiring their extra earnings.

The put rights for the 2025 acquisitions become exercisable after five years. Modelyear 4 settles both 24% interests for twice the September 45.998 crore liability proxy, or 91.996 crore, and increases their ownership to 100%. Success pays 2.5 timesbook. A3 timesbook sensitivity is shown. The contract price formula is unresolved. An actual different settlement date or valuation can change the cash path. All H1 acquisition cash already spent is excluded from future needs. Nellore's remaining 1.330 crore contingent consideration is funded in year 1.

## Liquidity, debt and equity

Opening owner liquidity 450 crore is an assumption below visible parent cash/funds 315.020 plus cash-flow-derived FDprincipal 148.652. The 13.672 crore holdback covers restrictions and uncertainty. All subsidiary liquidity and accrued interest are excluded. This differs deliberately from the companywide 542.8 crore headline. A strict 311.347 crore parent cash/funds case and an explicitly optimistic all-group-headline upper bound are supplied.

The minimum operating cash buffer is 7% of owner revenue. Cash earnings fund maintenance, growth, working capital, acquisitions and minority settlements. Surplus repays bank debt before dividends. Dividends target 13% of positive post-interest owner operating earnings only when the buffer remains available. Remaining cash earns 4.5% pretax, taxed in cash. It is valued separately from hospital operating earnings. Future cash is neither presumed distributed early nor credited twice.

Financial borrowing capacity is 1.0 times owner after-rent EBITDA in failure,1.25 times in underwriting and 1.5 times in working/success. Debt costs 9%–11.5%, depending on the case. These are modeled financing constraints, not approved facilities. Borrowing above the calculated limit is unavailable. A falling current-year limit does not automatically accelerate existing debt because covenant terms are unknown, which is a risk in failure.

Rescue equity is capped at 300 crore gross for the entire path. It is issued at a 35% discount to a conservative 16 times operating-earnings valuation, capped at the current reference share price, with a ₹10 minimum issue-price convention. Gross raised cash incurs a 3% issuance fee. The floor is not evidence that investors would supply funds. Shares and cash fees are both explicit. If no lender or investor supplies the assumed money, failure would arrive earlier.

`reserve_breached` means the company cannot preserve the chosen operating buffer. It is distinct from `funding_failed`, which requires cash belowzero after available financing. Failure breaches the buffer in year 5, exhausts cash in year 6 and assigns no residual shareholder franchise value thereafter. No infinite rescue stream or undocumented parent support is allowed. Later zero operating values indicate the modeled financing stop, not an assertion that all physical hospitals cease to exist without recovery to creditors.

## Shares and compensation

Reference issued shares are 101,566,639. Trust-held 402,578 shares are kept in the denominator, giving no permanent-buyback valuation credit. Remaining 2023 stock units are modeled as 14,965 new shares with ₹10 exercise proceeds. The ESOP2025 market-purchase mechanism does not automatically create new issued capital. Known granted options, forfeitures and the H1 grant mismatch remain visible in the input file. A conservative maximum-authorized fresh-issue envelope is a sensitivity, not the base description of that plan.

The model retains all compensation expense within operating costs and makes no SBCaddback. Its 0.1% annual dilution afteryear 1 is an additional conservative reserve for future, currently unspecified fresh-share awards. It does not pay for or replicate the current treasury scheme. Since existing margins already include employee compensation, this is intentionally more conservative than simply projecting the current scheme. A zero-incremental-award-dilution sensitivity makes the extra burden visible. No cash credit is granted for those hypothetical awards.

## Valuation and reverse solutions

Owner operating earnings are after cash rent, nonlease depreciation and a cash tax charge, before financial-debt interest and before treasury investment income. Tax is charged on each positive cohort EBIT. Current losses do not immediately create cash tax refunds. No deferred-tax asset is added to terminal equity.

`terminal equity = owner operating earnings × terminal multiple + surplus cash − financial debt − any unsettled put liability`

Minority earnings are removed before this calculation. Lease liabilities are not deducted because rent is already charged. Operating cash reserves are excluded from surplus cash. Annual dividends plus terminal per-share value determine shareholder IRR. Rescue equity and future employee dilution change the share count held against each original share.

Working uses 30 times after-tax owner operating earnings at year 5 and 25 times at year 10. Underwriting uses 27/23, success 38/32 and failure 16/14. These are analytical ranges, not peer-derived fair-value facts. They acknowledge a still-growing specialist franchise while allowing lower value for a more mature future business. Even 25 times is a premium: its 4% earnings yield requires durable cash conversion and continued growth. For illustration, a static Gordon relationship with a two-thirds payout and 8% growth supports 25 times only at about a 10.7% discount rate. The success and constant-multiple cases need continued reinvestment opportunities and favorable franchise duration, not just a final good quarter.

The comparable starting operating multiple is 47.11, whereas the unadjusted reported LTM owner P/Eis 43.84. Those are different denominators and are labeled. Results include the same starting operating multiple at exit, plus 20–45 times. This prevents hiding the strength of operating compounding behind one chosen de-rating assumption.

Entry values at 8%,10%,12% and 15% are sensitivity calculations, not a user-specific required return or universal hurdle. Root's CCIL context is a dated opportunity-cost comparison only. The reverse growth solver holds funded beds, utilization, costs and exit assumptions fixed and solves constant ARPOB/mix growth. The reverse utilization solver holds ARPOB growth fixed and shifts every operating cohort's occupancy. It flags both group and individual cohort values above the 60% reference. This is a diagnostic reference, not a physical ceiling. Later management commentary allowed mature hospitals above it. Mathematical brackets and achieved returns are checked. These diagnostics do not establish physically feasible patient demand.

## Decision-relevant simplifications

The model is decision analysis, not a financial-statement forecast. It lacks an audited hospital-level cost ledger, exact deposit restrictions, put-price formula, quarterly funding schedule and contracted physician retention data. Constant ratios for nonlease depreciation and refurbishment do not replicate an equipment asset register. A child-development or fertility success must appear through mix, occupied capacity, cash and staffing, not a separately added narrative option. Shareholder cash can also be wasted in future acquisitions. The base value assumes accumulated surplus survives intact, so capital discipline is part of the thesis.
