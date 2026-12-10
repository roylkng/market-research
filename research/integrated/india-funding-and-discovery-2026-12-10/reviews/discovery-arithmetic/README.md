# Independent discovery arithmetic

This directory preserves the independent reconstruction of the Sharda, Stylam and Shivalik discovery lane. It is separate from the author's two executed variants. Author calculators were not read or imported.

| Review attempt | Outcome | Preserved contents |
|---|---|---|
| [v001](v001/run-receipt.json) | Failed a strict source cash-flow identity before producing a complete model result | Inputs, code, failure result, traceback, zero-row annual ledger and hashed receipt |
| [v002](v002/run-receipt.json) | Passed after using reported CFO and disclosing the ₹1,000 source rounding boundary | Inputs, separate Decimal code, 18 reverse cases, 140 annual rows, 1,942 comparisons across both author variants, original-source hash checks, exact market rows and hashed receipt |

The v001 failure comes from the printed H1 FY26 Sharda comparative. Displayed pre-tax cash less tax differs by ₹0.0001 crore from printed consolidated CFO. v002 preserves printed CFO, matching the author's disclosed convention. It does not change an economic assumption or create a new investment scenario.

The completed execution used CPython 3.12.14 with Decimal precision 50. Both attempts reject overwriting an executed output directory. Reproduction should use a newly identified attempt directory if needed. The saved review is sufficient for the present scope and does not require another execution.

The [review report](../discovery-independent.md) covers source semantics and economic limits. [Final pins](final-review-pins.json) identify the reviewed narrative snapshot. [Derived Shivalik call text](source-inspection/shivalik-call-q2fy27.txt) and its [source receipt](source-inspection/receipt.json) preserve the separate transcript inspection. Text extraction is a derivative, not a replacement for original bytes.

No calibrated probabilities, realized returns, portfolio weights or independent investment validation units are asserted. Independent investment validation units are zero.
