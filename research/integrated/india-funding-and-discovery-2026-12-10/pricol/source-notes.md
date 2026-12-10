# Pricol source inspection

Dates below are document or financial dates. Retrieval on 10 December does not make them new economic events. Exact original-byte custody is in [source-manifest.json](source-manifest.json).

| Key | Original and selected inspection | Decision use |
|---|---|---|
| P1 | [P3PL FY26 financial statements](https://pricol.com/wp-content/uploads/2026/07/Pricol-Precision-Financials-2026.pdf), audit30April2026. Scanned65-page PDF. Selected PDF19,21,41,43,44,48 visually checked. | Cash, debt, cash flow, nonrecourse receivable sales, term-loan security and capital contracts. Currency is lakh, converted explicitly. No assertion that all pages were semantically audited. |
| P2 | [Pricol FY26 annual report](https://pricol.com/wp-content/uploads/2026/07/Pricol-Annual-Report-2026-1.pdf),14May2026statements. Notes26 and60(c) text checked. Guarantee table is printed209, PDF187. | Parent borrowings and guarantees. The March guarantee230 does not independently reconcile May's existing250. |
| P3 | [14Mayboard outcome](https://nsearchives.nseindia.com/corporate/PRICOLLTD_14052026200552_sedisclosure.pdf), PDF2and6. Guarantee annexurePDF6visually checked. | Additional guarantee authorization150 beyond described existing250. Not new issuer equity, cash or lender sanction. |
| P4 | [H1statements filed4November](https://nsearchives.nseindia.com/corporate/PRICOLLTD_04112026152908_sedisclosure.pdf), reused original. PDF3balance table re-extracted with layout. Visual check is retained in the earlier packet. | September parent and consolidated balances. Arithmetic residuals do not identify the future entities. |
| P5 | [P3PL CRISIL1October](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolPrecisionProductsPrivateLimited_October%2001_%202026_RR_405637.html), reused original. Rationale and instrument annexure text reviewed. | Rated230facilities, March undrawn58, FY27capital plan and cash-accrual expectations. Rating opinion is not a bank contract. |
| P6 | [Pricol CRISIL1October](https://www.crisilratings.com/mnt/winshare/Ratings/RatingList/RatingDocs/PricolLimited_October%2001_%202026_RR_406293.html), reused original. Annexures and scope reviewed. | Rated145parent facilities. Not an exhaustive group current funding ledger. |
| P7 | [Scheme of arrangement](https://pricol.com/wp-content/uploads/2026/08/Scheme-of-Arrangement-signed.pdf), August hosted original. Definitions and clauses4.2,4.7,11.1text inspected. | Business-specific assets and liabilities, asset-based allocation for general debt, conditional appointed date. No quantified allocation is supplied. |

## Processing limitations retained

- The initial download script failed on an unavailable `requests` import before network acquisition. Standard-library retrieval then succeeded. No first-attempt original is claimed.
- Web retrieval could not open P1. A separate local download did obtain the original PDF and verify its signature and hash.
- P1OCR at110dpi misread gross PPE cash10153.79lakh as10453.79 and current borrowing4359.79 as4350.79. The original images corrected these before calculation. OCR text remains a convenience derivative, not authoritative evidence.
- The parent PDF's extracted text repeats some neighboring-page content. The initial render ofPDF188 showed ratios, not guarantees. The correct guarantee page isPDF187, printed209. This is a page-routing correction, not an economic revision.
- The sole numerical execution has a source-label typo, note50(c)instead of60(c), separately corrected in source-corrections.json. No numerical value, run or output is overwritten.

No private credit agreements, complete December cash balances or final effective-scheme opening statements were obtained. A bounded source gap is not a default allegation.
