# Technology lane: deeper future-business underwriting

Research date: **30 November 2026**. Completed-session prices: **27 November 2026 official NSE EQ close**. This packet deepens Netweb, explores Prudent Corporate and Affle, and keeps E2E as a bounded serious alternative.

## Read first

- [Netweb full case](netweb_deep_case.md): future business, exceptional-order bridge, cash and dilution, ten-lens coverage, price-sensitive decision and disconfirming evidence.
- [Fresh discoveries and E2E](fresh_discovery_comparison.md): distinct value-creation mechanisms and the evidence needed for promotion.
- [Calculated scenario table](netweb_scenario_table.md): concise five- and ten-year outcomes.

## Reproduce the discretionary model

Run `python calculate_netweb.py` from this directory or pass its absolute path from elsewhere. Only the Python standard library is required.

| File | Purpose |
|---|---|
| `netweb_assumptions.json` | Fully stated source facts, analyst assumptions, funding rules and time conventions |
| `calculate_netweb.py` | Annual operating and financing model, reverse valuation, source-base and capex sensitivities |
| `netweb_scenario_results.json` | Complete numerical artifact, including annual bridges, pricing, no-compression and reverse sensitivities |
| `netweb_annual_cash_bridge.csv` | Thirty annual scenario rows with actual modeled financing and share changes |
| `netweb_scenario_table.md` | Generated compact comparison |
| `sources.json` | Exact primary URLs, document roles, retained-byte custody and evidence gaps |
| `sources/` | Retained source documents and separately derived extraction/visual-check files |

Numerical outputs are **discretionary scenarios with zero independent validation evidence**. Source facts, issuer claims, derived arithmetic and analyst assumptions must not be conflated. No fitted probabilities, live trades, capital allocation, schedules or remote writes were performed in this lane.

## Material conventions

All modeled money is INR crore and shares are crore shares. Per-share values are INR. Annual periods begin from the November reference, with FY27 business scale and the September balance sheet as starting anchors. No dividends are modeled. Terminal EV capitalizes operating NOPAT, then adds cash only above the 3% operating reserve and subtracts debt. Restricted cash and working capital are not added again. Cash earns no modeled interest.

Unused QIP business-purpose cash funds growth once. Funding deficits first use modeled debt capacity and then trigger fee-adjusted equity issuance at the stated scenario price. An automatic fixed dilution haircut is not used. Lease replacement assets are included in all-in cash capex, and R&D/software staff are expensed in margins. Capex is separately stressed at 2% and 3% of revenue.

The ordinary-revenue base is explicitly uncertain. The sovereign order is not annualized. A finite residual is modeled separately and varied, while the full future growth case must come from new ordinary business. Software potential appears through success-case operating growth and margin, with no added ARR premium.

## Source custody

The source register contains 32 research documents. **31 original files totaling 55,409,363 bytes were retained and hashed**. The Vertiv page was retrieved through the web parser, but direct byte retrieval returned HTTP 403. No original byte custody is claimed for that page. Extracted text, rendered verification images, failed downloads and issuer lookup pages are excluded from this count. The root's official market archive lives in the sibling market directory and is not double-counted here.

The source count is a custody count, not a count of independent confirmations. Several items are issuer disclosures concerning the same business and period.
