# Independent review: Rishabh Instruments

Reviewer: the Pricol lane agent, not the Rishabh author. Date: 2 December 2026 IST.

**Disposition: PASS_WITH_LIMITATIONS for research publication. No blocking finding remains. This does not approve a trade or validate forecasting skill.**

The WATCH conclusion is supportable as a research decision because product cash economics and scoped financial-control remediation remain unresolved. It must not be presented as an objective mathematical rejection of the stock. The retained-entry-EBITDA sensitivity earns substantially more than the normalized owner-cash convention, and the report now makes that dependence prominent.

## Scope and version

Reviewed current **v1.3** inputs, calculator, results, annual ledger, README, author review and source manifest. No Rishabh files were edited by this reviewer. The author added an explicit limitation to the EBITDA mark in response to review feedback.

| Artifact | Reviewed SHA-256 |
|---|---|
| `inputs.json` | `73d8d4881254fcfc1fc328f2c006d280f899acf0c92fda7fb00748588113d8f3` |
| `calculate.py` | `5f44c56b559ed08dcdf733612e7bb16ed770b367f02f3a7bf765f49afd9a32dd` |
| `results.json` | `a657a98219d62cc8364f5ac055e38f42699e4c8b669aaf3ee8ed55551cf93ee1` |
| `README.md` after terminal-scope clarification | `49efdf66b4dc02f6a51d9e7ac26a1f85bd890914e786dd37a75939c72696e211` |

The reference Python 3.12.14 calculator was imported and evaluated in memory. Its serialized result and all **134 annual CSV rows** matched the retained outputs exactly. All **20 original-source file hashes** matched the manifest. IRR NPVs were recomputed independently from generated investor cash flows. Maximum model cash/debt bridge differences are below 1e-8 crore and share differences below 1e-6 shares. These establish reproducibility and internal arithmetic consistency only.

## Findings and disposition

### 1. Terminal EBITDA mark needs a different evidence label from owner cash

**Finding:** the unchanged entry analytical EV/adjusted-EBITDA convention uses consolidated EBITDA before cash rent. It does not separately reconcile the terminal minority-enterprise claim or lease liability. The principal owner-cash paths do charge minority cash and renewing leases.

**Resolution:** the author now calls the EBITDA result a generous consolidated market-mark convention and explicitly says it is not a separately reconciled parent cash-equivalent valuation. This is adequate for a sensitivity intended to demonstrate valuation dependence.

I also ran an illustrative terminal-only haircut. I held the published entry multiple unchanged, deducted that multiple times terminal cash rent, and deducted 25 times the modeled terminal NCI cash. The combined claim is deducted before the existing continuing-grant adjustment.

| Working EBITDA-mark sensitivity | Five-year IRR | Ten-year IRR |
|---|---:|---:|
| Published | 13.61% | 12.24% |
| Illustrative additional terminal claims | 13.06% | 12.00% |

At ten years the illustrative pre-grant claims are ₹65.49 crore for rent and ₹98.68 crore for NCI. These are **not independently valued legal claims or a fully reconciled current-to-future valuation**. A complete comparable basis would also reconsider the entry lease/NCI convention. This probe only measures how large the omitted terminal bridge might be under stated simple assumptions.

The effect is modest relative to the approximately 4.16 percentage-point difference between the published ten-year EBITDA mark and the 8.08% normalized owner-cash case. The principal explanation for the weaker cash return remains the choice of capitalization and funded terminal growth, not this terminal ownership adjustment. No additional numerical change is required for publication with the explicit limitation retained.

The exact dependent probe is reproducible with `python3.12 reviews/rishabh_review.py` from the packet directory. It reads the baseline without modifying it and writes `rishabh-review-results.json`. Both the code and output retain the ownership/cash-convention limits.

### 2. Financing limits and minority claims are bounded rather than silently subsidized

The opening issued/option bridge reconciles. October exercises move options into issued shares without raising the existing fully diluted total. Their ₹2.0428675 crore cash proceeds are included after the September snapshot. Unreconciled remaining exercise proceeds are not credited. Cash-settled SARs remain cash claims, not additional shares.

