# TCI funded capital-cycle case

**As of 29 November 2026, at the official 27 November NSE EQ close of ₹750.05.** The security is Transport Corporation of India, ISIN INE688A01022. This is a research case, with no trade, position size or assigned scenario probabilities.

## Decision and interpretation

`WAIT_FUNDED_RENEWAL_AND_PRICE`. The new ships create a real capacity ramp, but the case still needs a current vessel-by-vessel renewal and funding bridge. Base funded shareholder IRRs are −4.0% over five years and 2.0% over ten years. Favorable assumptions give 12.1% and 11.1%. These are conditional scenarios.

The low base outcome includes exit-valuation compression. Holding the same operating path and exiting at the current 12.31x reported P/E gives about 6.2% at either horizon under the whole-equity diagnostic. That diagnostic is approximate because reported earnings and the model's PAT proxy differ, including the treatment of noncore income and lease interest. The full note separates these issues.

## Files

| File | Purpose |
|---|---|
| [tci.md](tci.md) | Complete decision, ten lenses, financial and capital bridges, governance, scenarios and reopen triggers |
| [tci.json](tci.json) | Structured decision, coverage, 40 claims, source links and verification limits |
| [tci_inputs.json](tci_inputs.json) | Reported anchors, calculation scope and explicit scenario assumptions |
| [tci_model.py](tci_model.py) | Dependency-free funded cash, debt, dilution and valuation model |
| [tci_results.json](tci_results.json) | Annual paths, six horizon/scenario outcomes, entry values, sensitivities and P/E diagnostics |
| [tci_sources.json](tci_sources.json) | Original source URLs, actual capture times, hashes, page scope and failed captures |
| [tci_verify.py](tci_verify.py) | Reproduction, price/share identity, accounting-bridge and original-byte checks |
| [verification.json](verification.json) | Dated local verification receipt with artifact hashes |
| [reviews/model/](reviews/model/) | Separate independent arithmetic reconstruction and review, packaged by the integrating reviewer |
| [reviews/economics/](reviews/economics/) | Separate source and economic challenges, including corrected source observations |
| [reviews/accounting/](reviews/accounting/) | Research-attempt accounting, which adds no independent market or validation evidence |

The integrating packet also contains `merge620_receipt.json` and `source_custody.json`. These describe publication/repository state and evidence custody separately from investment economics.

## Reproduce

The companion file is **`investment-tci-sources-2026-11-29.zip`**. Its original sources are under `evidence/` and the complete case is under `research/`. Those paths are relative to the archive root. The `brief/` directory provides the visual brief. No historical scratch path is required.

From an extracted archive root:

```bash
python research/tci_model.py
python research/tci_verify.py --evidence evidence --output reproduction.json
```

From a repository checkout, supply the extracted evidence directory explicitly:

```bash
python research/integrated/capital-cycle-discovery-2026-11-29/tci_verify.py --evidence /path/to/extracted/evidence --output /path/to/new-verification.json
```

`tci_model.py` writes the result JSON deterministically. The verifier can check calculations without original files when `--evidence` is omitted, but it then explicitly reports that source hashes were not checked. Full custody verification requires the companion originals. No network or third-party package is needed for these calculations.

## Scope limits

The prior discovery screen is preserved. This case supersedes its TCI issued-share denominator with 75,280,697 after the 3 November ESOP allotment. It does not modify frozen hypotheses, authorize capital or establish an all-market cash allocation.

The largest unresolved inputs are current fleet renewal cost and timing, the statutory/presentation capex reconciliation, unreported cash since September, new-vessel route economics, tax recovery and audit-trail remediation. The replacement-cost matrix is an analyst sensitivity, not a set of verified secondhand or newbuild quotations. Verification establishes arithmetic and custody, not the truth of forecast assumptions.
