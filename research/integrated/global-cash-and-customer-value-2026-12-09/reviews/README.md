# Review scope and preserved corrections

Assessment: 9 December 2026. The independent reconstructions use shared input assumptions and do not import or execute the author's calculator. Separate temporary replays verify reproducibility of the saved author and reviewer artifacts. Neither activity establishes future investment returns or independent market evidence.

## Wärtsilä

The [independent source and model review](../customer-value/wartsila-independent-review.md) found a material perimeter error in the first author execution. Its nonlease depreciation addback retained disposed Portfolio Business amounts while the forward revenue model covered Marine and Energy. The base addback changed from 123m to 108m. That exact first execution is retained under `wartsila/drafts/v1_before_depreciation_scope_correction`.

A second review found that the segment disclosure combined depreciation, amortization and impairment, while the indicative normalized operating margins could already exclude part of the impairment. The final model deducts an explicit 7m allowance, producing a 101m base. This is a conservative assumption covering a rounded rolling-allocation uncertainty, not an exact disclosed recurring depreciation figure. The 108m second execution and its successful arithmetic review remain preserved under `wartsila/drafts/v2_before_impairment_allowance`.

The final [v3 reviewer result](../customer-value/wartsila-review-v3-results.json) independently rebuilds all 30 core and 51 dependent annual rows, both terminal conventions, cash-flow IRRs, entry references, currency sensitivities and the annual CSV. Its 6,490 numerical comparisons agree within 7.28e−12 absolute. The earlier [v2 reviewer result](../customer-value/wartsila-review-results.json) is a separate executed review. The byte-identical copy in the author's v2 archive is an archival copy, not a third reviewer execution.

The reviewer checked the accounting basis, storage exclusion, advance financing, strategic investment double-counting, lease treatment, compensation convention and narrative synchronization. The core case still assumes a dated September cash balance, partial replenishment of advances, synthetic debt retirement and a cash cost for future employee awards. Its terminal value remains conditional.

## Tencent

The first author execution omitted the increase in operating cash reserves required by terminal growth. The final model funds that increase. The first and second executed versions remain under [tencent/revisions](../tencent/revisions). The final version separately labels lower capex with 16% and 12% revenue floors.

The [independent numerical result](tencent-review-results.json), produced by [review_tencent.py](review_tencent.py), checks 7,382 numbers with a maximum absolute difference of 1.82e−12. It reconstructs three core paths, eleven dependent sensitivities, all three terminal conventions, reserve failures, shareholder receipts, entry references and 22 core CSV rows. One core row is the partial adverse failure calculation. The review independently solves IRRs in discount-factor space. It does not rerun or import the author's calculator.

The [independent economic challenge](../customer-value/tencent-economic-review.md) addresses a different question: whether analyst conservatism could manufacture the wait. The 2.49tn capex budget, severe portfolio marks, uncredited new external investment and accelerated debt repayment are explicit conditions. Paid refinancing and investment restraint produce a funded response. Lower capex with unchanged revenue requires useful efficiency or spare capacity. These alternatives narrow the unresolved issue to capital conversion rather than asserting insolvency.

Terminal operating cash remains before post-exit equity-award dilution. Forecast-period shares already increase 0.8% annually. The 20x sale multiple is an imposed valuation convention that must price ongoing awards, not a derived perpetuity after every future employee claim. The independent review accepted the explicitly qualified interpretation without charging the forecast-period awards twice. The 290bn five-year terminal capex endpoint is also a conservative normalization choice.

## Numerical and source custody

[execution-map.json](execution-map.json) explicitly declares nine numerical replays and one exact-copy relation. [verify_packet.py](../verify_packet.py) runs each entrypoint in an isolated temporary copy, compares exact outputs, checks pinned file hashes and confirms the packet's RTA hashes. Default portable mode checks source declarations without claiming custody of publisher originals. The optional original-source mode rehashes every declared source file.

[verification-receipt.json](verification-receipt.json) records the successful local original-source mode. Ten new dependent RTA rows preserve 176 existing rows in order, bringing explicit accounting records to 186 and total accounted objects to 263. Prior FDR results and 77 source-feasibility references remain unchanged. These counts are accounting units, not independent predictive trials. The unchanged repository-wide coverage validator remains the authoritative global schema and result-inventory gate.

The visual brief was rendered with ReportLab and each of its five pages was visually inspected. Source acquisition was distributed across the research lanes. The root researcher integrated source custody and performed the Tencent numerical review. Customer and competition analysis and the Wärtsilä reconstruction were performed in a separate lane. Different readers of the same original are not counted as independent source acquisitions.

The scope of repository maintenance is the new packet, append-only journal entry, current handoff, RTA additions and one existing CI replay-step extension. Older investment models, historical handoffs, frozen protocols, source-state records and schedules are preserved. Historical relative links inside the exact v1 Wärtsilä README remain historical bytes rather than being rewritten as current navigation.
