# CC001 persistence v2 and integrated feedback

## Dated change: 13 December 2026

The 12 December daily run produced a recoverable workspace but could not save it. Original sources and the SQLite database together exceeded the v1 limit of 128 MiB expanded. Archiving generated reports did not solve this remaining source-storage problem.

V2 retains the existing `cc001-state` branch and separates the database and reports from immutable original-source objects. Original document bytes, capture clocks, extraction records, review decisions and frozen research rules are preserved. This is a bounded persistence repair, not an increase in evidential acceptance or a new data service.

## Layout and limits

| Component | V2 representation | Bound |
|---|---|---|
| Database and current reports | `workspace.zip`, with a SHA-256 manifest | 128 MiB expanded metadata |
| Original documents | `source-objects/<first two hash characters>/<sha256>.gz` | 16 MiB expanded per original, matching the existing acquisition bound |
| Metadata ZIP plus all source objects | Existing dedicated Git state branch | 80 MiB compressed in aggregate |
| Active metadata members and referenced originals | Manifest and content-addressed objects | 25,000 members |
| Archived generated reports | Existing `report-history` parts and index | Existing separate 256 MiB history bound |
| Free local disk | Checked before save, restore and v2 news admission | Required working bytes plus 128 MiB reserve |

An object's filename identifies its original uncompressed bytes. The manifest also records the compressed bytes' hash and size. New objects are written to a temporary file, verified, and published without replacing an existing object. A checkpoint is promoted only after all metadata and original sources pass validation. Database references to missing originals are rejected, including an empty source manifest paired with nonempty captures.

V1 reads remain supported. `save` without `--objects` keeps the legacy format. Operational workflows explicitly pass the object directory and write `CC001-PILOT-STATE-v2` to `STATE_FORMAT`. All eight workflows that directly restore the state branch understand both versions.

```bash
python -m marketlab.company_change_checkpoint save \
  --workspace /absolute/path/to/evidence-workspace \
  --archive /absolute/path/to/state/workspace.zip \
  --objects /absolute/path/to/state/source-objects

python -m marketlab.company_change_checkpoint restore \
  --workspace /absolute/path/to/empty-restore-workspace \
  --archive /absolute/path/to/state/workspace.zip \
  --objects /absolute/path/to/state/source-objects
```

Restore stages every file, checks all hashes, source lengths and SQLite integrity, then promotes the complete workspace into the empty destination. A missing or corrupt object leaves the destination empty. Archive paths, duplicate members, symlinks and expanded-byte limits remain validated.

V2 `expanded_bytes` includes both metadata and rehydrated originals. It may exceed the old combined 128 MiB cap. Monitoring must use `active_expanded_bytes` against `active_limit_bytes` and `storage_compressed_bytes` against `compressed_limit_bytes`. Report these separately. Do not subtract the total restored byte count from the metadata budget.

## Daily operation and lane independence

The daily workflow restores the exact saved state, locally stages verified v2 objects before intake, runs the existing acquisition and review lanes, archives derived reports, and saves the metadata and objects in the same state-branch commit. The schedule and acquisition budgets are unchanged.

The news lane checks verified compressed storage, pending originals, metadata and free disk before its network request. Unpersisted documents and metadata count conservatively at raw size during admission. The final checkpoint checks exact compressed storage. These bounds can still stop acquisition, with a specific reason, rather than delete evidence.

After writing the checkpoint receipt and latest-state metadata, the workflow invokes `scripts/build_intelligence_status.py`. The projection connects retained source status, structured company decisions, fixed-cohort forecast coverage and the dated seven-company entry recovery. A failed projection is recorded explicitly and surfaced after useful original-source state is persisted. It does not stop unrelated source evidence from being saved or silently serve an old successful board.

The reader hashes its inputs and preserves nulls, revisions and source pointers. It does not accept facts, invent missing information cutoffs, convert scenarios into expected returns, modify old forecasts, create paper positions or make broker decisions.

## One-time recovery procedure

The code change alone does not recover the 12 December records absent from the last successfully saved state. The implementation packet retains the original failed-run artifact hash, exact starting state commit, migration receipts and offline checks.

1. Download and preserve the exact failed-run recovery artifact and record its provider digest. Check its original database and source files before migration.
2. Create the v2 checkpoint in isolation. Restore it into a new empty workspace. Compare every original-source hash and database capture, extraction, review and decision record against the recovery input. Keep the original v1 checkpoint and failed-run artifact unchanged.
3. Complete code review and CI before remote state publication. Refresh the exact state-branch head and check for active writers. If it moved, inspect the new state before preparing a new recovery commit.
4. Publish the verified v2 recovery commit as a descendant of that exact state head, without force. Do not overwrite a concurrent state update.
5. Immediately merge the reviewed compatibility change. The existing push trigger runs the daily workflow against the recovered state. Old v1-only workflows fail their format check if invoked during this short transition. An already-running old writer cannot replace the new state with a sibling commit because the ordinary Git push is rejected.
6. Verify the new run's state commit, checkpoint and current source counts. A merged PR alone is not evidence that source persistence or acquisition resumed.

Publication and verification receipts belong in the dated implementation packet. They must report observed results, including partial failures, and must distinguish restored historical evidence from newly acquired evidence.

## Remaining limits

The store remains a Git-backed pilot with a finite compressed budget. V2 fixes the observed expanded-size failure, not indefinite storage growth. The original-source review queue still needs substantive review. Successful persistence, wider decision parsing and recovered comparison anchors establish operating reliability and measurement completeness. Investment forecasting skill still requires appropriately timed outcomes and valid comparisons.
