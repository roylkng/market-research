# Deeper specialist research, 30 November 2026

This is a dated continuation of the prior specialist discovery work. It makes a price-sensitive judgment on Garware and Neuland and adds one bounded Rainbow challenger. It does not change frozen forecasts, experimental hypotheses, live allocations or portfolio authority.

## Findings

| Company | Research disposition | Why the judgment differs |
|---|---|---|
| Garware | BUY_CANDIDATE_FOR_POLICY_REVIEW | A future architectural/PPF business and funded integration can justify further review at ₹7,580. Conservative underwriting returns about 8.9%/8.3%, working 15.7%/12.7%, both unweighted. Governance is mixed, not certified clean. |
| Neuland | WAIT_FOR_PRICE_OR_EVIDENCE | Existing commercial CMS and peptides have substantial promise, but the current price requires a stronger growth/margin path than the conservative underwriting comparison. That comparison yields1.2%/5.4% while the working case yields11.7%/12.8%. Funding downside includes dilution. |
| Rainbow | Bounded challenger only | Cohort economics provide a useful different mechanism. Lease, doctor, capex, treasury-share and minority economics need a complete bridge before promotion. |

The research dispositions are not return rankings or instructions to buy. Garware's conservative equity return has only a thin premium over the government-yield alternative. Neuland's WAIT is not a general objection to high valuation, growth spending or current negative FCF. The difference is what can be underwritten at the offered prices.

## Files and reproduction

- `GARWARE_2026-11-30.md` and `NEULAND_2026-11-30.md`: full decisions, future mechanisms, management records and ten-lens coverage.
- `RAINBOW_BOUNDED_2026-11-30.md`: one fresh challenger with bounded scope.
- `sources.json`: source metadata, original-byte custody, observations and claim register.
- `scenario_assumptions.json`: all discretionary financial assumptions and funding conventions.
- `calculate_scenarios.py`: deterministic annual cash/funding model, reverse valuation and sensitivities.
- `scenario_results.json`: current numerical output, intentionally named for consistent RTA accounting.
- `scenario_cashflows.csv`: all annual line items and financing.
- `scenario_tables.md`: readable comparison.
- `model_review.md`: accounting checks, correction log and limits.
- `originals/`: retained original issuer/exchange/competitor files. Extracted text files are search aids, not replacement originals.
- `review_history/`: superseded preliminary numerical output and its initial input generator. These are retained to make the operating-reserve correction visible and must not be used as current valuations.

Run `python calculate_scenarios.py` from this directory. Only `scenario_assumptions.json` is the current input contract. The archived input-generation script is not the reproduction entry point. All current and archived numerical outputs should be included in the integrating root's accounting. These scenarios are discretionary calculations, not independent validation outcomes.

Price custody is in the shared parent `market/official_prices_20261127.json` and original NSE ZIP. The common reference is `ClsPric` for the EQ series, not `LastPric`. Financial source periods end September 2026. Generic investment years1–10 are not dated fiscal-year forecasts. No probabilities, objective management scores or permanent fixed entry rules are asserted.
