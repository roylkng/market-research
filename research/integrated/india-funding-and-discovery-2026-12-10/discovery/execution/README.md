# Discovery execution record

Two separate author executions are preserved without overwriting inputs, code, outputs or receipts.

| Version | Purpose | Results | Annual ledger | Independence |
|---|---|---:|---:|---|
| v001 | Historical cash bridges, exact current market values, Sharda reverse cash requirements with full distribution and treasury challenges | 14 reverse cells | 110 rows | Author arithmetic, zero investment validation units |
| v002 | Preserves the same cash bridges and original cells, adds four half-distribution/half-retention challenges | 18 reverse cells | 140 rows | Author extension, zero investment validation units |

Each folder contains `inputs.json`, `calculate.py`, `results.json`, `annual-ledger.csv` and `run-receipt.json`. The receipt hashes inputs, code and both numerical outputs and records the actual execution timestamp and Python version. v002 does not make v001 disappear. No cell is an independent forecast validation.

The runtime used was the retained CPython 3.12.14 executable at `work/india-capacity-value/runtime/cpython-3.12.14-linux-x86_64-gnu/bin/python3.12`. From the repository root, a bounded author verification can run the appropriate `calculate.py --verify`. Verification recomputes in memory and compares exact output bytes. It does not overwrite executed files or claim independent review.

The cash figures are historical diagnostics, not a funded forward operating model. Reverse cases solve an unknown cash base at an illustrative return requirement. No random simulation, probability fit, allocation or return forecast was executed. The full distribution assumption in v001 is challenged explicitly in v002 because actual cash returned to owners need not equal all generated cash.

Retained-cash logic is consistent: generated owner cash already funds growth, the retained fraction earns zero additional interest, and accumulated retained cash enters terminal sale once. Terminal operating value uses full owner-cash generation rather than the distributed fraction. Existing treasury is a separate fixed nominal terminal credit. Exit cost is charged on terminal proceeds. Annual distributions are not also included in treasury. Lease cash is included in the required cash definition and no second lease-liability deduction is made.

The treasury and retained-cash terminal credits require that the same cash is not consumed to finance the assumed growth. This condition is unproven. Any later funded model must trace those uses and reduce sale cash accordingly.

The model also preserves the conditional Stylam cash classification challenge, labeled as an inference rather than a corrected issuer statement. There are no invented accounting zeros for unknown maintenance capex, growth commitments or pending acquisitions.
