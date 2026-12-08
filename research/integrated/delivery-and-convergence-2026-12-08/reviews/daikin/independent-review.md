# Daikin independent review

**8 December 2026. Selected author version: v4-explicit-commitment-fee.**

**Conclusion: PASS_WITH_EXPLICIT_ASSUMPTION_LIMITS. No material arithmetic correction is requested.** The model consistently distinguishes paid investment, shareholder cash and terminal claims. Its positive retained-current return is conditional on retaining a high valuation. The review does not establish that management will deliver the assumed margins, acquisition prices or cash timing.

## 1. Review result and boundaries

The independent calculator imports no author functions. It reads the frozen inputs and reported model choices, reconstructs the annual operating, capital, financing and distribution bridges, and tests the acquisition choices against the declared budget and binding cash constraints. A separate execution replays the author's calculator to test reproducibility. These are different checks, and neither makes the business assumptions facts.

| Check | Result |
|---|---|
| Independent numerical comparisons | 3,079 passed, zero failed |
| Annual cash rows | 70 across adverse, working, success, three stresses and the FCSR upper-share-count sensitivity |
| Author replay | All four deterministic output files match the selected author version byte for byte |
| Runtime | Python 3.12.14 for both executions |
| Independently reconstructed retained-current multiple | 33.87721233974268x |
| Historical investing component difference | JPY0.001bn, within the report's truncated-million precision |
| Historical financing component difference | JPY-0.001bn, within the same precision |
| Historical ending-cash difference | JPY0.003bn, within the same precision |
| Independent reverse-growth root search | Not performed. Author grid results were replayed, not independently re-solved |

The independent checks cover opening cash, deposits, basic and analytical shares, working capital, paid acquisitions, first-year and later acquired sales, organic capital needs, goodwill amortization, financial interest, cash leases, commitment fees, cash taxes, minority distributions, pension cash, principal maturities, reserves, shareholder distributions and terminal enterprise-to-equity bridges. Five- and ten-year IRRs and conditional entry prices were recomputed from cash flows.

Source inspection covered the captured original financial reports and statutory filings, legal notice and two customer studies discussed below. Original-byte provenance belongs to the author's [source ledger](../../daikin/source-ledger.json) and [custody record](../../daikin/custody.json). This review does not claim a second independent retrieval of those originals or certification of every number in the narrative.

## 2. Funding and strategy assessment

### Paid acquisitions are tied to purchased growth

The current version correctly separates organic growth from acquired revenue. Acquired revenue starts only after the model pays the purchase price. First-year recognition is half of the purchased annual run rate. Later years use the closing acquired run rate. The purchase price includes acquired working capital and productive capacity, so charging both the purchase price and a second full acquisition-related capital requirement would double count the same resources. The selected terminal calculation avoids that duplication.

The JPY500bn five-year acquisition plan is fully paid in the working and success paths. The adverse path pays approximately JPY294.5bn and leaves approximately JPY205.5bn deferred. That is a strategic shortfall, not a fully delivered JPY500bn strategy. The deferred purchase creates no acquired revenue. Funding affordability is an analyst response rule. It does not prove that sellers, management priorities or acquisition timing will permit the exact sequence.

Working-case AI option revenue remains zero while the model pays incremental option investment. This is an appropriate distinction between financing an opportunity and assuming its commercial success. Success-case option sales remain an explicit hypothesis.

### The liquidity calculation has a clear but limited meaning

The opening cash balance is synthetic. September cash equivalents are reduced for the planned December dividend, a scheduled October bond redemption and historically pledged cash. Unobserved October-to-December operating cash is not added. It is therefore not an observed 7 December bank balance. D01 and D25 support the September facts, while the post-period bridge and time convention remain stated model assumptions.

Term deposits are separate from cash equivalents. The model releases JPY270.415bn during its first year and challenges that release in stress. The precise current maturity, country restrictions and ability to transfer this money to the needed legal entities are not fully verified. This is a material evidence gap because cash in the group is not automatically available to every subsidiary or creditor.

