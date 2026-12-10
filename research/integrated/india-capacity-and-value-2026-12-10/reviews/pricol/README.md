# Independent review of Pricol v4

**Conclusion: PASS_WITH_EXPLICIT_ECONOMIC_LIMITS.** The annual financing, ownership and shareholder-return arithmetic reproduces. The successful paths remain conditional business plans, not evidence of committed financing or of commercial feasibility after slower technology investment.

## Reconstructed results

The reviewer rebuilt all eight capital policies from the frozen inputs without importing or executing the author calculator. Scheduled investment was reconstructed by integrating the original annual spend intervals. Revenue and margin progress used a separate interpolation. Debt draws were solved algebraically, and shareholder IRRs were solved in discount-factor space.

| Final v4 path | Gross primary equity | Gross new debt draws over ten years | Five-year IRR | Ten-year IRR |
|---|---:|---:|---:|---:|
| Accelerated working | ₹575.93cr | ₹1,113.36cr | 17.73% | 13.80% |
| Slower Autotech eight-year and retained six-year programs, no primary equity | ₹0 | ₹720.02cr | 12.24% | 11.73% |
| Flat revenue, retained program paid, primary reserve bridge | ₹6.99cr | ₹359.45cr | 2.80% | 2.97% |

These are the author's central exit assumptions, including 0.5% entry and exit costs and excluding investor personal tax. Gross debt draws are cumulative flows and must not be confused with peak debt or year-end debt. The slower path peaks at ₹511.54cr Autotech debt and ₹413.82cr retained debt. Both pools repay their modeled debt by year ten.

The reconstruction checked 98 annual entity rows and all four exit-multiple conventions at five and ten years. The maximum annual numerical difference was `1.4210854715202004e-13`, and the maximum IRR difference was `1.6653345369377348e-16`. These are floating-point differences. The all-cash terminal diagnostic also reproduced.

## Material economic limits

1. **Borrowing remains essential.** The slower plan removes primary equity under the assumed borrowing caps. It does not remove external funding. The version with neither new borrowing nor equity fails in year one with ₹122.34cr of negative combined cash and a further ₹113.30cr required by the model's cash reserve. The ₹800cr and ₹500cr gross debt caps are assumptions, not demonstrated lender commitments.

2. **Slower growth pays a real price.** The initial ₹1,100cr Autotech technology and ₹450cr retained capacity envelopes are preserved. The corresponding revenue and margin progress is delayed. Maintenance, leases, overhead, working capital, tax and calendar-year technology refresh continue. Customer acceptance of the longer technology timetable remains unverified.

3. **Positive cash can breach the reserve rule.** The flat retained case has ₹32.75cr cash when it misses the 2% reserve by ₹6.85cr. It is not negative cash or an issuer default. The hypothetical ₹6.99cr gross equity bridge, after a 2% fee, resolves that specific modeled gap and leaves 99.68% legacy ownership. The resulting roughly 3% central return shows that financing the gap does not fix weak growth. The flat case also assumes the Autotech expansion can be cancelled without an additional payment.

4. **The split is hypothetical.** Debt, cash and working capital allocations precede a completed legal separation. The model assumes no rescue transfers between the two pools. Hypothetical issue prices affect dilution and are not public funding offers.

5. **Terminal valuation drives the result.** Lower multiples reduce the slower path to 5.15% over five years and 8.48% over ten years. The current blended enterprise-value ratio deducts all opening cash, while the primary future exit credits only surplus cash above the operating reserve. The separately preserved all-cash diagnostic exposes this convention difference. Neither convention supplies an independent valuation forecast.

6. **Seller proceeds are excluded.** The ₹1,663.07cr maximum promoter sale consideration is descriptive transaction data. It never enters issuer cash, debt capacity or share issuance in either calculation.

## Revision and source checks

The v1 error delayed continuing technology refresh until the stretched initial program ended. The preserved v2 correction restores calendar-year refresh from year five. For the eight-year Autotech path, the v1 omissions were ₹21.3325cr, ₹22.54cr, ₹23.6675cr and ₹24.795cr in years five through eight. Each equals 0.5% of the corresponding calendar-year revenue. The final model retains that correction.

The reviewer checked 26 pinned author files and all nine originals listed by the author source manifest. The actual author policy counts are **6, 6, 7 and 8** for v1 through v4. The static six-policy prose in the v3 and v4 receipts remains preserved, with the limitation explicitly reconciled in the execution inventory. Four author result-producing invocations are recorded.

The reviewer separately inspected the relevant original pages of the [13 November board outcome](https://pricol.com/wp-content/uploads/2026/11/Board-meeting-Outcome-%E2%80%93-13th-Nov-2026.pdf), the [1 October Pricol CRISIL rationale](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolLimited_October%2001_%202026_RR_406293.html), and the [1 October P3PL CRISIL rationale](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolPrecisionProductsPrivateLimited_October%2001_%202026_RR_405637.html). The board filing states that the company receives no consideration for the promoter sale. The ratings evidence existing facilities and rating assumptions, including the March-dated ₹58cr undrawn sanction at P3PL. It does not establish the model's post-separation borrowing caps. Hash verification of the remaining originals is a custody check, not a claim that every page was independently re-adjudicated.

## Reproduction and execution custody

`review-inputs.json` fixes the reviewed source values and author hashes. `review.py` supplies the independent reconstruction. `review-results.json` is the sole reviewer numerical result artifact, and `review-receipt.json` pins the code, inputs, result and empty stderr. Execution used CPython **3.12.14** and returned code zero. There was one reviewer result-producing invocation and no failed reviewer numerical attempt.

The author's temporary staging instructions were inspected. This review did not execute the author model, create duplicate author results, or edit the author lane. To reproduce the review, copy its code and inputs into the equivalent review path in a temporary repository layout with the pinned author files and originals, then execute with the pinned interpreter. The script refuses to overwrite an existing result or receipt. The review adds no independent market observation and no statistical selection test.

### Portable verification without bundled originals

The later `replay.py` adapter preserves `review.py`, the original result and the original receipt unchanged. It executes the frozen reviewer code after changing only the raw-source hash block and its reported source count. The adapter verifies the original reviewer hash before doing so. All numerical logic, author-file hashes and financial assertions remain unchanged.

Use `python3.12 replay.py --skip-originals --repo-root /path/to/repository --output /temporary/review.json` for source-free CI. The result must match the original result except that `original_sources_hash_checked` is zero. Use `--check-originals --originals-root /path/to/originals` instead to validate all nine sources and reproduce that count. Both modes require CPython 3.12.14. The output must not exist already. The adapter reads the frozen `review-inputs.json` beside itself and can use an explicitly supplied repository root, so it need not be staged at a particular absolute path.

Adding this adapter did not create another retained numerical result or revise the historical execution count. Later verification runs belong to the verifier's execution accounting.
