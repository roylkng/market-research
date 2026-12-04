# Numerical revision custody

Research date: 4 December 2026. Current author model version: **1.2**.

Each directory below contains the exact bytes of a materially executed numerical draft, captured before the stated change. Inputs, calculator, structured results and annual CSV are retained together. Every archive has its own byte hashes in `archive-receipt.json`. These are executed drafts, not reconstructed history.

| Archive | Reason for preserving and changing it | Effect |
|---|---|---|
| `drafts/v1-before-reverse-bracket-fix/` | The first reverse-growth solver required the upper search endpoint to remain funded. It could return null despite a funded lower growth rate meeting the hurdle. | Solver changed to find the funded portion of the search domain before bisection. The core operating paths did not change in that step. |
| `drafts/v2-before-strategic-capex-floor/` | A reread identified management's plan for approximately CHF 230m annual PPE investment. The earlier formula did not reliably fund that strategic programme. | Added a gross cash capex floor through 2029 as an explicit timing and cash-conversion assumption, without double counting maintenance and growth capex. Residual debt maturity was also changed from an early-2027 assumption to a synthetic 2030 proxy, based on the disclosed committed facility expiry. Neither the residual debt's identity nor its current maturity became verified. |
| `drafts/v3-before-maturity-risk-disclosure/` | The latest draft included the early residual-maturity sensitivity only for the working case. Independent challenge correctly identified that the adverse case could fail despite the three core paths funding under the proxy. | Added exact 2027 acceleration results for all three scenarios and an explicit OPEN funding gate. The adverse required-reserve gap is CHF 68.1729186m and its accelerated-case IRRs are null. Core annual CSV bytes and core return values are unchanged from this archived draft. |

The 2030 proxy is not an assertion that all residual debt is a revolving-facility drawing. Nor is the change accepted as proof of funding. The annual report describes a CHF 500m facility, undrawn at December 2025, extended to November 2030. Current available capacity and relevant covenant headroom remain unknown. The disclosed H1 2026 debt classification is a useful cross-check but does not replace a post-October maturity bridge.

Current outputs use Python **3.12.14**. No probabilities, portfolio weights, broker-specific costs or live capital instructions were introduced. A technically reproducible model remains conditional on its sources, synthetic opening balance and analytical economics.

To reproduce a preserved draft without overwriting its original output, run its own `calculate.py` with `--inputs` pointing to that draft's `inputs.json` and `--output-dir` pointing to a separate verification directory. The original calculator basename and both original output basenames have been retained.
