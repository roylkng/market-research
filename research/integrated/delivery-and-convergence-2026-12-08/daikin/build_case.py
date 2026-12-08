"""Render the case and evidence inventory from frozen numerical outputs."""
import csv
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
d=json.loads((ROOT/'inputs.json').read_text())
r=json.loads((ROOT/'results.json').read_text())
fmt=lambda x:f'{x:,.2f}'
pct=lambda x:'Not funded' if x is None else f'{x*100:.2f}%'
wp=r['scenarios']['working']
sp=r['scenarios']['success']
ap=r['scenarios']['adverse']
def case_table():
    lines=['| Conditional path | Primary 5-year JPY IRR | Primary 10-year JPY IRR | Retained current 5-year | Retained current 10-year |',
           '|---|---:|---:|---:|---:|']
    for name,p in r['scenarios'].items():
        vals=[p['horizons'][h]['conventions'][c]['irr_jpy'] for c in ('primary','retained_current') for h in ('5','10')]
        lines.append('| '+name.title()+' | '+' | '.join(pct(x) for x in vals)+' |')
    return '\n'.join(lines)

lenses=[
 (1,'Market, sector and opportunity cost','MIXED','A global equipment and service exposure can benefit from cooling, replacement and electrification. Residential cyclicality, energy prices, competition and yen translation still affect cash. Compare the same-currency return with diversified Japan exposure and other funded candidates. No relative-return forecast has been established.'),
 (2,'Customer need and growth','SUPPORTED','Measured thermal performance and controls savings support the underlying job. They do not establish affordable installed economics for every customer. Existing customer demand is stronger evidence than the new AI architecture announcement.'),
 (3,'Competition and value capture','MIXED','Parts and maintenance can be attractive, but current commercial-solutions gross margin is similar to equipment overall. Installer-owned service relationships and lower-cost efficiency measures restrict automatic supplier capture.'),
 (4,'Leadership and strategic judgment','MIXED','Management delivered scale and disclosed missed profitability targets. Europe overcapacity and North America residential weakness test investment judgment. The current correction has not yet produced its full targeted return.'),
 (5,'Integrity, incentives and minorities','MIXED','No misconduct finding is established here. Named antitrust allegations and an unquantified exposure remain separate open gates. External oversight and revised incentives improve structure without proving conduct or outcomes.'),
 (6,'Team depth, culture and succession','MIXED','Named CEO, COO and CFO responsibilities plus local management delegation support institutional depth. Acquired-team retention, service productivity and succession execution are insufficiently measured.'),
 (7,'Stakeholder reputation','MIXED','Customer participation and researcher measurements support specific applications. A supplier-contracted study, corporate awards or management culture claims cannot establish group-wide customer trust or employer quality.'),
 (8,'Capital allocation and owner economics','MIXED','The working and success cases fund the stated model envelopes by staging paid acquisitions and limiting distributions. The adverse case misses the acquisition budget. Maintaining the illustrative dividend floor exposes a separate funding requirement.'),
 (9,'Expectations and valuation','ADVERSE_EVIDENCE','Primary funded-cash returns remain below the illustrative8%-12% nominal JPY analytical hurdles. Retaining the current high cash valuation creates a credible positive countercase. Neither convention is an observed future price.'),
 (10,'Catalysts, timing and portfolio fit','MIXED','Margin delivery, cash conversion and paid service renewal are useful catalysts. New cooling components targeted for H2 2027 need qualification and commercial adoption. Tokyo trading, lot size, JPY exposure, tax and portfolio permission remain separate from company quality.')
]
decision={
 'as_of':'2026-12-08','company':'Daikin Industries, Ltd.','security':{'exchange':'Tokyo Stock Exchange Prime','code':'6367','currency':'JPY','share_class':'ordinary common','trading_unit':100},
 'disposition':'WAIT_FOR_PRICE_OR_EVIDENCE','coverage':'Full ten-lens case with explicit unresolved evidence, not a statement that all gates are cleared.',
 'reference_price':d['price'],'model_selected_draft':'v4-explicit-commitment-fee','model_runtime':'3.12.14',
 'probabilities':None,'expected_return':None,'benchmark_outperformance_probability':None,'live_capital_allowed':False,
 'lenses':[{'number':n,'lens':name,'assessment':status,'reason':reason} for n,name,status,reason in lenses],
 'decisive_unknowns':[
   {'rank':1,'question':'Does the service and applied mix generate higher incremental owner cash after acquisition prices and delivery costs?','reopen_evidence':'Paid customer cohorts, contract renewal and cancellation data, net service margins, labor productivity, installed base conversion and acquired-business cash returns.'},
   {'rank':2,'question':'What is the actual current liquidity and maturity bridge after the buyback, dividend and FCSR adjustments?','reopen_evidence':'Current cash restrictions and accessible deposits, bank and CP maturities and binding facility headroom, settled FCSR periods5/6 and treasury/award roll-forward.'},
   {'rank':3,'question':'Can the price be supported by funded cash without retaining the current premium?','reopen_evidence':'Sustained margin and working-capital delivery or a lower price. Separately update authoritative legal developments before any capital-policy review.'}
 ],
 'integrity_gate':{'misconduct_finding_established':False,'allegation_status':'Issuer notice confirms allegations, damages and impact unquantified at disclosure. Current Daikin-specific procedural disposition is not verified. Co-defendant filing is context only.','automatic_failure_due_to_lawsuit':False},
 'strongest_counterthesis':'The installed base, service network and recent capacity may support materially higher cash margins. If investors maintain the current funded-cash multiple, working returns exceed the primary convention substantially.',
 'falsifiers':['Paid recurring-service economics remain no better than equipment after investment and field costs.','Margin recovery relies mainly on exchange rates or temporary tariff relief while receivables and inventory absorb cash.','Growth or shareholder distributions require financing whose current access cannot be established.'],
 'funding_scope':{'all_annual_core_rows_meet_model_reserve':True,'working_and_success_500bn_acquisition_budget_funded':True,'adverse_500bn_acquisition_budget_funded':False,'contractual_default_inferred':False,'uncommitted_refinancing_credited':False,'unquantified_legal_liability_modeled_as_zero_fact':False},
 'model_summary':{name:{'funded':p['funded_all_years'],'acquisition_budget_complete_by_year5':p['five_year_acquisition_budget_completed'],'horizons':{h:{c:x['irr_jpy'] for c,x in z['conventions'].items()} for h,z in p['horizons'].items()}} for name,p in r['scenarios'].items()}
}
(ROOT/'decision.json').write_text(json.dumps(decision,indent=2)+'\n')

