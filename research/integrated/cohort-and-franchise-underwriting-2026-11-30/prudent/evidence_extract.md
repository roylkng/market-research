# Prudent evidence and reconciliation extract

This analyst transcription ledger is separate from the retained originals. Source IDs match sources.json. PDF numbers refer to physical PDF pages, often containing two printed annual-report pages. Amounts convert lakhs to crore by dividing by 100.

## Reported consolidated financial facts

| Fact, ₹ crore | FY26 | H1 FY27 | H1 FY26 |
|---|---:|---:|---:|
| Revenue from operations | 1,317.3297 | 736.3606 | 633.5500 |
| Fees and commissions | 1,306.4727 | 729.3081 | 607.8255 |
| Operating interest | 8.3013 | 4.5052 | 4.1654 |
| Trading fair-value gains | 2.5557 | 2.5473 | 1.5557 |
| Other income | 23.2709 | 24.6301 | 18.4406 |
| Commission expense | 764.4538 | 401.2485 | 363.3739 |
| Employee expenses | 137.7551 | 84.8540 | 64.3975 |
| Finance expense | 4.7514 | 3.4328 | 1.4198 |
| Depreciation and amortization | 30.8255 | 16.7563 | 14.9375 |
| Other expenses | 104.8802 | 58.3980 | 46.3442 |
| Pretax profit | 297.9328 | 196.3007 | 141.5207 |
| Total tax | 75.8803 | 49.8475 | 36.2053 |
| Owner PAT | 222.0525 | 146.4532 | 105.3154 |
| NCI profit | zero | zero | zero |

Source S02 PDF13, visually checked. LTM owner PAT is 222.0525 + 146.4532 - 105.3154 = 263.1903. Other income is excluded from operating franchise valuation. FY26 has an unmodified audit opinion, H1 has limited review. The database audit-trail observation remains separately material.

## Cash and model normalization

S02 PDF15, visually checked, reports CFO 127.4799, capex 7.2557, lease principal 5.1877, lease interest 1.5963 and dividends 14.4923, all ₹ crore. Cash after capex and full lease before dividends is 113.4402. Net cash increase 7.5924 reconciles opening 13.0819 to closing 20.6743.

H1 stock compensation is 3.3635. Annualized cash opex is `2 × [(84.8540 - 3.3635) + 58.3980 + 5.1877 + 1.5963] = 293.3450 crore`. The model then funds future cash incentives 6.7270, growing annually. Known options dilute explicitly and bring exercise cash. Future awards beyond known grants are represented by cash compensation.

Rounded H1 product revenue, S03 PDF55, is MF 614.2, insurance 82.4, broking 10.8 and other fees 21.9. Annualized model MF 1228.4, insurance 164.8, other fees 43.8 and residual 35.7212 sum to exactly 1472.7212. The residual includes broking, operating interest, trading gains and rounding. It is an analytical residual, not a separate reported segment.

## September balance and restricted-cash mapping

S02 PDF14, visually checked, ₹ crore: cash 20.6743, other bank 84.3379, trading securities 25.9284, trade receivables 184.6146, loans 22.6066, investments 699.9055, other financial assets 35.4807, PPE 34.3056, CWIP 3.4601, ROU assets 37.8523, intangibles 187.1626 and other nonfinancial assets 7.4906. Liabilities include trade payables 201.0676, leases 40.0862, other financial liabilities 48.6956, current tax 1.8142, deferred tax 14.4180, provisions 8.6510 and other nonfinancial liabilities 15.0168. Owner equity is 1017.1392. There is no ordinary borrowing or NCI line.

S01 PDF122 reports March stock-exchange-lien deposits 82.1475, PFRDA 0.20, IRDAI 0.10, investment-adviser administrator 0.01, research-analyst administrator 0.10, margin deposits 0.41 and free fixed deposits 4.95. September components are not supplied. The model excludes all 84.3379 of September other-bank balances from distributable cash.

S01 PDF129 reports March client payables 86.4442 and exchange payables 7.7503, total 94.1945. Additional unmatched reserve 94.1945 - 84.3379 = 9.8566 uses mixed-date figures. This is explicitly a conservative proxy, not an exact September reconciliation.

