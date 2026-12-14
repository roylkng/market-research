# Risk and capital events: exact 14 December rows

This packet converts 15 previously unread announcement rows for 11 issuers into bounded decisions. The useful output is a distinction between actual capital use, legal exposure, a pending restructuring decision, a completed security conversion, and notices with no demonstrated economic change.

## Research priorities

| Event | Evidence that changes the record | Next decisive observation |
|---|---|---|
| [MEDPLUS buyback](MEDPLUS-106886565-review.md) | Issuer reports INR 129.827849481 crore deployed excluding costs, 2,091,722 shares bought and closure. Reported share reduction reconciles. | Final advertisement, settlement or extinguishment evidence and all-in cash reconciliation. Authorization is not actual spend. |
| [OSIAHYPER CoC agenda](OSIAHYPER-106886509-review.md) | Creditor reclassification, missing assets, cancelled leases and difficult financial reporting appear inside a meeting notice. Plans await opening and decisions. | Actual 16 December, 15:00 IST CoC outcome, plan amounts, creditor and existing-equity treatment. No equity recovery is inferred. |
| [DYNAMATECH penalty](DYNAMATECH-106886032-review.md) | INR 5 crore DGFT adjudication, received 10 December, letter dated 11 December, NSE dissemination 14 December. Appeal is intended. | Filed appeal or stay, payment/provision and any actual export or customer restriction. |
| [SPAL split](SPAL-106886421-review.md) | CDSL and NSDL confirm five-for-one conversion of the old feed ISIN into the current ISIN. Combined credits/debits reconcile. | Use this action when later constructing properly adjusted per-share or return analysis. No price gain is implied. |
| [DABUR incorporation](DABUR-106886485-review.md) | New Saudi subsidiary within the existing group, with SAR 500,000 initial subscription. No existing third-party business is acquired in this disclosure. | Additional funding, permits, commercial activity and actual incremental returns. |
| [DRREDDY GST order](DRREDDY-106886318-review.md) | INR 1,211,446 is the disclosed penalty. Total tax plus interest demand remains unknown. Appeal is under evaluation. | Full demand, actual appeal/payment and accounting treatment. |
| [MEDPLUS store suspension](MEDPLUS-106886550-review.md) | Separate two-day suspension at one subsidiary store. Estimated revenue loss is INR 0.48 lakh, or INR 48,000. | Restoration and any repeated or broader restrictions. Parent buyback does not offset this incident. |

## Reviewed notices with no incremental financial thesis established

| Exact event | Result |
|---|---|
| [HOMEFIRST registration](HOMEFIRST-106886538-review.md) | Existing insurance corporate-agent authority renewed. This preserves distribution permission and supplies no quantified earnings uplift. |
| [SWSOLAR holder notice](SWSOLAR-106886537-review.md) | Historical unclaimed-dividend administration. Cover says March 2026 while specimen says March 2027. Both years are visually verified and the deadline remains unresolved. |
| [UNITDSPR ESG score](UNITDSPR-106886512-review.md) | Reported score declines 72.8 to 71.4. Underlying report and driver are absent. No credit downgrade, integrity finding or financial impact is inferred. |
| [MTNL additional charge](MTNL-106886411-review.md) | Attached DoT order extends the existing shared finance role with BSNL. It does not transfer debt, provide funding or approve a merger. |
| [SCHAEFFLER fellowship](SCHAEFFLER-106886244-review.md) | Ten INR 2 lakh grants imply INR 20 lakh aggregate grants. This is social-program evidence, without commercial revenue or total program cost. |
| [DABUR meeting](DABUR-106886488-review.md) | Schedule for 17 December, 14:00-15:00 IST. No operating update in the original. |
| [SPAL meeting](SPAL-106886448-review.md) | Schedule for 18 December, 15:30 IST. Separate from the split completion. |
| [MTNL internal window](MTNL-106886181-review.md) | Designated-person trading-window notice from 1 January 2027. It is not a public-market trading suspension or a disclosure of result figures. |

## Cross-company implications that the originals support

The [relationship register](supported-relationships.json) retains six actual links, including Dabur's ownership chain, MedPlus's subsidiary, Osia's creditor and landlord relationships, MTNL's shared finance role, and SPAL's depositories. Each has page support and a limit. Osia's creditor changes do not establish material losses for the named lenders. MTNL's personnel overlap does not establish a rescue. No sector-wide positive or negative conclusion is forced from these events.

## Coverage, identity and clocks

- Source universe: the exact retained 276-row, 243-symbol NSE response captured at 18:49:42.080102 IST on 14 December. Its last disseminated row is 18:48:29 IST. The packet does not claim all-day, all-exchange or outside-feed completeness.
- Selection: 15 exact rows, not one review per symbol. All 15 original PDFs returned HTTP 200. They contain 6,765,537 bytes across 56 pages. Page review and visual-verification scope are declared for each event. Osia's procedural/contact pages are retained without claiming a substantive review of every page.
- Primary capture interval: 22:20:22.464698 to 22:20:30.682969 IST, 14 December 2026. Actual later finalization is recorded in [review-clock.json](review-clock.json). Acquisition-time receipts remain unchanged.
- Feed SHA-256: `111f122cab761b6237f4e25fca9898aced5baf42e237ce7c7a23838882b68ff6`. Every review also binds to its entire original metadata row, exact URL and PDF SHA-256.
- Identity: DRREDDY, OSIAHYPER and SCHAEFFLER retain unresolved old-feed/current-ISIN differences. Osia's observed series is BZ. SPAL's old/current relationship is now supported by depository documents. Other selected ISINs match the retained official final bhavcopy. No current price or valuation join was performed.
- Prior knowledge: a bounded search of available local integrated Markdown notes recovered no investment disposition for these issuers. That is not a claim that no prior research exists elsewhere. Older dates and events explicitly described in current originals are retained as prior context, not relabelled as new developments.

## Reproduction and use

[reviews.json](reviews.json) is compatible with the earlier source-bound event-review record. It includes row sequence, identity state, exact bytes and clocks, economic stage, decision effect, source limits and next observations. Prices, valuations and expected returns are null. No recommendation is promoted.

Run `python -B build_review_packet.py` with Python 3.11 or later to reproduce derived records, event notes, arithmetic checks and the source manifest from retained inputs. This offline helper finds its own directory and freezes the first actual review clock. It does not reacquire or overwrite originals and receipts. `acquire_originals.py` is a separate acquisition helper requiring pypdf and verified HTTPS. It refuses to overwrite existing evidence.

[packet-checks.json](packet-checks.json) checks exact row bindings, source bytes, pages and material arithmetic. [source-manifest.json](source-manifest.json) hashes every artifact except itself. These checks establish custody and internal consistency, not issuer truth, investment returns or model validity.
