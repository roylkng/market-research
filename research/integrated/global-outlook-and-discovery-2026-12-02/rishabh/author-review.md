# Rishabh author review

Date: 2 December 2026. Current model: **v1.3**. Role: author review, not independent review. Disposition: ready for separate review. Research only.

## Evidence and scope checks

Twenty distinct original source files were captured and rehashed. Their total size is 52,462,114 bytes. The source manifest distinguishes document date, financial scope, capture time and local file timestamp. The first four source-download clocks were not logged, so their filesystem timestamps are not presented as authenticated download times. The original EPS-error filing and the revised filing are separate custody records, not separate observations of the business.

The revised H1 balance sheet and cash-flow pages were rendered and visually checked. The geography pie was rendered because text extraction alone could have assigned the 60.3% segment to the wrong geography. It belongs to Europe. The annual audit page 206 was rendered and inspected. The annual-report debt, employee compensation, claims, acquisition and control notes were read. PDF page 139 contains note 67 on printed page 273. Source originals and rendered inspection images are in the work lane.

Current share count follows the direct September XBRL total and two distinct October exercises. It does not add duplicated filings or treat the annual authorized employee pool as current awards. Direct September fully diluted shares are 39,155,467. October exercises move shares from options to issued equity without increasing that total. The cash proceeds of 2.0428675 are added because they follow the September cash balance. Future exercise proceeds are not credited without a reconciled strike mix.

The official completed-close ZIP was captured and its EQ row checked against ISIN INE0N2P01017. The model uses ClsPric ₹600.80, not LastPric ₹603.00. No December 2 completed close is claimed. One-day volume is not used as an execution-capacity estimate.

Product and stakeholder claims retain their evidence level. TME confirms commercial availability of a meter. The data-centre release is an issuer award claim, with customer identity and acceptance unknown. Microsys and Lumel acquisition statements are group sources, not independent customer endorsements. PROMOTIC's perpetual runtime and free-upgrade terms prevent an unsupported subscription-revenue inference. Siemens is a feature competitor, not a validated financial comparable.

## Material author corrections, preserved exactly

| Version | What changed | Working five / ten-year return |
|---|---|---:|
| v1 initial | First executed model, before additional financing boundaries | 3.5971% / 8.1085% |
| v1.1 | Added no-uncommitted-funding and debt-only severe boundaries plus doubled-SAR sensitivity. No operating forecast changed | 3.5971% / 8.1085% |
| v1.2 | Separately settles 7.520 opening net income-tax liability in year 1. Future operating tax did not discharge that opening obligation | 3.5332% / 8.0773% |
| **v1.3 current** | The annual CARO table identifies 0.363 already deposited against the 0.608 PF demand. Remove that deposit from the future claim budget | **3.5361% / 8.0787%** |

The tax correction affects funding nonlinearly. Severe-path rescue equity rises from approximately 16.21 in v1 to approximately **28.35** in the current model, while the cumulative new-debt cap remains 60. Current severe returns are −35.04% / −13.85%. The initial severe path was not deliberately made to fail. The current path also survives only under its stated hypothetical financing.

Exact inputs, calculators, results and annual ledgers are retained in `superseded-draft-v1`, `superseded-draft-v1.1` and `superseded-draft-v1.2`, with custody metadata. The original work copies also remain. These are real preserved outputs, not reconstructed historical drafts. The source-reading scratch summary contained a PAT transcription typo before the first model execution. The model uses the revised statement's 37.491 group PAT and 37.052 parent PAT. No numerical decision was published from that scratch typo.

## Cash and financing checks

The 67.735 of borrowing is actual financial debt. Noncurrent 36.516 is not a grant. Annual notes describe the EUR8 million ING casting loan, monthly repayment and property collateral. The scenario's simplified repayment schedule accelerates the remaining noncurrent balance into years 2 and 3. No loan forgiveness is assumed.

The model carries all maintenance and growth capex, working-capital changes, full renewing lease cash, cash taxes, explicit opening income-tax settlement, minority cash, SAR payments, claims and finite subsidy/benefit cash allowances. Existing dividends and the H1 subsidy refund are not paid twice. The old statutory provision and deposit under protest are not both charged as fresh cash. The PF deposit correction prevents a smaller double payment.

