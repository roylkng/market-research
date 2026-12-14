# CLEANMAX standalone source recovery

**The exact advertised XML still returns HTTP 404. A working official HTML filing is available from the same original NSE feed row.** This packet recovers evidence for assisted review. It does not change the failed queue entry, reclassify the automatic run or admit an automatic financial extraction.

## What failed

| Field | Verified value |
| --- | --- |
| Issuer | Clean Max Enviro Energy Solutions Limited |
| NSE symbol and ISIN | CLEANMAX, INE647U01026 |
| Scope | Standalone |
| Reporting periods | Quarter from 1 July and half year from 1 April, both ending 30 September 2026 |
| Failed run | [49328211543](https://github.com/roylkng/market-research/actions/runs/49328211543) |
| Runtime state | `18b7214c19d549c157df7a980c24aa882124baac` |
| Queue status at that state | FAILED, two attempts |
| Failed source ID | `3cca63e9ced47672c947da2301cfee285b27552efe1c2dc4480b890f271ae48c` |

The exact failed [XML URL](https://nsearchives.nseindia.com/corporate/xbrl/INTEGRATED_FILING_INDAS_1752365_04112026120302_WEB.xml) is copied from the exchange response. The retained raw feed reports `xbrlFileSize: "0 Bytes"` for this row. Its canonical row hash exactly matches the queued discovery hash. The code did not construct or alter the path. See [original feed provenance](pinned-source/cleanmax-discovery-rows.json) and [pinned failure evidence](pinned-source/failure-evidence.json).

A fresh request completed at **22:24:36 IST on 14 December 2026**, again with HTTP 404. Its [3,538-byte error body](originals/failed-standalone-xml.html) and [capture receipt](receipts/failed-standalone-xml.json) are retained. This is a new recheck. It is not presented as the historical automatic attempt's response body, which the runtime did not retain.

## What was recovered

The **same original feed row** also supplies this [official standalone HTML filing](https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_209202_04112026000311_iXBRL_WEB.html). It returned HTTP 200 at **22:26:11 IST on 14 December 2026**. The full [5,627,928-byte original](originals/same-row-standalone-ixbrl.html) is retained with its [capture receipt](receipts/same-row-standalone-ixbrl.json).

The document itself identifies the issuer, CLEANMAX, ISIN INE647U01026, standalone scope and both reporting intervals. It states unaudited results and a 3 November 2026 board approval date. Its display unit is INR lakhs. The [identity proof](derived/identity-proof.json) retains the exact table rows and their document positions.

This is a different official artifact. We cannot certify it as byte-identical to XML that could not be acquired. Its new capture time is retained independently of the historical exchange publication and discovery clocks.

## Diagnosis and boundary

**Observed upstream XML unavailability is supported. A download or parser defect is not demonstrated.** The zero-byte exchange metadata supports the diagnosis but does not establish the server-side cause or permanent deletion. The [contract review](contracts.json) confirms that the intake uses the advertised XML URL and correctly treats content 404 as failure. Existing discovery does not select the separate `ixbrl` field as a fallback.

The consolidated filing was already extracted in the pinned state. It has a different source identity and cannot close this standalone gap. The alternate HTML is retained as assisted evidence. No sustainable earnings, valuation, forecast or investment recommendation is added here.

A [read-only status check](receipts/current-runtime-status.json) completed at **22:27:19 IST on 14 December** found the state branch still at the failed run's pinned commit. No later persisted resolution was observed at that cutoff. The original failure remains visible.

## Review and publication

The [machine-readable diagnosis](diagnosis.json) records what is resolved and what remains open. The [publication manifest](publication-manifest.json) specifies the focused files and hashes. The 15.9 MB signed NSE PDF was acquired and its standalone page 34 visually corroborated, but it is redundant for this source recovery and is excluded from publication. Its original remains in scratch with its receipt. No private storage identifier is included.

The next implementation task is an explicit alternative-source linkage with its own capture identity and unchanged semantic review requirements. This packet completes the assisted source recovery only. Silently replacing the failed URL or converting this run to success would erase evidence of the source gap.
