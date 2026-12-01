# RateGain: customer value, cash capture and the 1 December price

**Decision, 1 December 2026:** retain RateGain as a **conditional candidate for investment-policy review**. The constructive thesis is a travel marketing and distribution operator that can make customers' acquisition spending more productive, fund campaigns, and earn repeat business. A high dashboard ROAS is insufficient evidence for that thesis. New public evidence establishes real repeat destination purchasing and functioning partner integrations, while narrowing what reported bookings, retention and AI announcements actually prove.

At the official NSE close of **₹654.65**, the unchanged working path produces **12.06% over five years and 11.93% over ten years**, including 0.5% entry and exit costs. This is close to a 12% comparison, with little room for error. A policy requiring 15% still implies WAIT. This conditional label does not mean all policy or integrity questions have been cleared. The prior model remains intact. [Price original](https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261201_F_0000.csv.zip), [previous full case](../../option-economics-2026-12-01/rategain/README.md), [new inputs](refresh-inputs.json), [calculations](refresh-results.json).

## 1. What the customer buys and what RateGain earns

Sojern's public hotel commission offer is **15% after a guest books and stays**, with Sojern funding and managing campaign spending. It also sells CPM campaigns, percentage-of-budget arrangements and subscriptions for guest-experience tools. The 15% offer is not a universal group take rate. A separate operational document describes **Pay on the Booking**, whose monthly billing does not require individual stay reconciliation. Neither product page establishes the mix of contracts in group revenue. [Pricing](https://www.sojern.com/pricing), [commission offering](https://www.sojern.com/solutions/commission), [Pay on the Booking](https://portalsupport.sojern.com/hc/en-us/articles/30630043217044-Pay-On-The-Booking-Invoice-Breakdown).

The most consequential new detail is the provider's April 2026 **fractional attribution** documentation. If a contract uses fractional attribution, billable revenue is the reconciled booking value multiplied by the agreed attribution rate. Commission is charged on that amount. However, the dashboard and Commission Campaign Summary display the **full booking value**. This is a disclosed reporting convention, not an allegation of improper accounting. [Operational documentation](https://portalsupport.sojern.com/hc/en-us/articles/42535030772500-Fractional-attribution).

| Measure | Meaning | What it cannot establish alone |
|---|---|---|
| Full attributed booking value | Value of bookings assigned to the campaign under its attribution rules | Bookings caused by advertising |
| Contractually attributable value | Reconciled booking value multiplied by the contract's attribution fraction | Customer incremental contribution |
| Commission | Contractually attributable value multiplied by commission rate | Sojern profit after media and servicing |
| Hotel incremental contribution | New-demand contribution plus distribution savings, less marketing and other incremental costs | RateGain shareholder return |
| Group owner cash | Cash after media, people, tax, reinvestment, operating reserves, finance and ownership claims | Guaranteed future growth or valuation |

