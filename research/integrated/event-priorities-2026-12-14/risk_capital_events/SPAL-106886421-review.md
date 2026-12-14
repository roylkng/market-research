# S.P. Apparels: depository evidence closes the split identity link

**Decision effect:** Both depositories explicitly link the old feed ISIN to the observed current ISIN. Combined debits and credits reproduce the cover's paid-up share totals and the five-for-one ratio. This resolves a specific identity obstacle without computing a stock return.

| Field | Observed state |
|---|---|
| Row and identity | 82 / 106886421 / SPAL / feed `INE212I01016` |
| Current identity observation | `INE212I01024` / EQ |
| Identity linkage | CORPORATE_ACTION_LINK_EVIDENCED_OLD_TO_CURRENT_ISIN |
| Publication / dissemination | 14-Dec-2026 17:25:35 / 14-Dec-2026 17:25:35 IST |
| Original captured | 2026-12-14T16:50:26.396840+00:00 |
| Review finalized | 2026-12-14T17:03:52.985848+00:00 |
| Economic stage | DEPOSITORY_CREDITS_CONFIRMED_AFTER_FIVE_FOR_ONE_SPLIT |
| Disposition | IDENTITY_LINK_EVIDENCED_NO_ECONOMIC_VALUE_CREATION_ASSUMED |

## Question and evidence

Can the historical feed security be linked to the currently observed ISIN without inventing a return?

- **Page 1**, issuer_reported_in_retained_primary_original: The issuer reports subdivision of each INR 10 face-value share into five INR 2 shares, credit under new ISIN INE212I01024, and paid-up shares changing from 25,138,883 to 125,694,415.
- **Page 2**, depository_confirmation_attached_to_issuer_original: The attached CDSL letter dated 14 December confirms 11 December processing, debiting 1,440,831 shares under INE212I01016 and crediting 7,204,155 under INE212I01024.
- **Page 3**, depository_confirmation_attached_to_issuer_original: The attached NSDL letter dated 11 December confirms execution that day, debiting 23,698,052 old-ISIN shares and crediting 118,490,260 new-ISIN shares.

## What is new and what was already known

The split was previously communicated on 5 December and effected on 11 December according to the retained original. The 14 December filing supplies depository completion confirmations, not a new split authorization.

The retained announcement feed carries INE212I01016 while the official 14 December bhavcopy carries INE212I01024. This discrepancy was unresolved before reviewing the attached depository evidence.

## Interpretation and limits

Five times as many shares is not five times enterprise or equity value. This review does not construct adjusted prices, assume execution-date return treatment, or assert a completed historical total-return series.

The exact old and current ISINs are linked by the five-for-one split confirmations in SPAL-106886421.pdf pages 1-3. Both original feed metadata and observed current identity are retained. No price or return was calculated.

- No adjusted price or return series was constructed.
- Depository letters were obtained inside the issuer filing, not independently from depository servers.

## Next observation and gate

- Use the documented corporate action, dates and share ratio when a later performance or per-share financial analysis is actually performed.
- Reconcile the required price series and action-effective timing before computing any return.

Old-to-new identity linkage is supported. Price adjustment, dividends, entitlement timing and return construction remain a separate task.

## Source custody and scope

[Original exchange attachment](https://nsearchives.nseindia.in/corporate/SPAL_14122026172520_cover_Letter__sd.pdf) · [Retained PDF](SPAL-106886421.pdf) · [Acquisition receipt](SPAL-106886421-receipt.json) · [Page extraction](SPAL-106886421-pages.json)

Original SHA-256: `a07b2d422fe044837c29f1f8e8063c4dd69ab3d42d8aa11df9dcd5c20e3953ef`. Bytes: 432,214.

Feed SHA-256: `111f122cab761b6237f4e25fca9898aced5baf42e237ce7c7a23838882b68ff6`. Full row SHA-256: `a469a07809d4df499b409b9292b11caa243ac002ae6cf52d7d9dd5c879bd0f3b`.

Reviewed pages: 1, 2, 3. Visual verification pages: 2, 3.

Bounded event review of the stated pages in the exact issuer or RP original. It does not verify the full company, every issuer assertion, legal merits, investment valuation or trade readiness.



Current price, valuation and expected return remain null. No investment recommendation was promoted. The receipt preserves its acquisition-time pending-review state. The reviewed state is recorded here and in reviews.json.
