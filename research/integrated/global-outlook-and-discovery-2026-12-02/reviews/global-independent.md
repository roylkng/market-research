# Independent review: global discovery

Reviewer: Rishabh underwriting agent, separate from the global-discovery author. Date: 2 December 2026. Scope: source-to-input economic bridges, security identity, cash and future-share conventions, mathematical reproduction and the distinction between discovery and a completed investment case.

**Disposition: PASS WITH LIMITATIONS for publication as bounded discovery. No blocking finding remains.** This is not approval of a trade, expected-return ranking or fully funded owner-cash forecast. The first three priorities remain research priorities. No review conclusion upgrades the eight companies to completed buy cases.

## Material independent finding and resolution

The Wärtsilä service thesis needed more balance. Its primary net-sales bridge shows nine-month service sales down 6% reported and down 1% organically. Disposals account for four percentage points and FX for one. Equipment sales rose 12% reported and 23% organically. Q3 organic service sales were flat. The original discovery narrative explained the installed-base opportunity without presenting this contrast.

The author added the distinction to README, reported inputs and shortlist after the review request. This is a meaningful economic qualifier. Current reported growth does not yet establish accelerating service revenue. It is not grounds to assume that the installed base has no value. The update does not alter any calculated return.

The author also clarified custody for the diluted-EPS correction. The €1.08 basic-EPS anchor appeared only in pre-model research notes and a parent message. No saved or executed calculator/input/result version used it. The first saved and executed model used €1.07. No reconstructed superseded output is presented as an original artifact.

## Economic and source checks

| Item | Independent check | Conclusion |
|---|---|---|
| Wärtsilä cash | Read the original quarterly report cash-flow table: CFO €1,087m, working-capital cash source €551m, net cash capex €134m | €402m residual reconciles. Advance balances increase €667m, but that overlapping balance change is not subtracted again |
| Wärtsilä scope | Read the cash-flow footnote and October transaction disclosure | Consolidated cash includes discontinued operations. Continuing EPS excludes them. Storage became a 50/50 venture on 1 October. The packet does not add all €2.165bn net cash or a separate JV option to valuation |
| Wärtsilä diluted EPS | Read the key-figures table directly | FY2025 continuing diluted EPS €1.02 minus nine-month2025 €0.73 plus nine-month2026 €0.78 equals €1.07. The rounded-period bridge is explicitly a proxy |
| TSMC identity | Read the SEC securities exhibit | One ADS represents five ordinary shares. Dividing 25.932bn diluted ordinary shares by five gives the proper ADS-equivalent denominator |
| TSMC cash | Read management report's quarterly FCF series and Q3 cash table | NT$919.77bn CFO less NT$443.21bn capex is NT$476.56bn. The four-quarter series sums to NT$1,480.73bn. FX translation and capitalization use their disclosed dates and proxies |
| MercadoLibre cash | Read the SEC-filed issuer reconciliation and the operating/investing cash-flow tables | 8,687 +38 −3,574 −1,215 −6,212 +2,719 equals $443m adjusted FCF. Restricted funds, loans and fintech funding remain separate. Additional commerce/corporate borrowing is not included in that $443m figure |
| MercadoLibre interpretation | Reviewed model and narrative | Negative pre-fintech-funding residual is not called industrial free cash flow or evidence of improper funding. Credit capital, loss cohorts, funding and standalone commerce cash remain open |
| Tencent prepayments | Read the primary release and full financial results | 2.6 −65.1 −4.6 −2.0 equals −RMB69.1bn FCF. The difference from RMB16.9bn excluding compute prepayments is RMB86bn. It is real cash spent, not an owner-cash add-back. Recognized capex RMB81.433bn is not confused with cash capex |
| Schneider financing | Read captured PTC transaction and regulated-release register | $22.6bn equity consideration and $23.7bn enterprise value are distinct. The €6bn equity raise, €6bn euro bond issue and $10bn bonds priced are identified with their actual status. Proposed acquisition value is not simply added to historical net debt to invent a post-deal EV |
| Schneider shares | Independently opened the official share/voting register through web retrieval | October31 has 603,605,363 issued shares versus578,605,363 at September30. Increase25m, approximately4.32%. Issued shares are not represented as an exact outside or fully diluted count. Original bytes remain unavailable, as stated |
| Alphabet future claims | Read the captured issuer release's preferred/common dividend and balance-sheet disclosures | The 0.54% reported FCF yield is explicitly before economic compensation and mandatory-convertible preferred claims. It is a historical common-equity proxy, not completed owner valuation |

Source references are the corresponding IDs in `global-discovery/source-manifest.json`. The independent web retrieval for Schneider is [the official share-count page](https://www.se.com/ww/en/about-us/investor-relations/regulatory-information/share-count-voting-rights/), tool reference `turn192744299view0`. That retrieval confirms content but does not create original-file custody or a download hash.

## Quotes, currencies and future equity

The captured price histories were checked against the actual regular-session rows for Wärtsilä, Schneider, MercadoLibre, Alphabet, Nintendo and TSMC. The WEG page identifies the December1 close at R$49.51, with a local close timestamp. The official HKEX quotation identifies the HKD Tencent counter and HK$350 close. After-hours US quotes were not used. Nintendo's December2 completed Tokyo close is separately disclosed while the main panel keeps December1 local sessions. This is an asynchronous comparison, not a simultaneous executable basket.

The captured ECB page is dated December1 and quotes all currencies against EUR. The Taiwan central-bank table gives32.943NTD/USD for December1. The calculator uses the correct direction of conversion. Constant annual FX-change sensitivities transform each year's local cash flow consistently. The numbers are reference translations, not executable FX rates or currency forecasts.

Wärtsilä and MercadoLibre begin with the stated diluted earnings bases and apply incremental future share dilution. Growth rates are aggregate profit assumptions before that incremental dilution. They are not presented as funded cash forecasts. Tencent's reverse requirement is expressed per future ordinary share after all economic claims. Its fixed Q3 share denominator is used only for illustrative group equivalents. The packet does not claim the future count is known or that buybacks make compensation free.

## Independent numerical work

Using Python3.12.14, the reviewer imported the calculator without mutating the discovery lane. Serialized results and all **90 annual cash rows** matched the committed-format files exactly. After the service-mix input and narrative update, the same comparison was repeated to resolve the changed-file risk. No calculation changed.

Separately from calling the model, the reviewer discounted Wärtsilä's annual cash flows at each reported IRR. The largest residual versus entry cost was approximately8.14e−8EUR, consistent with rounded reported rates. MercadoLibre's zero-dividend IRRs were checked against the terminal-value closed form. Tencent's reverse per-share cash requirements were independently converted back to terminal prices and discounted with annual dividends to entry cost. TSMC's five-for-one ADS denominator was checked directly.

All **30 captured originals** were rehashed and their byte lengths compared to the manifest. The Schneider share-register entry remains the31st source with no original capture. A hash verifies file identity, not the correctness of management's economic assertions.

## Publication limits

The company set is purposive. It is not evidence that every global security or geography was screened. Detailed customer references, team succession, governance, legal access and all future employee/financing claims remain incomplete. Ordinary missing commercial information is not treated as adverse integrity evidence.

The conditional earnings and dividend paths may identify useful valuation requirements. They do not demonstrate that the necessary investment, credit capital or compute procurement is funded. Wärtsilä's retained-profit feasibility, Tencent's recurring compute burden and MercadoLibre's credit capital are the next full cases, not conclusions silently resolved by this review.

No calibrated probabilities, expected alpha, realized investment outcome or portfolio recommendation is created. This review and the reproduced calculations add **zero independent market trials and zero investment-validation evidence**.
