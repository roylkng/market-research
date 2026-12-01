# Independent review: RateGain growth and margin challenge

Reviewed 2 December 2026 IST by the discovery researcher, independently of the calculator author. **No material arithmetic or source-interpretation blocker found within the stated scope.** This review covers the new dependent sensitivity, inherited funding mechanics and selected primary evidence. It does not constitute fresh full-company clearance, forecast validation or a buy instruction. The reviewer changed no model, inputs, outputs or prior decision record.

## Economic and arithmetic checks

The calculator was replayed under Python 3.12.14 into a separate scratch directory. Both `results.json` and `annual.csv` matched exactly. The imported model, inputs, prior results and current-price refresh matched their pinned SHA256 hashes. The unchanged 23% margin and 12% growth path preserves all ten original annual cash rows except an unused hypothetical rescue issue price that moves with the reference quote.

Independent reconstruction from the serialized rows confirmed revenue, incremental working capital, maintenance/growth capex proxy, leases, cash conservation, debt retirement, reserve growth and share dilution. All sixteen grid paths fund their modeled obligations without rescue equity. The cases pay the inherited ₹733.25cr opening debt and ₹275.5cr finite employee-claim assumption. That claim is based on the original full award pots, not a newly established unpaid balance. Actual vesting, forfeitures, amounts already paid and classification remain inherited company-model limitations.

The terminal calculation subtracts required operating cash from accumulated cash before adding excess cash to enterprise value. Its normalized owner cash also pays incremental working capital and operating-reserve growth. It does not double-count interim distributions, because cash is retained. Ordinary employee equity compensation is represented by an annual cash addback and 0.5% dilution, while terminal normalized owner cash treats ordinary compensation as an economic cost. Future tax, renewal spending and dilution remain assumptions rather than verified contract amounts.

Each published return was reconstructed from terminal per-share equity, 0.5% entry and exit costs, and the corresponding five- or ten-year horizon. The inherited working path gives **12.0585% over five years and 11.9314% over ten** at ₹654.65. The ten-year result is slightly below an exact 12% preference. At 20% margin and 12% near-term growth, the corresponding results are **7.9999% and 10.0361%**. At 20% margin and 15% growth, they are **9.3612% and 11.1594%**.

The twelve reverse solutions meet their stated numerical targets. They solve only model years two through five, with year one fixed at ₹3,100cr and years six through ten fixed at 8%. The 20% margin, 12% preference solution therefore requires approximately **21.00% near-term growth for the five-year horizon**, or **17.27% for the ten-year horizon**. The latter is not a ten-year revenue CAGR. The ₹93cr pretax and ₹68.82cr after-tax spending illustrations follow from the three-point margin change at the inherited first-year revenue and tax rate. They are not identified actual spending or a causal estimate of growth produced by that spending.

## Selected primary evidence

The [November 5 call](https://ir.rategain.com/media/v2vb1qmx/rg_transcript-q2-fy26-27.pdf) supports the lower-performing property churn issue, the integrated booking-stack response and management's willingness to reinvest while earning above 20% margins. It also maintains the current FY27 22.5% to 23.5% adjusted-margin range. The note correctly uses a sustained 20% margin as a sensitivity, rather than relabeling it new formal guidance.

The [quarterly presentation](https://investors.rategain.com/media/i3eh1aiv/rategain_05112026171837_rg_investorpresentation051126.pdf) explicitly restricts the published retention measures to DaaS and Distribution. They cannot establish acquired MarTech property retention. The independent review read the original footnote and the relevant original call passages, with actual PDF hashes reverified.

The [Novotel customer case](https://www.sojern.com/customer-success-stories/novotel-milano-linate), [DISQO study](https://www.sojern.com/customer-success-stories/disqo-global-airline), and [MiQ / Trade Desk case](https://www.thetradedesk.com/resources/how-conversion-lift-revealed-a-7-2-incremental-lift-for-an-airlines-loyalty-program) were opened independently. Their original captured HTML hashes were checked. The distinctions in the note hold. A provider's attributed incremental bookings are not controlled customer profit evidence. Matched survey brand lift is not randomized booking lift. A competing provider's control-group method supplies a competitive benchmark without establishing Sojern margins or representative customer outcomes. No case-study booking figure was imported into company revenue.

The [December 1 appointment notice](https://nsearchives.nseindia.in/corporate/RATEGAIN_01122026220621_RG_BM_011226.pdf) was read from the retained original and its hash checked. It appoints a Chief Transformation Officer and Senior Management Personnel. It does not appoint a director or establish an integration benefit. The price/event timing is disclosed and no new financing saving is credited.

## Boundaries that remain material

The 18x exit multiple and retained cash valuation continue to matter. Operating productivity can fail even if the arithmetic conserves cash. High future cash may face restrictions or be spent poorly, and an acquisition could alter the economic perimeter. The analysis does not establish that the same growth can be achieved at every margin or that higher commercial spending necessarily improves retention. Customer adoption accompanied by collected contribution is the next decision-changing evidence.

The dependent grid adds no independent market trials or probability calibration. Review of its deterministic arithmetic does not validate the source model's forecasts, claim balances, management conduct or eventual returns. The disposition should remain conditional and specific to the investor's return preference.

## Reviewed artifact hashes

| Artifact | SHA256 |
|---|---|
| `calculate.py` | `4c1407b78554ed44c14b76b98b01e6fbfebae067fb882d981bad19054726a52f` |
| `inputs.json` | `3b0d78b144ab0046018064f625e76628a89ec435a29d4b6b78b3733b35023789` |
| `results.json` | `cf487cd18df7ca13f3c29221f4ed49df4f58889e19524e3b4d318c124c358c49` |
| `annual.csv` | `258a0c05334800e582a517e841305b6c528d162ef060d3b3af85a591c96d9e5e` |
| `README.md` | `d07d990b8243faa053881d033de42e5ece998cfb0a1586438a55b366f0655d71` |

These hashes identify the reviewed versions. Any later material change needs a correspondingly scoped review.
