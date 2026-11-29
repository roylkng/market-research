# Addendum: preserve both published calculation runtimes

The first final-head CI run at `84539799e5303970aa1be800de80ed270206d816` caught an environment mismatch in the new exact forecast comparison. The ten supplement tests and both Node wrappers passed. The exact scorecard comparison then failed under Python 3.11.18. [Run 46259645647](https://github.com/roylkng/market-research/actions/runs/46259645647).

The published supplement scorecard exactly reproduces under the original local Python 3.12.14 environment. Repeating the unchanged scorer with a private left-to-right sum reproduced 13 float-only differences between the Python 3.11 and 3.12 algorithms. The largest difference was approximately 7.1e-15 crore. No identity, coverage, outcome, text or forecast assumption differed. [Observed local differences](runtime_difference.json).

This is the inverse of the older RTA summary's runtime requirement. Changing the whole workflow to Python 3.12 would break the old exact accounting summary. Changing forecast bytes or replacing exact checks with broad tolerances would alter the publication or weaken the new gate.

The correction keeps the existing suite, H021 audit, RTA validator and registry on Python 3.11. It installs Python 3.12.14 with `update-environment: false` and calls the returned `python-path` explicitly for the reviewed research calculations. The research block asserts its interpreter version. These are supported inputs and outputs in the [official setup-python v5 action definition](https://github.com/actions/setup-python/blob/v5/action.yml), retrieved during review. Node remains version 24.

No forecast, scorecard, model, accounting formula or acceptance tolerance changes. The earlier independent review describes the first local check. This dated addendum records what the native CI run subsequently discovered. The corrected workflow still requires fresh green CI before merge.