The model repays scheduled financial debt, funds an operating reserve and prefunds next-year principal without assuming new debt or equity. The noncurrent bank maturity allocation is a proxy, not an instrument-level verified schedule. Those conservative conventions are internally coherent, but annual funding does not prove that every intrayear settlement can be met. A reserve deficit is also different from negative cash or corporate insolvency. The research should retain those distinctions when describing the stress results.

### Identified financial costs are paid, with one unresolved scope item

The statutory annual filing D26 reports JPY0.859bn in commitment fees. Version 4 explicitly pays that fee, scaled with sales, with its tax effect. The same filing reports historical undrawn credit commitments. The model does not count those historical facilities as currently available borrowing, which is appropriate without verified current terms.

The H1 cash statement includes JPY3.466bn of other financing and JPY19.697bn of other investing whose full composition has not been established. They remain deducted in the historical reconciliation. The explicit forward commitment fee closes one known omission, but does not explain every component of the unidentified financing outflow. The model should therefore be described as funding its identified obligations and declared investment budgets, not as having verified every future cash claim. D01, D26 and the input scope note support that qualification.

## 3. Shares and outside-owner claims

The September statutory share data support 293,113,973 issued shares and 14,907,286 treasury shares. Issued shares remained unchanged at the 6 November filing date. These observations are not a complete December treasury and contingent-share register. The analytical denominator of 278.5m and the separate upper-share-count sensitivity are clearly identified assumptions. [D01, D25]

The 7 September FCSR announcement completed adjustment period 4 of 6, not the whole program. The November statutory filing still discloses warrants 29 and 30. Each uses an initial tranche of 2,414,783 shares and a price-dependent delivery formula. Adding the full two initial quantities supplies a mathematical ceiling sensitivity before any further anti-dilution adjustments. It is not an expected issuance estimate. Subsequent settlements remain unverified. [D19, D25]

The minority cash rule and 3% terminal enterprise claim are analyst proxies. They are consistently applied, but do not substitute for a subsidiary-by-subsidiary valuation of minority ownership and upstream dividend restrictions. The model also pays pension claims rather than silently treating them as ordinary operating equity value.

Full recurring lease principal and interest are deducted in cash. Excluding the lease liability from a second terminal debt subtraction is consistent with valuing a business that continues to pay those lease cash costs. There is no separately verified future lease-liability rollforward. The validity of the convention still depends on recurring lease cash being sufficient to sustain the modeled asset base and growth.

## 4. Terminal value and normalization

The primary terminal convention applies an 8% unlevered discount rate and 2% total perpetual growth. Terminal cash funds maintenance, ongoing leases, acquired and organic growth, working capital, additional operating reserves, taxes and commitment fees. The resulting 16.6667x funded next-year cash multiple follows from those assumptions. Neither the discount rate nor the perpetual growth rate is an observed market fact.

The retained-current convention is a valid countercase because it calibrates the current enterprise claim against a consistently constructed current-run-rate cash denominator, then keeps that multiple fixed. It is not independent proof of fair value. At 33.8772x, retaining the present valuation while improving the cash denominator is a strong assumption. The difference between working five- and ten-year primary IRRs of approximately -0.15% and 3.99%, and retained-current IRRs of approximately 14.83% and 10.66%, should remain prominent. [Frozen results.json]

The current-run-rate normalization uses JPY55bn of goodwill amortization. This should be labeled a rounded normalization, not exact issuer guidance. FY2025 amortization of JPY51.372bn plus current H1 JPY27.847bn less prior H1 JPY24.494bn gives approximately JPY54.725bn over the latest twelve months. D04 and D01 support the components. No numerical correction is needed for the rounding, but its provenance must be clear.

The terminal sensitivity grid appropriately recalculates reinvestment when growth changes. The review independently rebuilt the primary and retained terminal formulas for the selected annual paths. It did not independently solve all reverse-growth roots or certify that the chosen discount and growth range captures every economically plausible future.