Opening model NWC 145.58 equals `184.6146 + 25.9284 + 22.6066 + 35.4807 + 7.4906 - 201.0676 - 15.0168 - 8.6510 + 94.1945`. It adds back the client/exchange-payable proxy so client balances do not fund owners. It excludes other financial liabilities rather than treating earnout or employee accruals as free funding. Future NWC scales with revenue without release below the opening floor. This is not an audited subtotal.

## Acquisition and accounting estimates

S01 PDF146, note48, visually checked: Indus transferred effective 1 October 2025. Contractual consideration 123.75, initially paid 87.25, conditional remaining 36.50 payable after three years. Customer folios were externally valued at 104.903 using the multi-period excess earnings method and amortized over 15 years. S01 PDF130 reports discounted variable consideration 21.4037 at March. The model pays the full 36.5 in generic Year2, without deducting the discounted liability again at exit.

S01 PDF128–129, note13, visually checked: existing customer-folio useful lives were extended from 10 to 15 years prospectively from 1 October 2025. FY26 amortization was 3.3948 lower than under the previous estimate. Management cites retention and revenue sustainability. Public cohort information does not independently establish 15-year economic durability. This is not a determination that the accounting estimate is wrong.

S06 May call: management says about 2060 crore of Indus AUM transferred and reached about 2250 crore by May, with all staff retained. No separate realized acquisition cash-profit series establishes payback. These remain issuer claims.

## Shares, options and proceeds

S08 and S09 establish shares `41406680 + 1190 = 41407870`. Exchange distinctive numbers run from 41406681 to 41407870. October proceeds `1190 × 2632 / 1e7 = 0.313208 crore`. The issuer annexure's 1650000 row conflicts with its main text, postcapital and independent listing approvals, and does not control the share count.

S01 note47 and S11 show Grant1 of 130945 less 1775 forfeitures, leaving 129170 at March. Subtract 1190 already issued to obtain 127980 before later lapses. S10 grants another 130845 at ₹3211. Maximum known unissued options are 258825, maximum resulting shares 41666695 and maximum future exercise proceeds 75.6986655 crore. Scheme capacity 1650000 is separate.

Model exercise is conditional on an illustrative per-share value above strike. The new grant is allocated over four vesting years in roughly equal tranches, not an observed exercise forecast. Later unreported lapses could reduce the ceiling.

## Rule status and controls

S14: SEBI MF Regulations 2026 took effect 1 April. The issuer's July call, S05, supplies its actual gross-yield change from 91.2 to 88.4bp and one-time margin reset. The regulation itself does not establish Prudent's future profit margin.

S15 PDF48–49 proposes health renewal commission of 5% for entities versus 10% for agents, with POSP payment from entity remuneration. The table was visually checked. S16, 23 November order, creates a committee to review consultation responses, with a report requested by 31 December. Proposed caps are not final effective caps.

S17 ChapterVI: PRIM client minimum ₹25 lakh, separate net worth ₹2 crore and 10% of minimum net worth in unencumbered liquid assets. Instruments are direct MF plans including specified categories. Rules become effective 1 April 2027. New service fees cannot automatically stack with existing regular-plan trails on the same assets.

S01 PDF113 and147: database-level audit trail was not enabled for one system, limiting assurance over direct data changes. The company identifies internally developed MF/insurance software and states it has transaction-level safeguards. This is adverse control evidence requiring remediation review, not a fraud finding. S12 PDF3 has a NIL secretarial-compliance deviation table with different scope.

S13 alleges ₹3.7161875 crore tax plus interest and potential penalty, not a final adjudication. S01 separately reports contingent income-tax demands ₹5.3947 crore and GST demands ₹0.9155 crore. The model's ₹10 crore buffer is an assumption, not a legal cap.

## Interpretation contract

No automatic regulatory windfall, free acquisition AUM, unfunded brokerage capital, client-AUM asset value, invented longitudinal cohort or probability-weighted return is included. Facts, issuer claims, analytical proxies and scenarios have different evidential status. Passing cash identities proves numerical consistency only.
