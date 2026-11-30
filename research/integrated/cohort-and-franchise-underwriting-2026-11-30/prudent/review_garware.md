# Independent cross-review of the Garware supplement

Reviewer: Prudent case agent. Date: 30 November 2026. Scope: the new Garware supplement, retained supporting originals, and the price-only calculator. No Garware source or model file was edited by this reviewer.

## Conclusion

**No blocking source-scope error or price-calculation error found.** The supplement correctly confines DGTR's findings to historical domestic TPU-based PPF, distinguishes film extrusion from resin chemistry ownership, leaves the court outcome unmonetized, and preserves the environmental-control gate. The price-only calculation exactly reproduces the supplied results and retains the prior case's cash flows.

This review supports publishing the supplement as a scoped update. It does not independently validate the inherited investment scenarios or clear the unresolved environmental issue. In particular, it should not be described as a full new underwriting of consolidated margins following the DGTR evidence.

## Findings checked against primary material

| Area | Review evidence | Finding |
|---|---|---|
| Investigation period | DGTR original, PDF4–5 and corresponding OCR | POI is 1 January to 31 December 2024. Injury comparisons include FY22, FY23 and FY24. It is not an H1 FY27 profit observation |
| Domestic versus group scope | DGTR PDF40, visually inspected | Export performance is explicitly segregated. Other products are excluded. The supplement preserves both distinctions |
| Loss evidence | DGTR PDF36 and54, with PDF36 visually inspected | Positive PBIT only in FY23 among the four periods is directly stated. Negative cash profits and returns in POI are supported. Redacted commercial values cannot establish a current numerical margin |
| Substitutability and sole producer | DGTR PDF53, visually inspected | Technically and commercially substitutable like article and sole Indian producer are both stated. The supplement correctly avoids treating sole domestic production as immunity from imports |
| Product exclusions | DGTR PDF53–55 | Standalone uncoated/base TPU film is outside the product scope. No architectural-film or blanket TPU-input tariff is implied |
| Court and tariff | Retained Indian Kanoon reproduction plus issuer November28 NSE filing | Government counsel's reported September9 decision not to impose duty, provisional assessment, no equities and January7 hearing are present. The secondary-host status is clearly disclosed. No award, recovery or new duty benefit enters the model |
| Film integration | Original September23 Lubrizol/Garware release | ₹118 crore platform, about25% for development, December2026 expectation and150–200bp projected consolidated EBITDA benefit are issuer statements. The release supports TPU film extrusion, not Garware ownership of resin synthesis IP, exclusivity or contracted offtake |
| Environmental scope | October22 issuer disclosure, Chikalthana certificate and August2025 MPCB action report | ₹25 lakh forfeiture, order October19 and receipt October21 are verified. Chikalthana consent runs through September2027. Naigaon expansion action entry100 shows September15,2025 issue and September2026 stated validity. Neither proves October2026 remediation closure |

The new material is economically relevant even though its scope is narrower than the full company. It disproves a simple inference that increasing demand and capacity automatically create domestic pricing power. It does not establish that current export or consolidated earnings are loss-making.

## Price-only model verification

I imported `reprice_garware.py` without running its file-writing entry point, called `calculate()` on `price_inputs.json`, and compared the resulting object with `price_results.json`. The objects match exactly under Python3.12.14.

I independently hashed the four earlier source artifacts in the retained prior staging case. All match the hashes declared in the new inputs:

- `scenario_assumptions.json`
- `scenario_cashflows.csv`
- `scenario_results.json`
- `calculate_scenarios.py`

I compared all ten dividend-per-share values for each of failure, working, success and underwriting_guardrail with the retained prior CSV. Every value matches exactly. The new calculation first reproduces the previously published IRR at ₹7,580 before changing the entry price to ₹7,553.50. Terminal share values and NOPAT multiples are retained. The generic five- and ten-year periods are not misleadingly lengthened by the calendar-date change.

| Scenario | Five-year IRR reproduced | Ten-year IRR reproduced |
|---|---:|---:|
| Failure | -13.1318% | -3.6313% |
| Lower underwriting | 9.0034% | 8.3365% |
| Working | 15.7591% | 12.7684% |
| Success | 26.8092% | 19.7179% |

The source hashes, exact cash-flow comparisons and recomputation support the price-only claim. They do not establish the economic adequacy of growth, margins, future capex or terminal multiples in the older scenario model.

## Remaining judgment and small presentation corrections

The unresolved investment question is the present domestic-versus-export contribution bridge after warranty, selling and application-centre costs. No automatic current earnings cut follows from a 2024 domestic-product finding, but no unchanged-margin validation follows from preserving an earlier model either. The supplement already makes this limitation clear and should retain it in the final cohort decision.

The environmental issue remains non-compensating. The issuer's statement that it remedied compliance does not substitute for closure evidence addressing the same plant and conditions. An older consent certificate cannot clear a later incident, and absence of a retrieved renewal does not prove unauthorized operation.

For consistency with the ten-lens framework, the final coverage table can use its standard labels. Replace “SUPPORT with limits” with “SUPPORTED”, retaining the limitation in the adjacent cell. Replace “ADVERSE observation, unresolved closure” with “ADVERSE_EVIDENCE”. Use “MIXED” for the stakeholder row and retain its specific unknowns in prose. These are label corrections, not changes to the substantive decision.

No other revision is required by this review. No trade authorization, policy change or assurance about future returns is implied.