prices='\n'.join('| '+str(int(h*100))+'% | '+fmt(wp['horizons']['5']['conventions']['primary']['price_for_hurdle'][str(int(h*100))])+' | '+fmt(wp['horizons']['10']['conventions']['primary']['price_for_hurdle'][str(int(h*100))])+' |' for h in d['common']['analytical_hurdles'])
lens_table='\n'.join('| '+str(n)+'. '+name+' | '+status+' | '+reason+' |' for n,name,status,reason in lenses)
cap_table='\n'.join('| '+name.title()+' | '+fmt(p['horizons']['5']['cumulative_capex'])+' | '+fmt(p['horizons']['5']['cumulative_acquisitions'])+' | '+fmt(p['horizons']['5']['cumulative_rd'])+' | '+fmt(p['horizons']['5']['cumulative_lease_principal'])+' | '+fmt(p['horizons']['5']['cumulative_nwc_investment'])+' |' for name,p in r['scenarios'].items())
note=f'''# Daikin: cooling demand is established, higher service cash capture is still a delivery test

**8 December 2026. Disposition: WAIT_FOR_PRICE_OR_EVIDENCE. Research only.**

The objective is to decide whether a small outside shareholder can earn an adequate return from the actual Tokyo security after funding the business. This extends the 4 December cooling lead into a complete ownership case. It does not establish portfolio authorization or an expected return.

At the completed **7 December close of JPY24,130**, the working case produces **{pct(wp['horizons']['5']['conventions']['primary']['irr_jpy'])} over five years and {pct(wp['horizons']['10']['conventions']['primary']['irr_jpy'])} over ten years** under the primary terminal convention. Retaining the current cash valuation gives **{pct(wp['horizons']['5']['conventions']['retained_current']['irr_jpy'])} and {pct(wp['horizons']['10']['conventions']['retained_current']['irr_jpy'])}**. That divergence is the central uncertainty. The installed base can become more valuable, but the price also needs continuing market confidence in unusually high cash valuation. [D10, D11, M01]

The strongest newly verified operating fact is management's November answer that commercial solutions do not yet have materially higher gross margins than equipment overall. Maintenance and parts are more attractive sub-businesses, but management did not disclose a quantitative overall solutions profitability target. The label alone cannot justify a recurring-revenue premium. [D23, printed pp26-27]

## 1. Decision map and coverage

```mermaid
flowchart TD
  A["Cooling and efficiency need"] --> B["Customer savings and uptime"]
  B --> C["Installer and supplier competition"]
  C --> D["Paid renewals and cash margins"]
  D --> E["Capacity, people and working capital"]
  E --> F["Cash after claims and funding"]
  F --> G["Per-share value at the entry price"]
  H["Leadership and governance"] --> D
  H --> E
  I["Currency and financial terms"] --> F
```

| Connected lens | Assessment | What changes the decision |
|---|---|---|
{lens_table}

Coverage is substantive across all ten lenses. SUPPORTED means the specified need has evidence, not that investment returns are supported. Several critical cash, legal and customer metrics remain unknown. The working model is a conditional calculation, not a weighted forecast.

## 2. Security, reporting dates and source scope

The security is **Daikin Industries ordinary shares, Tokyo Stock Exchange Prime, code6367**, traded in100-share units. The November statutory filing reports293,113,973 issued shares both at30September and6November. Daikin's FY2026 ends **31March2027**. The latest H1 financials cover1April-30September2026, with the results release on5November and statutory filing on6November. Integrated Report2026 principally covers the previous year ended31March2026. [D01, D25]

The price reference is the completed7December daily close in StockAnalysis. The locally captured FT page had moved to8December intraday prices, but its previous-close field corroborates24,130. Its current share count is not used. Both quote sources are secondary. An official exchange historical close was not obtained. The8December intraday row is excluded. [D10, D11]

All26 originals in the evidence inventory were fetched anew this session and hashed. Old4December research was a lead, not proof that its original bytes survived. Publication date, reporting date and retrieval date remain separate. Several pages have no reliable publication date, which is recorded as null. [source-ledger.json, custody.json]

## 3. Customer value, small habits and who captures the saving

Two concrete cases support useful outcomes, with distinct limitations.

| Application and evidence | Observed result | What remains unproven |
|---|---|---|
| Two15-ton Daikin Rebel rooftop units in a Queens mixed-use building, monitored October2023-July2024 by CEE | Seasonal overall COP2.59 and2.53. Estimated site-energy reductions72% and69% against a hypothetical conventional gas/DX unit in the same application. | Daikin commissioned the research. Two units are not a representative fleet. The comparison is modeled, not a randomized replacement trial. Installed price, tariffs, maintenance and customer payback are not established. [D14, D24] |
| ITFOR's approximately500m² office in the Ichibancho Tokyu Building,2025 joint trial | Annual HVAC/ventilation electricity fell7,912kWh, or24.6% year on year. Occupant feedback supported continued comfort. | One occupied office and a before/after comparison. Weather, occupancy and all cost adjustments are not sufficiently isolated for universal savings claims. The release describes prospective commercialization. [D16] |

The office result connects a large energy problem to small operational failures: unnecessarily long warm-up, equipment left running, conflicting heating and cooling, and ventilation poorly matched to occupancy. Controls can reduce those losses. This creates a plausible service opportunity and also a substitute for buying a new machine.

Customer economics must be stated in money:

`annual customer surplus = measured kWh saving × actual tariff − service fees − incremental upkeep − annualized installation and financing cost`.

For the measured7,912kWh, an **assumed**, not observed, tariff ofJPY20/30/40 per kWh gives gross annual energy value ofJPY158,240/237,360/316,480. AtJPY30, even a three-year undiscounted ceiling is onlyJPY712,080 before every installation, service, maintenance and financing cost. This is a pricing boundary, not a customer ROI estimate. A good control product must fit inside that budget or create additional measurable uptime or comfort value. [D16, M01 customer_value_boundaries]

Alternatives include recommissioning existing equipment, fixing schedules, insulation, air sealing, better controls, independent maintenance and a competitor's heat pump or chiller. DOE describes several of these efficiency measures. This means the relevant market is the customer's complete operating problem, not all cooling expenditure. [D21]

### Renewal economics cannot be inferred from the installed base

Octopus's Daikin/Grant maintenance terms run for12months and renew automatically, with next-year pricing notified before renewal. Eligibility depends on installation by Octopus. The contract is between the customer and Octopus. This is direct evidence that an installer can control the service relationship around Daikin equipment. It is not evidence of Daikin's retention rate or share of the contract margin. [D17]

The useful supplier equation is:

`renewal contribution = paid renewals × net price − technician hours − travel − parts − warranty/redo work − support, software and acquisition cost`.

Needed evidence is the renewal denominator, cancellations, labor utilization, repair cost, price realization, customer-acquisition cost and cash collection. H1's solutions sales mix remained28%. Commercial-solutions growth and a larger service footprint can improve the business, but none supplies that full bridge. [D02, D23]

## 4. Leadership promises, actions and difficult-period outcomes

| Consequential decision | Promise or rationale | Action and observed outcome | Judgment |
|---|---|---|---|
| FUSION25 growth platform | FY2025 sales targetJPY4.55tn, operating margin11%, ROE12% | Sales reachedJPY5.015tn, but operating margin8.3% and ROE9.1% missed targets. | Scale delivery is supported. The economic-quality promise was not delivered. Management acknowledges the miss. [D03, D12] |
| European heat-pump capacity ahead of expected demand | Strong adoption and regional supply | Management's review contrasts projected24% unit CAGR with actual−11% overFY2023-25. Investment recovery was delayed. Poland is being made more flexible across products. | Policy, interest rates and demand were adverse, but they do not erase the allocation error. Flexible use is a corrective action, not recovered cash. [D03] |
| U.S. premium inverter and service expansion | Better product mix and lifetime customer value | The dealer network and acquired platforms expanded. Current commercial-solutions margins still resemble equipment overall. | A plausible execution path remains. The burden is now paid service economics, not another growth narrative. [D05, D23] |
| Capital returns and ratio management in2026 | Improve ROE and capital efficiency while investing | JPY350bn was spent on treasury shares. A CFO role and revised incentives were introduced. H1 borrowing and capital claims increased alongside the buyback. | Buybacks reduce the denominator but do not establish a higher operating return. Funding and price paid matter. [D01, D05, D26] |

Masanori Togawa is chairman and CEO, Naofumi Takenaka president and COO, and Koichi Takahashi CFO. These are differentiated responsibilities rather than a single-person investment story. Outcomes should be attributed to regional management, product teams, capital decisions and external conditions together. [D03]

## 5. Governance, minority claims, teams and legal scope

The integrated report describes five internal and four external directors, plus five Audit & Supervisory Board members, three external. Revised compensation includes D-ROIC and relative TSR components, while authority over individual director compensation moved to the Compensation Advisory Committee. These structures improve the basis for scrutiny. They do not demonstrate independent challenge in every acquisition or prove future returns. [D03]

Daikin's D-ROIC is its own operational metric. It is not interchangeable with a fully after-tax, all-capital outside-owner return. The model separately charges tax, acquisitions, leases, working capital and minority claims. Institutional nominee holdings are not treated as a verified beneficial-control map.

The company reports104,095 employees forMarch2026 and local nationals occupying41% of overseas-site president positions and49% of director positions inFY2025. The scale and delegation support a team-depth hypothesis. They do not establish service-technician retention, acquired-team stability, employee engagement or execution quality. Those observations remain missing. [D03, D13]

**The antitrust allegations are an open review issue, not a finding of wrongdoing.** Daikin's14May notice names the parent and certain U.S. subsidiaries in provisional HVAC price-fixing class actions. It gives no claimed damages amount and says impact could not reasonably be estimated at that time. A later Lennox SEC filing corroborates consolidation into In re HVAC Equipment Antitrust Litigation and amended complaints, but is a co-defendant's account. It cannot clear Daikin's current procedural status or quantify its exposure. [D06, D18]

No current Daikin-specific merits judgment, settlement, damages estimate or insurance recovery was verified. The statutory H1 report says no material new risk changes during its period and contains no relevant quantified litigation note identified in this review. That is not proof that litigation ended. A separate PFAS regulatory and litigation exposure assessment remains incomplete. Awards for environmental technology would not settle legacy claims. No amount or probability for either legal risk is invented. The arbitraryJPY100bn stress cash call is a resilience test, not a legal estimate or maximum loss. [D25, M01]

## 6. Historical owner-cash bridge

The H1 increase in cash conversion is material, but payables contributed and seasonality matters. The figures below are **JPYbn**. [D01]

| H1 April-September2026 item | Cash amount |
|---|---:|
| Reported operating cash flow, already after interest and income taxes | 341.019 |
| Cash PPE purchases | −123.494 |
| Lease principal, classified in financing | −36.818 |
| Partial diagnostic | 180.707 |
| Other investing outflow | −19.697 |
| Business and subsidiary acquisitions | −3.716 |
| Minority dividends | −4.197 |
| Other financing outflow, composition not established | −3.466 |
| Net purchases of investment securities | −0.733 |
| Cash after these items | **148.898** |

Interest paid23.172 and tax paid66.986 must not be deducted again from CFO. The40.783 increase in term deposits is a liquidity transfer. Asset-disposal proceeds4.663 are not treated as recurring owner earnings. Parent dividends51.240 and treasury-share cash350.000 came after operating and investment needs. Net financial borrowing was249.252. These flows coexist, so no claim is made that one particular yen of borrowing exclusively funded one outlay. [D01, M01]

Reported cash equivalents ended at661.632. Reconstructing the statement from independently truncated million-yen subtotals gives661.635, aJPY3m rounding difference. It is retained and explained, not silently forced to zero. This half-year diagnostic is not annualized into an intrinsic-value claim.

## 7. Shares and the incomplete FCSR settlement bridge

| Share item | Count or treatment |
|---|---:|
| Issued shares at30September and6November | 293,113,973 |
| Treasury shares at30September | 14,907,286 |
| Outside treasury at30September | 278,206,687 |
| FCSR shares acquired through disclosed periods1-4 | 14,668,000 |
| Inferred net other treasury disposals sinceMarch | 33,075 |
| H1 weighted dilution | About230,000 shares, comprising options and RSUs |
| Model denominator | 278,500,000 |

The7September English release's word “completion” refers to **adjustment period4 of6**. It does not establish completion of the entire FCSR. The6November statutory filing includes warrants29 and30, each based on2,414,783 originally acquired shares. Their exercise windows end1April and23April2027. Subsequent settlement was not verified in the bounded current search. [D19, D25]

The cash350bn is already paid and must not be subtracted a second time from September cash. The final number of shares retired from outside ownership can still vary. The upper-share sensitivity adds both nominal remaining tranches to the model count, resulting in283.329566m shares before any future corporate-action adjustments. This is a deliberately severe mathematical bound, not a likely issuance estimate. It changes working primary5/10-year returns to{pct(r['fcsr_upper_share_count_sensitivity']['horizons']['5']['conventions']['primary']['irr_jpy'])}/{pct(r['fcsr_upper_share_count_sensitivity']['horizons']['10']['conventions']['primary']['irr_jpy'])}. [M01]

Existing compensation expense remains in operating assumptions as a cash replacement cost. The model does not add it back while ignoring dilution. New discretionary buybacks, new equity and replacement borrowing are zero.

## 8. Funding policy and what the model does not know

AtSeptember, cash and deposits were932.047, of which661.632 were cash equivalents. The model identifies the270.415 difference as term deposits and assumes release during year1. Accessibility, country restrictions and current balances are not fully verified. It separately removes1.163 of historically pledged cash as a conservative reserve. [D01, D04]

Synthetic opening cash is594.001 after subtracting the plannedDecember interim dividend51.468 and a scheduledOctober bond redemption15.000. Financial debt is1,109.985 after that redemption. No unobservedOctober-December operating cash is credited. This is **not a reported7December balance**. Lease debt is excluded from financial debt because ongoing lease principal and interest are fully charged in cash. The issuer separately disclosed205.3 of lease debt atSeptember. [D01, D02, D25, M01]

The model pays current bank borrowing and CP of540.243 in year1, without replacement funding. Noncurrent bank borrowing289.742 is spread across years2-6 as an explicit maturity proxy. Bond terms include theJuly2026 issues of30bn at2.710% due2033 and50bn at3.201% due2036. Exact bank maturity and currency details afterSeptember are unresolved. [D04, D22]

TheMarch statutory report identifies315.804 of credit commitments across18banks,64.298 drawn and251.506 unused, with0.859 annual commitment fees. The fee is charged forward with sales. The old unused amount is not credited as new liquidity because current availability, conditions and draws were not established. H1's unidentified other-financing outflow remains a separate unresolved scope item. It is deducted historically and is not relabeled as acquisitions or leases. [D26]

One month of modeled cash operating costs is retained, plus the following year's scheduled principal. Distributions are all cash above those reserves **after investment**, not a prediction of actual dividends. Gross retirement liability22.578 is paid in equal installments over ten years, without netting assets in unrelated plans. Ordinary pension cost stays within operations. Minority cash claims are charged annually and an assumed3% terminal enterprise claim is reserved. Neither a3% minority percentage nor the pension schedule is a verified fair-value or statutory payment schedule. Product-warranty costs stay within operating margins. The137.623 warranty provision is not distributable cash and is not charged twice. [D01, M01]

### Funding responds to investment timing

The initial straight-line acquisition model failed the reserve test even in its working case. The final version spends only cash available after operating requirements and next-year maturities. Purchased sales are recognized at an assumed1.5x purchase-price/sales ratio, half in the purchase year and fully in the next annual run rate. No unpaid acquisition creates revenue. Purchased capacity and working capital are inside its price and are not charged again as organic investment. These are economic scenario assumptions, not observed deal terms.

Working and success complete the500bn acquisition envelope by year5. Adverse spends only{fmt(ap['horizons']['5']['cumulative_acquisitions'])}, leaving{fmt(ap['annual'][4]['five_year_acquisition_budget_remaining'])} of the intended program uncompleted. Its weaker acquired growth follows that lower spend. The adverse return therefore describes a smaller funded business, not delivery of the full FUSION30 ambition.

| Stress policy | Largest required-reserve shortfall, JPYbn | Meaning |
|---|---:|---|
| Working operations, inaccessible deposits, bank maturity accelerated toyear2, rates+2points | {fmt(max(x['funding_gap'] for x in r['stresses']['working_liquidity_challenge']['annual']))} | Current liquidity and bank terms can change the case materially. |
| Working operations, annualJPY370 dividend paid before optional acquisitions | {fmt(max(x['funding_gap'] for x in r['stresses']['working_dividend_priority']['annual']))} | The no-refinancing policy cannot simultaneously preserve all desired distributions and its reserve in every year. |
| Adverse operations plus inaccessible deposits, earlier bank maturities, rates+2points,75bn unseen cash loss and100bn extra cash call | {fmt(max(x['funding_gap'] for x in r['stresses']['joint_adverse']['annual']))} | Combined operations and funding stress is more important than a cosmetic share-count change. |

IRRs are suppressed when a path breaches its required reserve. A reserve breach is not evidence of contractual default. Real refinancing, retained pre-purchase cash, asset sales, slower investment or dividend changes could alter the outcome. None is conjured into the calculation. Annual cash sufficiency also does not prove intrayear liquidity.

## 9. Funded capability, including the AI option

FUSION30 plans five-year capital investment1.3tn, acquisitions0.5tn or more, R&D1.0tn and digital investment0.2tn, against an operating-cash goal of3.0tn. The700bn buyback/additional-acquisition guideline includes the350bn already spent. These are plans, not guaranteed cash production. [D05]

The model's future five-year cash-capex floor is260bn annually, with40bn of digital spending identified **inside**, not added to, that envelope. This resets a full future investment envelope after the reference date. It is deliberately not an exact calendar reconciliation to the issuer'sFY2026-30 accrual-capex program, some of which is already spent and includes a different lease/cash mix. Maintenance, organic capacity, strategic top-up and dedicated option investment are separate visible lines. Core R&D budgets total1.025tn over modelyears1-5 and are already included in assumed operating margins. Option R&D is additionally deducted. [M01]

| Five-year funded cash requirement, JPYbn | Cash capex | Paid acquisitions | Expensed R&D | Lease principal | Added cash working capital |
|---|---:|---:|---:|---:|---:|
{cap_table}

Organic sales growth in working is3.5% for five years, then3%. Success uses5%, then4%. Purchased growth is calculated separately. Working economic operating margins before goodwill amortization rise10% to12%, while success reaches13.5%. These margin improvements require execution and are not inferred from the solutions label. Year10 sales reachJPY{fmt(wp['annual'][9]['sales'])}bn in working and{fmt(sp['annual'][9]['sales'])}bn in success. [M01]

Daikin's11November D60-W announcement concerns a **60MW IT-load reference architecture**. It is not a60MW booked customer order or proof of that amount of thermal-cooling capacity installed. CDUs and specialized dry coolers were under development with targeted availability inH22027. [D08]

The working case funds40bn option R&D and50bn dedicated capex over five years but credits **zero distinct revenue** from this new architecture/product option. Existing applied cooling remains in the core business. Success funds larger development and capacity spending and allows option sales only after launch and adoption. By year5 that line is100bn and byyear10 it is240bn. These are analyst scenarios, not a backlog. Qualification, integration, power/water constraints, field failures and service delivery could prevent them.

## 10. Price, terminal assumptions and reverse requirements

All returns are nominalJPY, include0.5% entry and exit costs and exclude personal taxes. Annual model receipts occur one-year increments from the7December2026 reference, labeled2027-36. The fiscal forecast is a sales/earnings anchor, not past cash counted as a future receipt.

{case_table()}

The primary convention uses an8% unlevered terminal discount assumption and2% total perpetual growth, or16.6667x next-year funded cash, for every scenario. Terminal cash pays maintenance, leases, ongoing acquisitions, organic growth capital, working capital, incremental operating reserves, tax and commitment fees. The fixed multiple does not reward the success case with an additional valuation premium.

The retained-current convention is{r['retained_current_calibration']['multiple']:.4f}x. It calibrates the reference market value and synthetic net claims against{fmt(r['retained_current_calibration']['normalized_terminal_cash']['funded_unlevered_group_cash'])}bn of normalized forward funded group cash at current-run-rate profitability. It then retains that multiple as cash improves. This is not reportedP/E, EBITDA or a fair-value observation. Retaining a multiple while improving the denominator is the serious bullish countercase, not a neutral assumption. [M01]

The calibration adds JPY 55bn of goodwill amortization to the FY2026 operating-profit forecast of JPY 455bn. The JPY 55bn is a rounded normalization, not reported full-year guidance. Reported FY2025 amortization of 51.372bn, plus current H1 27.847bn and less prior H1 24.494bn, gives a trailing twelve-month observation of 54.725bn. The calibration uses current-run-rate profitability, not the future working margin target. [D01, D04, M01]

Primary working terminal proceeds supply{pct(wp['horizons']['5']['conventions']['primary']['terminal_share_of_undiscounted_receipts'])} of five-year and{pct(wp['horizons']['10']['conventions']['primary']['terminal_share_of_undiscounted_receipts'])} of ten-year undiscounted receipts. A detailed model cannot remove that dependence. The included terminal grid varies discount rates7%-10% and growth1%-3%, recalculating reinvestment rather than mechanically changing a multiple.

| Illustrative nominalJPY hurdle | Working primary entry price,5years | Working primary entry price,10years |
|---|---:|---:|
{prices}

These are conditional reverse prices, not buy instructions or the user's approved hurdle rates. At the current price, the constant-organic-growth search did not find a **funded** primary8%,10% or12% solution within its−10% to40% grid. Higher growth consumes capital, so a mathematically attractive unfunded curve is excluded. Exact grid points and bisection evaluations are preserved. The retained-current model can meet a ten-year10% return with approximately{pct(next(x['required_constant_core_growth'] for x in r['reverse_growth'] if x['horizon']==10 and x['convention']=='retained_current' and x['hurdle']==0.10))} constant organic growth under the remaining working assumptions. [M01]

For an INR investor, a±2% annual change inJPY value changes working ten-year primary returns to{pct(wp['horizons']['10']['conventions']['primary']['fx_translation_irr']['-0.02'])} or{pct(wp['horizons']['10']['conventions']['primary']['fx_translation_irr']['0.02'])}. Those are translation sensitivities, not currency forecasts. Operating FX is separate: the issuer'sFY2026 assumption usesJPY155/USD for the full year versus159 inH1, with roughlyJPY2.1bn operating-profit sensitivity perJPY1 move under its linked-currency convention. This conditional relationship should not be read as an isolated hedge ratio. [D02, M01]

## 11. What would reopen the decision

1. **Verify actual service cash capture.** Require paid renewal cohorts, net field contribution and acquired-business returns. A better headline solutions mix without better contribution does not meet the condition.
2. **Close the current funding and share bridge.** Confirm accessible deposits, bank/CP maturities, binding available facilities and the two remaining FCSR adjustment periods. Update material legal developments from the issuer or court without treating allegations as findings.
3. **Improve the cash-to-price relationship.** A lower entry price can help, but so can demonstrated margin, inventory and receivables improvements that support the stated growth budget and shareholder returns. Keep the adverse combined funding test.

WAIT for this stock is not an all-market cash recommendation. Diversified Japan exposure reduces single-company execution risk but retainsJPY and broad-market risk. Other HVAC businesses and the parallel Indian cooling case are alternative claims on the theme, not automatically superior investments. Their current prices and funded cases must be compared on common horizons before changing allocation.

## 12. Reproduction and exact research history

M01 comprises [inputs.json](inputs.json), [calculate.py](calculate.py), [results.json](results.json), [annual.csv](annual.csv), [stress_annual.csv](stress_annual.csv) and [reverse_growth_trials.json](reverse_growth_trials.json). UsePython3.12.14. Copy the calculator and inputs to a fresh directory before replay so originals remain immutable.

The selected version is **v4-explicit-commitment-fee**. All materially executed versions are preserved in [draft-manifest.json](draft-manifest.json):

- **v1** used straight-line acquisitions and all paths failed the reserve test. Its outputs were retained before revision.
- **v2** made acquisitions responsive to cash and recognized only purchased sales. It separated organic and acquired growth and fixed the operating-reserve algebra.
- **v3** stopped funding purchased capacity and working capital twice at terminal, used the closing acquired run rate, and added FCSR, dividend and terminal sensitivities. This is why the retained multiple fell from roughly39.4x to33.8x. It was a denominator correction, not a change chosen to achieve a desired return.
- **v4** explicitly charges the disclosed0.859bn commitment fee, producing the final{r['retained_current_calibration']['multiple']:.4f}x calibration. Unidentified other financing is still disclosed as an evidence limit.

All four executions succeeded. Exact scripts, inputs, results, annual CSVs, stdout/stderr and execution receipts are retained. Algorithmic root evaluations are recorded, not hidden. No probabilities, outperformance rates or independent-validation counts are manufactured from these iterations.

See [sources.md](sources.md), [source-ledger.json](source-ledger.json), [custody.json](custody.json), [claim-source-map.csv](claim-source-map.csv) and [missing-documents.json](missing-documents.json). Review status and any subsequently discovered errors belong in a dated superseding entry, not a rewrite of old drafts.
'''
(ROOT/'README.md').write_text(note)