The FY26 annual report recognizes relevant CPA commission at the booking date, net of estimated cancellations, and records a contract asset until the stay permits billing. In display campaign management, the group is principal and reports revenue **gross**, with media costs expensed. Therefore neither hotel booking value nor group reported revenue is equivalent to a net software fee. The current working forecast retains the original revenue and margin conventions. It does not capitalize hotel bookings. [Annual report, printed pages 296–297](https://investors.rategain.com/media/uzbfg0iu/rategain-annual-report-fy-2025-26.pdf).

The cash consequence is practical. Commission campaigns can require media cash before customer billing. Customer reconciliation matches booking records to the PMS or CRS, adjusts changes and closes during the third-to-eighth-day window. If the customer does not submit, the report closes automatically on the eighth. This is an operational workload and a possible source of friction, though it does not establish that contractual dispute rights disappear. The newer net-stays dashboard does update for reconciliation. [Reconciliation](https://portalsupport.sojern.com/hc/en-us/articles/17532339436948-Reconciling-your-Bookings-Report), [report closure](https://portalsupport.sojern.com/hc/en-us/articles/17731370607892-Finalizing-your-Bookings-Report), [net stays](https://portalsupport.sojern.com/hc/en-us/articles/37873425206804-Commission-Dashboard-Net-Stays).

## 2. An economically meaningful customer test

For each ₹100 of full attributed completed-booking value, define `f` as the fraction genuinely added to the hotel's demand and `q` as the fraction that would have booked **the same hotel through an OTA**. The remainder would already have booked direct. Fractions here are weighted by booking value. Under an illustrative 50% contribution margin before marketing, 18% avoided OTA commission and 15% Sojern commission:

**Incremental hotel contribution per ₹100 = ₹50 × f + ₹18 × q − ₹15 × attribution fraction.**

The 15% public offer is sourced. The hotel margin, OTA cost, attribution fractions and booking mix below are assumptions, not observed client economics. Additional direct transaction costs are set to zero. The illustration excludes displacement of full-price demand, ancillary spending, customer lifetime value and discounts. Those could move the result materially.

| Contract attribution fraction | Share shifted from the same hotel's OTA bookings | Genuinely new demand needed to break even | Commission per ₹100 |
|---:|---:|---:|---:|
| 100% | 0% | 30% | ₹15 |
| 100% | 25% | 21% | ₹15 |
| 100% | 50% | 12% | ₹15 |
| 60%, illustrative only | 0% | 18% | ₹9 |
| 60%, illustrative only | 25% | 9% | ₹9 |

A campaign with 10% new demand and 10% OTA diversion loses **₹8.20** per ₹100 under these assumptions. A mix with 25% new demand and 25% OTA diversion produces **₹2.00**. Fractional billing of 60% increases that second result to **₹8.00**, while reducing Sojern's commission from ₹15 to ₹9. This makes the commercial negotiation intelligible: the customer can benefit from fairly priced attribution while the supplier still needs enough net revenue to fund media, data and service.

If someone divides full attributed booking value by the final commission bill, the apparent revenue-to-fee ratio is mechanically **6.67x at 15%** or **11.11x at a 60% attribution fraction**. Those arithmetic ratios do not establish incremental profit. This is an illustration of a possible metric, not a claim that every Sojern dashboard defines ROAS this way. [Executable illustration](analysis.py).

The stronger investment question is whether Sojern can repeatedly produce enough *new demand or avoided distribution cost* to retain the customer, while keeping its own media and service costs below the realized commission. Low upfront cost makes adoption easier. It transfers some campaign funding and execution risk to Sojern rather than eliminating that risk.

## 3. What independent customer records add

| Customer-side record | Observed evidence | Investment interpretation |
|---|---|---|
| Liverpool summer campaign | Award dated 22 May 2026, three-month period, £40,000 estimated value. Award value is unset. Supplier registration 08094119 | A real procurement record, with an explicit limit on the amount verified |
| Liverpool Avanti Christmas campaign | Award dated 2 November 2026, £30,000 awarded, four-month period, zero extension options. Same supplier registration | Repeat purchasing by the same destination buyer. A new campaign, not an automatically renewed subscription |
| Liverpool's own 2026 tourism summit | Customer describes Sojern's role in tracking bookings through to sale | Corroborates use and reporting value. No disclosed randomized incremental profit result |
| Virginia Tourism co-op | Public page says its allocated funds are fully committed and a waitlist applies | Supports adoption of a co-op program. The page is explicitly FY26, with applications after 11 August 2025 waitlisted, so it is not fresh FY27 growth evidence |
| Grand County, Utah | Approved 20 May 2025 minutes include ratification of the Sojern advertising agreement in a 7–0 consent vote | Confirms an authorized customer relationship. Fees and renewal terms are not supplied in these minutes |

Sources: [Liverpool summer contract](https://procontract.due-north.com/ContractsRegister/ViewContractDetails?contractId=248bd75e-df55-f111-813c-005056b64545), [Christmas contract](https://procontract.due-north.com/ContractsRegister/ViewContractDetails?contractId=01e27852-afd6-f111-8142-6045bdf14b1f&p=e0cc5631-4690-e511-80fb-000c29c9ba21), [customer summit](https://liverpoolcityregiondp.com/tourism_summit_2026/), [Virginia program](https://vatc.org/marketing/advertising/partneradvertising/sojern/), [Utah approved minutes, page 5](https://www.utah.gov/pmn/files/1288207.pdf).

These are positive evidence of a useful commercial service. They do not establish a representative hotel renewal rate, fee resilience or controlled causal returns across the acquired business. No signed hotel agreement or customer-level media contribution ledger was recovered in this pass. The Liverpool records explicitly have no public attachments. A public website's general terms of use must not be substituted for a customer's advertising contract.

## 4. Attribution and causal lift remain different questions

Sojern describes its DMO Economic Impact Report as **post-impression attribution**: people saw an ad and subsequently traveled. Estimated traveler spending translates that observed activity into economic impact. The documentation says its **Multi-Channel Performance subsection** is not deduplicated across channels. That limitation must not be generalized to every headline total in the report. [EIR documentation](https://portalsupport.sojern.com/hc/en-us/articles/47280892085396-Economic-Impact-Report-EIR).

Sojern's own ROI guide separately identifies exposed-versus-holdout tests as the method for isolating caused travel, and recognizes their scale and planning requirements. This gives a constructive route to better evidence: use a sufficiently large campaign or pooled property cohort, predefine the holdout, and compare net stays and customer contribution after cancellation and channel substitution. The guide is methodological evidence, not a published controlled client result. [Sojern methodology](https://www.sojern.com/blog/a-complete-guide-to-proving-destination-marketing-roi).

**Inference:** an incentive tension is inherent when a provider buys media, assigns attribution and bills against attributed outcomes. It does not establish misconduct. Contractual fractional attribution, cancellation reconciliation and periodic independent holdouts can reduce the tension. The investable advantage would be more accurate and cheaper customer acquisition plus repeat trust, not the largest attributed-booking number.

## 5. Why there is an opportunity, and where competitors can take it

Partner documentation provides stronger product evidence than a launch press release. Cloudbeds currently lists both Sojern Guest Experience and Pay on the Stay as live. But it distinguishes their implementation. Guest Experience retrieves guest, reservation and rate details through the PMS connection. Pay on the Stay uses a booking-engine pixel and is **not integrated through the Cloudbeds PMS API**. Its pixel instructions also require coordination when an existing tag-manager container is present. This confirms workable distribution and implementation while preventing an exaggerated claim that every commission customer is deeply embedded in the PMS. [Cloudbeds application list](https://myfrontdesk.cloudbeds.com/hc/en-us/articles/7294617197851-Marketing-and-Reputation-Apps), [pixel implementation](https://myfrontdesk.cloudbeds.com/hc/en-us/articles/115007761967-Implement-Sojern-Pixels-for-the-Cloudbeds-Booking-Engine).

The opportunity is to use a low-friction commission product to acquire the commercial relationship, demonstrate a positive customer contribution, and sell useful distribution, booking and guest-engagement services into it. Existing integration, billing, servicing and partner relationships could lower the next sale's cost. This is a hypothesis for expanding owner cash, not a measured cross-sell cohort result.

Competition is direct. SiteMinder's published Demand Plus terms charge on completed-stay booking value and specify a 30-day last-click attribution window. Its commission percentage is customer-specific. A pay-for-performance offer is therefore not unique to Sojern. SiteMinder also announced AI distribution pathways in April 2026, while its current release hub still calls Demand Plus AI discoverability “Coming soon.” Neither company's announcement alone proves paid adoption. [Competitor customer terms](https://www.siteminder.com/legal/customer-terms/), [April announcement](https://www.siteminder.com/news/siteminder-ai-hotel-distribution/), [current release status](https://www.siteminder.com/product-release-hub/).

Sojern itself says its cookieless attribution combines deterministic conversions with DSP-reported modeled conversions. A large travel-intent dataset can help targeting, but it does not by itself prove exclusive data rights or independence from other advertising platforms. The defensible assets would be reliable integrations, permissioned data relationships, customer trust, learning from actual outcomes and efficient execution. AI-generated software alone deserves little scarcity premium. [Sojern attribution approach](https://www.sojern.com/cookieless-faq/sojerns-solutions).

## 6. Team execution should be judged by vertical outcomes

The March 2026 appointment of Sylvia Weiler completed a leadership structure with separate Corporate, Properties and Destinations owners. This is evidence of organizational action, not a management-quality score. The later H1 call is more informative about outcomes: management reports organic growth above 20% in Properties and Destinations, but Corporate contracted about 14% in reported-currency discussion and about 20% on a dollar basis. Leadership changes and vertical sales teams are the response. They still have to produce profitable recovery. [Leadership announcement](https://www.sojern.com/press-release/sojern-announces-sylvia-weiler-as-president-and-gm-of-global-destinations), [H1 transcript](https://ir.rategain.com/media/v2vb1qmx/rg_transcript-q2-fy26-27.pdf).

The same call describes expanding the APMEA team from roughly 15 to 100 and reinvesting to grow. That helps explain opportunity and cost together. The relevant test is whether new seller cohorts produce retained gross profit after media, compensation and support, not merely signed properties. The existing 95.5% gross and 103.5% net retention metrics apply to **DaaS and Distribution**, while MarTech was roughly 80% of H1 group revenue. They remain unsuitable as group SaaS retention evidence. [H1 presentation](https://investors.rategain.com/media/i3eh1aiv/rategain_05112026171837_rg_investorpresentation051126.pdf).

## 7. Financing and the new 1 December SAR filing

| Item | Evidence as of this review | Treatment |
|---|---|---|
| ₹340 crore HDFC facility | Board approved 30 November. Definitive documents were explicitly unexecuted in that filing | No new cash, lower interest or completed refinancing credited |
| Parent-to-UK loan | Cover says up to $50 million, annexure describes $35 million | Unreconciled authorization/detail difference. Do not manufacture a financing bridge |
| SOFR + 170bp plus transfer-pricing markup | Terms of the intercompany loan | Not the external HDFC all-in borrowing cost |
| HSBC/Citi guarantee release | Conditional on debt repayment and bank confirmation | Board approval is not lender release |
| 66,450 new SAR units | 1 December filing, approval 30 November. 45,733 units at ₹962 and 20,717 at ₹669.75. Vesting 10/20/30/40% over four years, exercise within three years after vesting | New compensation evidence, not already-issued shares or an additional verified Sojern cash-backstop liability |

Sources: [30 November board outcome](https://nsearchives.nseindia.com/corporate/RATEGAIN_30112026162411_RG_SE_301126.pdf), [1 December original SAR filing](https://nsearchives.nseindia.com/corporate/RATEGAIN_01122026103012_RG_NRC_SAR011226.pdf).

The new SAR filing was downloaded from NSE and read. The FY26 annual report says shares delivered for SARs are not fixed. The 66,450 units are about 0.056% of the issued-share denominator only as a scale comparison, not a dilution calculation. The filing does not state a new acquisition cash floor. I retain the original 0.5% annual ordinary dilution assumption, rather than charging the same new grant again as a separate cash claim. Neither base price being above the current quote makes an unvested option economically worthless. [Annual report, printed pages 336–337](https://investors.rategain.com/media/uzbfg0iu/rategain-annual-report-fy-2025-26.pdf).

No later executed HDFC terms or correction to the $50 million/$35 million presentation was found in the scoped 1 December searches. This is a bounded search result, not proof that no other filing exists. The original model still begins from 30 September cash and debt, conservatively funds the full original $29 million employee award/earnout convention, and repays debt from internally generated cash. The $15 million backstop is a minimum benefit, not a verified maximum liability. It is also not a verified unpaid balance.

For scale, a hypothetical **1 percentage point lower external cost on ₹340 crore** saves ₹3.40 crore before tax or **₹2.52 crore after a 26% tax assumption**, only about 0.51% of the working first-year normalized owner cash. Actual fees, hedging and disbursement could change this. A 3 percentage point operating-margin loss matters much more: the existing 20% margin sensitivity returns about **8.00% / 10.04%**, versus **12.06% / 11.93%** at 23%. The refinancing headline should not displace customer and media economics as the main research priority.

## 8. Price-only returns and the evidence that changes the decision

| Unchanged operating path | Exit owner-cash multiple, five / ten years | Return at ₹654.65, five / ten years |
|---|---:|---:|
| Working | 18x / 18x | **12.06% / 11.93%** |
| Working, current entry multiple retained | 17.04065x / 17.04065x | **11.00% / 11.48%** |
| Success | 22x / 22x | 22.68% / 18.82% |
| Stress, with assumed rescue issuance | 14x / 12x | −6.78% / −0.42% |
| Severe funding stress, with assumed rescue issuance | 12x / 10x | −18.54% / −8.20% |

These are unweighted assumption paths, not expected returns. Price-only means the stress paths retain the old hypothetical future equity-issue price as well as all other cash flows. If future capital is priced off today's lower quote, dilution would be slightly worse. The working and success paths have no rescue issuance. The old 17.21965x multiple is preserved separately in the calculation as the **prior reference multiple**, not mislabeled today's unchanged multiple.

| Working entry illustration, including both costs | Five years | Ten years |
|---|---:|---:|
| 10% comparison | ₹718.24 | ₹779.11 |
| 12% comparison | ₹656.36 | ₹650.65 |
| 15% comparison | ₹575.10 | ₹499.51 |

The lower price improves the proposition modestly. It does not justify raising growth or margins. Three observations can materially change conviction:

1. **Profitable repeat purchasing:** disclosed MarTech cohorts or customer records showing repeat spending, cancellation-adjusted fee collection and contribution after media, rather than importing DaaS retention. This would validate the customer relationship as a reusable asset. Lost clients or growth bought through media subsidies would weaken it.
2. **Incremental customer benefit:** a properly designed holdout or credible independent campaign comparison, with new bookings and OTA substitution separated. A positive customer contribution at the actual fee would strengthen the durability case. Persistent high attributed ROAS without a plausible economic contribution would weaken pricing power.
3. **Execution converts to owner cash:** organic vertical growth, Corporate recovery and new sales-team productivity while sustaining the modeled margin and collection discipline. New financing terms can refine cash cost, but repeated acquisitions or incentive obligations must be fully funded. Missing published cohort data limits confidence rather than being invented as a universal governance veto.

The next investment decision should be based on this commercial conversion, the user's actual return preference and portfolio alternatives. The new evidence supports continued priority research and conditional policy review. It does not support an automatic buy or a premium valuation justified by AI terminology.

## Evidence and reproducibility

[Source manifest](source-manifest.json) distinguishes new captured originals, failed original downloads and recovered prior evidence. [Analysis script](analysis.py) reads the final reviewed prior results by SHA-256 and writes only this new directory. The NSE archive hash is independently verified and the exact `ClsPric` row is retained in the inputs. The current close is ₹654.65, distinct from `LastPric` ₹655.00. Captured sources and parsed text live in the companion source folder. The same-byte recovery of an older filing is not a new issuer disclosure.

This is a focused customer-economics and event update, not a new full integrity review. Customer selection is small and purposive. Campaign records do not estimate population retention. No new live investment, probability calibration or independent investment-validation outcome is claimed.
