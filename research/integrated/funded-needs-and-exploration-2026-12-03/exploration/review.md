# Independent exploration review

Reviewed 3 December 2026. **PASS for bounded exploration. The two source refinements identified during review are now applied.** No blocking financial, security-identity or acquisition-scope error was found. No valuation or buy conclusion is established.

## Review corrections now closed

1. **E02 observation range:** The initial `sources.json` said housing observations span 2021–2025. OECD PDF p42 includes Australia house-price/income years 2020/2020 and Canada 2021/2020. The ledger now correctly uses **mixed 2020–2025 observation vintages, depending on country and indicator**. The README's non-numeric mixed-year qualification is already appropriate. This does not change the housing mechanism.
2. **E05 authorship and vintage:** The PDF's suggested citation names the **World Rehabilitation Alliance**, a WHO-hosted network. WHO's publication page is dated **4 August 2026**. The revised note and ledger now use that attribution and distinguish earlier underlying estimates from the publication date. References include the 2019 GBD analysis and subsequent WHO material. The potential-need versus paid-demand distinction is correctly maintained. [WHO publication page](https://www.who.int/publications/m/item/rehabilitation--a-non-negotiable-pillar-of-universal-health-coverage).

The initially absent `sources.json` arrived during review and includes E01–E14. That publication gap is closed.

## Checks that passed

- **Housing and food scope:** OECD's two-in-five headline is limited to low-income tenants in its covered evidence. The regional PDF defines unoccupied housing more broadly than immediately rentable stock. UNEP's 2022 waste estimate, inclusion of inedible parts and sector shares agree. The FAO 13.4% article does not state a global observation year in its headline sentence. Its 13.3% indicator is explicitly 2023. The note correctly avoids adding different denominators or inferring deterioration.
- **Geberit:** The 9M release expressly labels EBITDA as operating cashflow. H1 PDF pp14–15 show CFO CHF308.3m, cash purchases CHF78.6m, lease repayments CHF8.8m and interest paid CHF5.3m. The CHF64m investment headline is a different measure, correctly left unreconciled. The 9M sales, issuer FCF and net-debt claims match the release. H1 and 9M periods remain distinct. Share identity matches the issuer page.
- **Novonesis:** The report names legal issuer Novozymes A/S. Nasdaq's notice confirms NSIS B and ISIN DK0060336014, effective 6 March 2024. The 9M cash statement supports CFO EUR898.0m, gross investment cash EUR345.5m, disposals EUR4.6m and acquisition cash EUR51.5m. Pre-acquisition FCF EUR557.1m reconciles to reported FCF EUR505.6m after acquisition cash. PDF p24 puts MicroBioGen's remaining 77% acquisition on 1 October, after the reporting period, with EUR113.7m cash, about EUR33m deferred and about EUR35m non-cash revaluation. The live issuer page supports the stated control structure, with no separately established ownership observation date. Vendor-reported quark yield remains correctly qualified.
- **Inference and investment scope:** The note separates social needs, ability to pay, implementation and supplier cash. It does not turn total need into a paying market, a governance structure into misconduct, qualitative hypotheses into scored forecasts, or bounded leads into purchases.

## Evidence limits

All 11 currently retained originals match their custody lengths and SHA-256 hashes. Financial table columns were visually inspected for Geberit H1 p14 and Novonesis pp17 and24, alongside extracted surrounding notes. E01, E08, E14 and the WHO publication page were independently checked through primary web pages. UNEP's key-messages PDF was also opened through [its working primary content endpoint](https://wedocs.unep.org/server/api/core/bitstreams/5a45a93c-93b9-4606-a9db-ed69d7158931/content), which explicitly supports 19%. This review did not download or add that PDF to custody, verify independent customer payback, or establish a current market valuation.

## Reviewed identities

- `README.md` SHA-256: `f46b3f708ab28574224a598d55ecbb3b9daaaf499aa581617b98ea16ca1327e2`
- `sources.json` SHA-256: `991843bb722c3926e8f0af795b942936c791119a766ece71d07626c21add6fe3`
- `source-custody.json` SHA-256: `01024ef17ebc1661031df116e8d5867793c272965ce130ed5d1d1840da40efa8`

No source note, source artifact, repository file or custody record was modified.

## Source-custody addendum, 3 December 2026

This append-only custody update was checked at 2026-12-03T15:42:15.125903+00:00. The earlier review above checked the 11 originals then retained and is preserved unchanged. E03 was subsequently recovered through the working UNEP content endpoint. Its existing custody record logs retrieval at 2026-12-03T15:18:52.025649+00:00.

**PASS: all 12 currently retained exploration originals were freshly rehashed and their actual byte lengths checked against both the current source ledger and custody ledger.** No size or hash mismatch was found. E01 and E08 remain without downloaded originals. This adds exact-byte custody verification, not a new economic forecast, customer-payback validation or investment conclusion.

| Source | Original filename | Bytes checked | SHA-256 checked |
|---|---|---:|---|
| E02 | `oecd-regions-cities-2026.pdf` | 10,911,786 | `fb143f0c3600df7485b1626d65fff98c7c247a44dedafd4b9b72350ab7043942` |
| E03 | `unep-food-waste-2024-key-messages.pdf` | 86,779 | `b669a8072f7bccf092e63e2b8ff70c9a068ac0a4936665dc03c17420192f32c1` |
| E04 | `fao-food-loss-2026.html` | 68,253 | `265cedb16ab33fb1bcefbb93f882a6d318f0accebc671c395282360681baebf9` |
| E05 | `who-rehabilitation-2026.pdf` | 210,806 | `b2071543135810d0afb248a0a4ae5a05580a1cdcf8cf6826d3ea6d644479f176` |
| E06 | `geberit-9m-2026.pdf` | 142,689 | `027e5fca84f29add7e283aeab0b4dedc6b199bcb717eee8d0d8e5305a7c25903` |
| E07 | `geberit-h1-2026.pdf` | 360,536 | `03f34642a87dc274e599a0c1c002b1fb27ce8eb992f65f77179f8f7e05c07634` |
| E09 | `novonesis-9m-2026.pdf` | 1,803,132 | `4b63628a1f74debbce8086d2ca13a5f0342cddb77fbfe520c8e41c1dc36cf94a` |
| E10 | `novonesis-leadership-2026.html` | 619,414 | `81d7db0fc9ea6bb7749546b50bc722a8f8e9ce7b0a37a757532a3b1905876538` |
| E11 | `novonesis-yield-claim-2026.html` | 625,441 | `a119bc3e4e66018285c54f408d83be2d495b41aac22313a76fe6834224807367` |
| E12 | `nasdaq-novonesis-security-2024.html` | 14,844 | `38053be3bf0aae875e118e579f5f255d4a80437a6dfea1d0458b52cb850c3746` |
| E13 | `fao-indicator-2023-vintage.html` | 101,180 | `626c7911651adcad34ae9866925a764808f2bfd9a18e0455b1daabb9ada313e4` |
| E14 | `unep-food-waste-2024.html` | 84,561 | `3de46d572428d3cead8a0cd8f76c050cbd24f29271faad01efb6bc4fc703386f` |

Current reviewed ledger identities:

- `README.md`: `f46b3f708ab28574224a598d55ecbb3b9daaaf499aa581617b98ea16ca1327e2`
- `sources.json`: `a5aa49771f8bba9bd20cd7f02ecf11431e0cc529818e2d9055d0f3717975c1da`
- `source-custody.json`: `b1ea3b4f5f288a0893d1daa5dee94db3b2d814ff6ddf989ec0510cbdfefded79`

The complete review text preceding this addendum has SHA-256 `4448482f7257f1c758b7f1c10a7ca9b40aced699bfa965aa87e306a4c40f74b1`. Verification time is not represented as retrieval time. Source count and matching hashes do not establish independent evidence or factual truth.