## 5. Customer evidence and legal scope

| Evidence inspected | What it supports | What it does not establish |
|---|---|---|
| Tokyu, ITFOR, Osaka University and Daikin joint office trial, 17 March 2026, D16 | Reported annual electricity reduction of 7,912kWh, or 24.6%, in the stated 2025 office application | General customer payback, universal savings, fully isolated weather and occupancy effects, or Daikin's share of the saving |
| CEE full dual-fuel rooftop-unit report, D24 | Measured operation of two units and modeled comparison with a conventional gas/DX baseline | A randomized whole-market replacement trial, measured customer bill savings, or evidence of manufacturer pricing power |
| Daikin legal notice, 14 May 2026, D06 | The company disclosed four putative US class actions and could not reasonably estimate financial impact at that date | A merits finding, current case closure, quantified loss or insurance recovery |

CEE's study was commissioned by Daikin. Its large site-energy savings use a hypothetical conventional baseline, including assumed furnace efficiency and operation. Site energy, emissions and money are different metrics. The report's technical evidence can support application-specific efficiency without demonstrating broad adoption economics.

The office tariff calculations are useful pricing boundaries. They are not measured payback because the installation price, service fee, financing and incremental maintenance are not established. Keeping that distinction prevents a physical efficiency benefit from being converted directly into an assumed supplier margin.

The arbitrary JPY100bn cash-call stress is a resilience scenario, not a legal estimate or a maximum liability. The source record does not establish a current Daikin-specific merits outcome. Broader PFAS exposure is also not closed by this review. Allegations should remain allegations, and unidentified risk should remain unidentified rather than being assigned a fabricated probability.

## 6. Exact frozen artifacts and execution record

| Frozen author file | SHA-256 |
|---|---|
| inputs.json | `d4c09942c86bbdd3743eeb8ee438dba2bf92103b3ceb949972a701bf9a6c7134` |
| calculate.py | `fa9fc481cce6c66d3bd1ab82ef311a38e5bcec96125257585a276446129b46d7` |
| results.json | `5bf425ae015acb12b0fea2ad13c56d1b3f6e52390a51375aa8ddd96a05bf154d` |
| annual.csv | `d73415ac2fdc429c8733680062cd91e53dea8e25e63296336b2fa65c1f33b48c` |
| stress_annual.csv | `fa0e12ed8b1d845e8b6b80171df3c925533ce3fba0ec52ae8d9f6f382afce9bd` |
| reverse_growth_trials.json | `6b9051ef830601e5d0b954ba6b8ad766b00c826d70b9026bead9ddf472cf69f1` |

Exactly two material reviewer executions were made, both retained under [review-v001](review-v001/):

1. The independent review ran at 06:56:05.865783 to 06:56:06.065327 UTC on 8 December 2026. It exited 0. Outputs are `independent-checks.json` and `independent-summary.json`. Exact code, inputs, author output snapshot, stdout, stderr and [receipt](review-v001/independent-run-receipt.json) are retained.
2. The author replay ran at 06:56:06.074173 to 06:56:08.008574 UTC. It exited 0. Outputs are `results.json`, `annual.csv`, `stress_annual.csv` and `reverse_growth_trials.json`, all byte-identical to the frozen author set. The fresh execution directory and [receipt](review-v001/author-replay/run-receipt.json) are retained.

No earlier materially executed reviewer draft or failure is omitted. Source reading, narrative drafting and file hashing do not create additional financial scenario runs.

For replay, first copy the complete relevant execution directory to a new location. Run `independent_review.py` for the independent comparison or `calculate.py` inside a fresh copy of `author-replay` for author reproduction. Use `/home/agent/.local/share/uv/python/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12`. Do not overwrite the preserved execution directories.

The review is complete for its declared scope. Investment judgment remains conditional on the source gaps, strategy and valuation assumptions above.