requests=[]
for f in ['source_requests.json','source_requests_2.json','source_requests_3.json','source_requests_4.json']:
    requests+=json.loads((ROOT/f).read_text())
receipts=[json.loads(x) for x in (ROOT/'capture_receipts.jsonl').read_text().splitlines()]
receipt_map={x['source_id']:x for x in receipts if x.get('result')=='captured'}
special={
 'D07':'Completion is adjustment period4 of6, not completion of the entire FCSR. The broad initial capture label is narrowed by D19 and D25.',
 'D11':'Local captured page contains8December intraday prices and previous close24,130. Only previous-close field corroborates7December. Initial receipt scope described the older web-search snapshot, not the whole local page.',
 'D19':'One-page original PDF confirms period4 ofsix. It does not close contingent share settlement.',
 'D25':'Issued shares unchanged as of6November. September treasury and H1 diluted weighted shares are not an observed December share register. Warrants29/30 remain disclosed.',
 'D14':'Researcher primary source, commissioned by supplier. Energy comparison is hypothetical conventional baseline, not installed-cost ROI.',
 'D16':'Primary joint release by customer, building operator, researcher and issuer. Not an independent randomized experiment.',
 'D18':'Primary filing by another defendant. Legal procedural context, not Daikin-specific legal clearance or quantified exposure.'
}
ledger=[]
for row in requests:
    receipt=receipt_map.get(row['id'])
    tier='SECONDARY_QUOTE' if row['id'] in ['D10','D11'] else 'PRIMARY_SOURCE'
    ledger.append({**row,'authority_tier':tier,'source_status':'CURRENT_SESSION_ORIGINAL_BYTES_CAPTURED_WITH_TARGETED_TEXT_INSPECTION',
       'source_scope_correction_or_limit':special.get(row['id'],row['scope']),
       'receipt':receipt,'original_path_at_capture':str(ROOT/receipt['path']) if receipt else None,
       'original_bytes_in_git_packet':False,'text_excerpt_in_git_packet':False})