The cash restriction and NCI opening exclusions are stated assumptions, not measured allocations of each bank account. Long-term financial assets are excluded. The gap between statement-derived net cash and management's wider number is not presented as fraud. Other current financial balances enter a broader operating-working-capital proxy. Their September detailed composition is unavailable. The five-point additional working-capital sensitivity gives a useful economic bound rather than pretending the proxy is exact.

Parent funding pays 100% of negative cash. No minority contribution or unexercised-option contribution finances losses. Minority cash is conservatively charged on positive EEI cash before growth rather than simply applying a minority fraction to a negative consolidated cash balance. The legal subsidiary cash waterfall is not reconstructed, so the effective allocation remains an assumption.

Future ordinary share grants appear as dilution during the explicit years and an economic compensation claim after the horizon. They are not also deducted as cash wages. Cash-settled SARs receive a separate finite cash budget. A doubled working SAR budget is tested. All modeled external funding is capped, new borrowing pays its own half-year interest, and later debt principal is paid. Dividends are prohibited in years requiring new external funding.

The severe no-funding boundary breaches the 60 operating buffer in year 1 with 48.41 cash still present. Debt-only financing first breaches it in year 3 with 40.19 cash. The model stops and marks long-horizon IRRs undefined. It does not call these legal defaults, cash insolvency or observed outcomes.

## Terminal and valuation checks

The cash terminal includes maintenance, growth fixed assets, incremental working capital, reserve growth, renewing leases, tax and minority cash. It includes only interest on required operating cash, while adding excess treasury principal separately. Debt is subtracted. This prevents double-counting interest on treasury whose principal is already added to value.

Both continued higher-growth funding and normalized 5% growth are shown. The normalized case is a separate harvest assumption. The working EBITDA exit sensitivity preserves the entry analytical 16.08x adjusted-EBITDA convention and gives 13.61% / 12.24%. The note makes clear that the lower cash returns depend substantially on exit valuation. Neither convention is treated as an externally established fair multiple.

Initial independent-review feedback identified that the EBITDA sensitivity uses full consolidated EBITDA before rent without a separate terminal NCI-enterprise and lease-liability bridge. The author has explicitly labelled this a generous consolidated market-mark convention, not a parent cash-equivalent valuation. The principal owner-cash cases already charge minority cash and full lease renewals. No claim is made that the EBITDA sensitivity clears those economic claims through a separately verified allocation.

The 18x, 20x, 25x and 30x cash grid, margin sensitivity, casting nonrecovery, cash-restriction, spare-capacity and working-capital sensitivities are labelled dependent calculations. Reverse entries at 10%, 12% and 15% are user-preference illustrations, not a universal required return or calibrated price forecast. Personal taxes and verified cross-border dividend capacity are outside the model.

## Control and capital-allocation findings

The case retains the annual auditor's missing database audit trail, quarterly bank-collateral discrepancies, and overdue loan renewal. It also retains management's explanations and the auditor's no-tampering-encountered language. None establishes deliberate falsification. The finding is scoped to the reported systems and entities, with current remediation unverified. It is a separate review gate that growth and valuation do not compensate for.

The standalone subsidiary loan to Shanghai VA Instrument is distinguished from the consolidated external loan to Shanghai VA Export & Import. The former is not incorrectly treated as an additional external group receivable. The acquisition consideration is supported by the exchange filing and final purchase-price allocation. The acquisition filing's Czech turnover unit/decimal ambiguity is left unresolved and excluded from valuation.

## Execution and handoff

Reference runtime: Python 3.12.14. Author verification imported each of the four versioned calculators and compared serialized results and annual CSV bytes exactly with retained outputs. Current output has **134 annual rows**, initial v1 has 120, and v1.1/v1.2 each have 134. The maximum current cash and debt bridge errors are floating-point noise below 1e−8 crore. Share bridges are below 1e−6 shares. Source byte hashes were reverified separately. Details and artifact hashes are in [verification.json](verification.json).

The calculations establish deterministic internal consistency. They add **zero independent market trials**, **zero realized outcomes** and **zero investment-validation evidence**. No frozen protocols, portfolio rules, schedules, trades or shared accounting were changed. Independent review remains a separate responsibility.