Future share grants dilute the explicit annual share count and continue as an economic claim at exit. The same grants are not also charged as cash expense. The NCI proxy takes a share of positive EEI operating cash before growth. The model finances all negative cash and growth capital without inventing minority contributions. The legal subsidiary cash waterfall is not fully reconstructed, and that limitation is correctly stated.

The model repays ₹67.735 crore opening debt, charges cash interest on existing borrowing and half-year interest on new draws, and amortizes new debt. New drawings are capped cumulatively at ₹60 crore, with a separately capped ₹40 crore rescue-equity pool. Those are hypothetical resources, not committed facilities. Dividends stop in years requiring new borrowing or rescue equity.

The severe no-funding case first breaches a ₹60 crore operating reserve while still holding ₹48.41 crore cash. The debt-only case first breaches it with ₹40.19 crore cash. The report correctly avoids calling these events legal defaults or cash insolvency. Undefined horizon returns are preferable to continuing the forecast through an unfinanced plan.

### 3. Historical cash claims agree with the examined statement

I visually inspected the revised H1 consolidated cash-flow page. It supports CFO ₹47.088 crore, investment ₹25.405 crore, subsidy refund ₹4.963 crore, interest paid ₹3.059 crore and lease principal ₹0.906 crore. The resulting selected cash residual of ₹12.755 crore after the subsidy refund is arithmetically correct. The further deduction for noncash share payment is labelled an economic diagnostic, not an additional historical cash outflow. [Revised H1 filing, R1](https://nsearchives.nseindia.in/corporate/RISHABH_13112026232215_RIL_BMOutcome_13112026_Revised_Executed.pdf)

The opening cash restrictions, NCI book-value cash exclusion, other-current-balance working-capital proxy and employee/claim budgets remain assumptions. Detailed classification could change the timing or reveal overlap between working-capital normalization and separate legacy cash allowances. The author flags these limitations. Their use supports a bounded case, not a claim of precisely reconstructed distributable cash.

### 4. Financial-control findings are scoped accurately

I read the annual auditor's bank-submission and loan-renewal tables and visually inspected printed page 206 of the consolidated auditor's report.

- The database-level audit-log limitation applies to the holding company and its Indian subsidiary's described accounting system. The auditor also says no tampering was encountered where trails were enabled. The case preserves both statements.
- The March bank-return receivable difference is ₹7.137 crore and the inventory difference ₹5.530 crore, with opposite directions. The reported timing explanation is retained. Neither difference alone establishes intentional misstatement.
- The ₹1.42 crore overdue subsidiary amount settled by renewal and extension is supported by the auditor table. It is correctly distinguished from the different consolidated external loan counterparty.
- The ₹0.363 crore PF deposit already paid is excluded from the future demand budget. This avoids a documented duplicate cash charge.

These are source-supported adverse control/capital-discipline observations, not a fraud finding, an all-system audit, or a qualified group financial-statement opinion. The review gate is an analyst decision that requires remediation evidence. The published note does not falsely claim remediation or regulatory clearance. [FY26 annual report, R4](https://nsearchives.nseindia.in/annual_reports/AR_29685_RISHABH_2025_2026_A_13418243_09072026185617.pdf)

## Decision integrity

The capability thesis receives substantive treatment. A real instrument/software/distribution platform is distinguished from unsupported subscription economics. Product availability and issuer integration-project claims are not treated as independently confirmed customer profits. Solar/EMS contribution margins are not substituted for EBITDA margins, and casting prospects are not treated as signed orders.

The model pays for future capital and working capital rather than extrapolating the favorable half-year cash statement. It preserves an adverse path and a severe financing path. The 25x normalized cash convention is explicitly hypothetical, and the report includes 18x to 30x sensitivities, a continued-growth cash alternative and the retained-entry-multiple countercase. No universal required return or calibrated scenario probabilities are asserted.

**Remaining research priorities:** detailed product cash margins, actual HPDC contracts and support policy, verified control remediation, accessible cash by jurisdiction and remaining SAR/subsidy obligations. These can change underwriting. A repeat calculation alone cannot.

This review adds zero independent market trials and zero realized investment-validation evidence. It is independent analytical review of one dependent research packet.