(ROOT/'source-ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
custody={'as_of':'2026-12-08','claim':'Fresh exact bytes retrieved in this session. No custody inherited from4December packet.',
         'original_bytes_in_repository':False,'capture_script':'capture.py','receipt_file':'capture_receipts.jsonl',
         'original_capture_directory':str(ROOT/'originals'),'captured_count':len(receipt_map),'failed_capture_count':sum(x.get('result') in ['failed','http_error'] for x in receipts),
         'receipts':receipts,'warning':'Absolute capture paths establish this-session location only. They are not a guarantee of future availability. Retained hashes cannot recreate missing originals.'}
(ROOT/'custody.json').write_text(json.dumps(custody,indent=2)+'\n')
sources=['# Sources and boundaries','','All amounts are source-specific. Current retrieval does not make historical observations current. Source files were fetched fresh and hashed. Local originals are not included in the publication packet.','','| ID | Original link | Publication / reporting scope | Boundary |','|---|---|---|---|']
for row in ledger:
    sources.append(f"| {row['id']} | [{row['filename']}]({row['url']}) | {row.get('publication_date') or 'Publication date not established'}. {row['scope']} | {row['authority_tier']}. {row['source_scope_correction_or_limit']} |")
sources+=['','M01 is the selected numerical model and its preserved drafts. It is analyst inference, not another issuer source.','',
          'The4December cooling note and source list were read as imported prior research. Their old hashes were not promoted to current original-source custody.']
(ROOT/'sources.md').write_text('\n'.join(sources)+'\n')
missing=[
 {'item':'Current Daikin-specific antitrust court disposition and quantified loss or insurance range','status':'NOT_VERIFIED','effect':'No clearance, loss estimate or probability inferred. Issuer May notice and co-defendant September filing do not substitute.'},
 {'item':'Daikin-specific complete PFAS litigation and regulatory exposure review','status':'INCOMPLETE','effect':'No quantified terminal reserve or benign conclusion. Generic cash-call stresses are not legal loss bounds.'},
 {'item':'December accessible cash, restriction/geography and bank or CP renewal details','status':'NOT_VERIFIED','effect':'Opening cash and maturity schedule remain explicit proxies. Historic unused facilities are not drawn in the model.'},
 {'item':'FinalFCSR adjustment periods5 and6 and post-September treasury movements','status':'NOT_VERIFIED','effect':'September share bridge plus latest issued count is provisional for valuation. Severe contingent-share sensitivity included.'},
 {'item':'Service renewal cohorts, customer acquisition costs, cancellations and net delivery margins','status':'NOT_PUBLICLY_ESTABLISHED_IN_REVIEW','effect':'No recurring-margin premium inferred from solutions mix.'},
 {'item':'AI reference-architecture paid customer orders, qualified configurations and project unit economics','status':'NOT_VERIFIED','effect':'Working model credits zero distinct option revenue and charges development and capacity budgets.'},
 {'item':'H1 other financing3.466bn composition and recurring forward amount','status':'UNRESOLVED','effect':'Deducted historically. Future known commitment fees charged separately. Remainder not silently categorized.'},
 {'item':'Exact conversion of issuer accrual capex plan to cash PPE, software, lease additions and strategic program schedule','status':'PARTIAL','effect':'Model cash investment floor is an analytical envelope, not issuer cash guidance or exact calendar reconciliation.'},
 {'item':'Official exchange7December historical close','status':'NOT_OBTAINED','effect':'Two secondary quote fields corroborate reference. Not described as an official-exchange price.'},
 {'item':'Acquired-team retention, technician productivity and independent employee/counterparty reputation','status':'INSUFFICIENT','effect':'No quality score or broad culture claim assigned.'}
]
(ROOT/'missing-documents.json').write_text(json.dumps(missing,indent=2)+'\n')
claims=[
 ('security','D25','printedp8','TSE Prime6367, issued293113973 as of6November','Current issuer register scope'),
 ('reference_close','D10;D11','7December row;previous-close field','JPY24130','Secondary quote, no8December intraday substitution'),
 ('h1_financials','D01;D25','financial statements','CFO341.019bn, PPE123.494bn, lease principal36.818bn','CFO already includes interest and tax'),
 ('cash_debt','D01;D02','balance sheet;presentationp7','Cash equivalents661.632bn, cash/deposits932.047bn, lease debt205.3bn','September, not December'),
 ('solutions_margin','D23','Q&A after commercial solutions mix question','Overall gross margin similar to equipment, no public quantitative target','Issuer admission, not independent margin audit'),
 ('fcsr_period4','D19','p1','Period4 of6 completed','Do not describe fullFCSR complete'),
 ('fcsr_warrants','D25','printedpp22-27','Warrants29/30, each2,414,783 initial shares','Unobserved later settlement'),
 ('fees_facilities','D26','loan schedule footnote4','315.804bn limit,64.298bn drawn,251.506bn unused,0.859bn fees','March2026, not current binding unused headroom'),
 ('new_bonds','D22','subsequent event note','30bn2.710%2033 and50bn3.201%2036','Issued31July2026'),
 ('researcher_outcome','D24','summary and methodology','COP2.59/2.53;energy72%/69% relative hypothetical baseline','Supplier commissioned, no full installed economics'),
 ('customer_control_outcome','D16','pp1-3','7912kWh annual saving,24.6%,500m²','Joint before/after trial, costs not disclosed'),
 ('service_relationship','D17','clauses1,3,5','Octopus owns12month auto-renewing service contract','No Daikin cohort economics'),
 ('ai_option','D08','press release','60MW IT reference architecture;components targetedH22027','No bookedorders or realized option sales'),
 ('legal_allegations','D06;D18','issuer notice;SEC litigation section','Unquantified antitrust allegations and consolidation context','No misconduct finding or current Daikin-specific disposition'),
 ('funded_valuation','M01','results.json;annual.csv','Conditional cash and price results','Assumptions, no probabilities or benchmark outperformance claim')
]
with (ROOT/'claim-source-map.csv').open('w',newline='') as stream:
    writer=csv.writer(stream);writer.writerow(['claim_id','source_ids','location','claim','limitation']);writer.writerows(claims)
manifest={'selected_draft':'v4-explicit-commitment-fee','all_materially_executed_drafts_preserved':True,'drafts':[]}
for folder in sorted((ROOT/'drafts').iterdir()):
    if not folder.is_dir():continue
    record={'name':folder.name,'files':{}}
    for p in sorted(folder.rglob('*')):
        if p.is_file():record['files'][str(p.relative_to(folder))]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    manifest['drafts'].append(record)
(ROOT/'draft-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'readme_words':len(note.split()),'sources':len(ledger),'drafts':len(manifest['drafts']),'selected':manifest['selected_draft']}))
