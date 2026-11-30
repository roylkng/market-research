# Independent review of the industrial scenario packet

**Review date: 30 November 2026. Reviewer: technology-lane agent.** Scope is the declared TD Power and Elecon scenarios, their funding and ownership arithmetic, material source classifications, and consistency of the business mechanisms. This is a second-agent implementation and reasoning review. It supplies **zero independent investment-validation units**.

## Reviewed versions

| File in `../industrial/` | SHA-256 of reviewed bytes |
|---|---|
| `calculate_scenarios.py` | `0edbf3dcf98248fc805bbf850e794cbb4ad484b37767abecd45b41bad0d7d758` |
| `assumptions.json` | `e89fc722e62403ad5eb3175fecb3477153155c14e4294188a367f79855f9da9e` |
| `scenario_results.json` | `275e4ab81d7050c5a1d279c53d156aafeba6de9f0d32abe7d54d3629b7742584` |
| `industrial_deepening_20261130.md` | `40176829cc2f147febce40a25f6db3e0780f21bd1a7c820f1a670c144ae2ecf1` |
| `sources.json` | `556cf510390fc4e77f18185292d05e394724969018e584769ecba6756c7630e2` |

Later changes require reviewing the changed portions. Hashes identify these versions. A matching hash does not establish economic truth or validate a malformed PDF.

## Material findings and resolution

### 1. Actual opening working capital versus a forward sales anchor

**Found and corrected.** The original code initialized working capital from a forward revenue anchor while starting cash came from the September balance sheet plus later known actions. That implicitly treated part of future working capital as already financed.

TD Power initially used ₹737.5cr, equal to 25% of the ₹2,950cr forward revenue anchor. September consolidated operating items instead support a broad NWC proxy of **₹622.228cr**. The final assumptions itemize inventory, receivables, other current operating/financial items, payables and other liabilities. The revised code charges the entire movement from that actual balance to the first year's target to cash.

Elecon initially used ₹702cr, equal to 27% of ₹2,600cr. The corrected itemized September proxy is **₹539.20cr**, excluding cash, investments, taxes, debt, leases and provisions. The result is a real first-year funding need, not prefunded forward assets.

### 2. Elecon source labels need cross-mapping

**Resolved with two primary sources.** The exchange XBRL labels the ₹112.87cr current item as current tax assets, while leaving other-current assets blank. The valid issuer H1 presentation explicitly places approximately **₹113cr in other current assets**, with a separate approximately ₹16cr noncurrent income-tax asset. The presentation also separates approximately ₹87cr current lease liabilities from ₹104cr other financial liabilities. The exact XBRL amounts, reconciled to these presentation classifications, support the revised bridge. This cross-source mapping is now disclosed rather than silently relabeling a field.

### 3. Paying twice for capacity when sales recover

**Found and corrected.** Growth capex previously depended on revenue growth from the immediately preceding year. A decline followed by recovery could therefore pay again for owned capacity that remained available, despite maintenance capex already being funded. The final calculator tracks the previously paid capacity peak. Recovery below that peak does not trigger duplicate growth capex. Initial Siemens project capacity is still separately recognized, preventing an additional charge for the same initial plant.

### 4. Future acquisitions versus organic expansion

**Clarified.** Elecon's success narrative referred to expansion without assuming acquisitions away, but the cash model did not have an acquisition-consideration row. The final case explicitly assumes organic expansion through the existing network. A later acquisition requires its own funded sources-and-uses update. Growth capital expenditure is no longer implicitly presented as payment for an unmodeled acquisition premium.

### 5. Source-byte custody and malformed documents

**Handled.** The original Elecon H1 PDF response failed local PDF parsing. It is quarantined as an unusable response, with `original_bytes_retained=false` and `usable_as_complete_primary_document=false`. The case uses the exchange XBRL and valid issuer presentation for the relevant figures. The review does not count a file hash as proof of a valid complete source document.

## Checks performed on the final versions

- Independently re-ran the scenario functions without overwriting the industrial agent's files, reproducing all **60 annual rows** and **12 base terminal comparisons**.
- Reconstructed each company's opening NWC from the itemized inputs and checked the source classifications described above.
- Reconciled each year's cash, borrowing, debt repayment, distribution and working-capital movement. Maximum absolute identity difference was approximately **9.1 × 10⁻¹³ crore**, attributable to floating-point arithmetic.
- Confirmed that terminal equity adds only cash above the operating reserve, then subtracts financial borrowing. Cash interest is absent from capitalized operating earnings.
- Confirmed that dividends are separate timed shareholder cash flows, and that the final year includes both its dividend and exit value. Direct NPV recomputation at reported IRR is within the stated numerical tolerance.
- Checked that reverse-entry values reproduce the selected 8%, 10% and 12% returns. These are sensitivity preferences, not an imposed investment hurdle.
- Reviewed the Elecon cash lease/finance convention. Recurring lease costs reduce modeled operating earnings and cash, while lease debt is not subtracted a second time. Owned capex and owned depreciation remain separately funded.
- Recomputed the modest debt use that follows the corrected starting NWC. TD working peaks around **₹92.08cr** and success around **₹323.75cr**. No main scenario crosses the calculator's two-times-EBITDA funding-warning threshold. Elecon's declared paths remain internally funded.
- Checked that the Siemens contract is a customer-design build-to-print framework with individual orders, rather than an unconditional ten-year revenue guarantee or an ownership transfer of Siemens designs.
- Independently located the FY26 Benzlers/Radicon revenue and EBITDA figures used to revise the international margin. Also noted that Elecon Middle East revenue and EBITDA declined in FY26. These are counterevidence against treating modeled international margins as already achieved subsidiary economics.

## Reproduced final working-case values

| Company | Five-year annual return | Ten-year annual return | Entry at 10% return, five years | Entry at 10% return, ten years |
|---|---:|---:|---:|---:|
| TD Power | 6.4426% | 8.3074% | ₹524.54 | ₹530.17 |
| Elecon | 7.7017% | 8.2610% | ₹397.30 | ₹377.77 |

These values depend on the explicitly stated growth, margin, capital and terminal-multiple assumptions. The audit does not validate those assumptions through future outcomes.

## Remaining limits

No material arithmetic or financing-identity blocker remains for the reviewed paths. The model is annual, so intrayear acceptance timing and peak liquidity are not resolved. Borrowing beyond the declared scenarios is flagged rather than supported by verified facilities. A later stressed case that reaches the warning threshold would need a real financing or dilution treatment before being called funded.

The opening NWC amounts are broad proxies. Some other-financial items may be nonoperating. Their classification is transparent, and the first-year transition is now funded. The international manufacturing/channel partition is an analyst construct that cannot be equated with subsidiary accounts. A 18% working international margin is still a constructive assumption in light of FY26 foreign performance.

The numerical reproduction is not new information about customers, future cash realization or valuation persistence. The industrial notes correctly keep those economic unknowns visible.
