# Ajanta author review and execution history

## Outcome

The corrected v2 is ready for integration. `PASS_CURRENT_PRICE / WATCH_BRANDED_CASH_DELIVERY` is a judgment about compensation at the reference price, not a claim that the business lacks a runway. Working ten-year return is 3.87% under the primary cash convention and 9.20% with the current analytical operating multiple retained. Success under the latter convention reaches 13.60%. No probability or universal hurdle is assigned.

The case covers all ten required lenses with explicit limits. It distinguishes attributed management guidance, audited or filed facts, analytical assumptions and unresolved evidence. A bounded multi-period leadership history and a constructive counterthesis are included. User capital allocation and any action on an existing holding remain outside scope.

## Material corrections from review

| Finding | Correction or treatment | Effect |
|---|---|---|
| Dividing total paid-up capital by par incorrectly implied extra outstanding shares | Annual share note includes forfeited capital. Exact September issued count reconciles. v2 removes the erroneous higher-share discrepancy sensitivity | No change to core denominator or core returns. The distinct unresolved option-disclosure conflict remains bounded |
| Excluding other financial liabilities from future NWC finance does not settle inherited claims | v2 adds an extra ₹90.92 crore year-one hedge payment stress using the full dated March proxy, without offsets | Working ten-year return 3.84%. It is not an estimate of the September hedge obligation |
| First-year ₹400 crore capex could be confused with unspent FY27 guidance | Explicitly labeled a synthetic annual program floor. Reviewer isolates lower first-floor timing | Working ten-year return up to 3.89% in the isolated review bound |
| Primary terminal cash convention could conceal valuation compression | Both primary and retained-entry operating multiple shown on the first screen, with separate definitions | Decision depends far more on operating delivery and continuation pricing than the small accounting bounds |

The reviewer independently rebuilt the equations using Decimal arithmetic, without importing or executing author code. Both exact versions were captured before review. Corrected v2 matched across 4,785 numeric comparisons, with maximum absolute difference of 1e−11, covering 111 annual rows. Four additional reviewer bounds contain 40 rows per review version. These counts establish numerical agreement, not predictive validity. The separate [independent review](../reviews/ajanta/README.md) records its methods and custody.

## Exact author numerical executions

| Execution | Version | Mode | Annual rows processed | Purpose |
|---|---|---|---:|---|
| 1 | v1 | Write | 30 core + 81 sensitivity | Initial funded model |
| 2 | v2 | Write | 30 core + 81 sensitivity | Forfeited-capital correction and inherited-hedge stress, core unchanged |
| 3 | v2 | Verify | 30 core + 81 sensitivity | Exact byte reproduction with CPython 3.12.14, no numerical changes |

There are **three author numerical executions, two executed versions and zero independent market trials**. All 333 processed rows are dependent calculations. Each execution calls the same three core and nine sensitivity specifications. v2 substitutes one sensitivity. It does not create new empirical observations. Read-only displays, source acquisition, hashing, document generation and custody copying are not model executions.

[execution-log.json](execution-log.json) records commands, reference runtime, timestamps or explicitly identified result-file time proxies, hashes and version changes. The first run's separate wall-clock start and stdout were not preserved, so no exact timestamp is fabricated. Exact v1 code, inputs, outputs and ledger are in [executed-versions/v1](executed-versions/v1/preservation.json). Corrected v2 is preserved in [executed-versions/v2](executed-versions/v2/preservation.json), including deterministic verification stdout.

Replay from this directory:

```bash
/workspace/scratch/1e14f1e75cd7/work/india-20261210/runtime/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12 calculate.py --verify
```

The final metadata script completed the numerical reproduction and wrote its receipt, then a navigation check found this author-review document was not yet created. That was a document-completion issue, not a numerical failure. The missing document was subsequently written and local links checked without rerunning the numerical model.

## Remaining limits that matter

September balances are proxies for the December entry. The September liability breakup and exact capital-advance/creditor roll-forward remain unavailable. Annual models cannot prove intra-year liquidity. Regional profit and customer cohort economics are not disclosed. The opening option allowance is conservative, not a verified fully diluted award register. The tax proceeding remains unresolved, and remediation of specific audit-trail exceptions has not been independently established. Global Fund qualification supports quality eligibility, not commercial preference or orders.

No trade, broker action, portfolio policy change, frozen-protocol edit or external communication was performed. This agent did not commit or publish. The parent owns integration, decision-journal updates and repository publication.
