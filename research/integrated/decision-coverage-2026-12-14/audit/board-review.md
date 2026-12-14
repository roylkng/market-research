# Decision board: final bounded audit

**No outstanding material blocker found after the two corrections.** This is a dated authored report. No generic dashboard or visual-render certification is implied.

## Corrections independently checked

- The closed October Tega question now concerns what the cash-allotment filing establishes. Actual ordinary-interest exit/put settlement remains a separate open question. The ledger now has **18 questions:6 closed and12 open**.
- The renderer now requires both an accepted review state and a nonempty review list before applying an economic narrative. Three in-memory cases confirmed that rejected/unreviewed state or an empty review list uses the unreviewed fallback. The accepted baseline keeps its narrative. No repository files were changed to run these checks.

## Evidence, counts and timing

All **21 evidence references across the18 questions**, covering11 unique files, exist. All25 repository source-link targets checked exist locally. These are publication links to main, so remote availability depends on publication. It was not independently HTTP-verified here.

The embedded coverage matches the source exactly: **276 received =19 reviewed +200 unread with usable URLs +57 missing URLs**. Embedded question data also matches the ledger, and in-memory regeneration matches the authored HTML.

Elgi's historical Hyderabad advance is described as received **by20July**, without inventing an exact receipt date. December advances, net cash and debt application remain open. Tega's preference funding, ordinary exit, listed cash issuance and conditional seller claim remain separate. Petronet's new2027 delivery cut is distinguished from the already-known interruption and vessel claims. Earlier-suggestion performance is explicitly the **same14December close**, with no later trading observation or new return claim.

## JavaScript and render limitation

The inline JavaScript parses and executes in Node with a minimal DOM model. Filter counts were19 reviewed,57 missing and200 available. Search returned the Petronet row. Question filters returned12 open and6 closed. The reviewed-row CSV export contained19 data lines. Source-link placeholders were populated.

A real local browser render was attempted but could not run. Installed Playwright has no cached browser executable, and `/usr/bin/chromium` points to a missing binary. No heavyweight package was installed and no user-session browser was accessed. **No visual layout inspection is claimed.**

Exact source hashes, guard cases and validation scope are retained in `board-review.json`.
