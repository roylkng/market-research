# Runtime provenance map

Both runtime verification receipts are unchanged. The map resolves their original audit-workspace paths within this publication packet or to exact public Git state.

| Run | Packet directory | Persistent state | Outcome |
|---|---|---|---|
| First, 49160187783 | first-run | a624b15a7eb681dcdc975dc3f7d15cef895f0ee0 | Fresh financial backlog persisted. News deferred. Overall failure retained. |
| Repaired, 49161868021 | repaired-run | f01a0cc3a7337a7d6095f1fbafeea433a3f04bfe | Four news originals and state persisted. Financial intake remains partial. |

The repaired run has 979 unreviewed active periods. Financial publications were dated 3 November and first seen 7 November. Fresh capture does not make those publications current. Four news originals published on 12-13 December remain unreviewed.

## Included and intentionally omitted

29 source audit files are included with exact SHA-256 hashes. Small logs, run/job records, commit/tree readbacks, and checkpoint metadata retain their original relative layout. 15 larger or repeated inputs have explicit external or equivalent-copy mappings.

Large Actions ZIPs and SQLite databases are omitted. The JSON supplies exact Git commit paths, container/member names, Actions run and artifact IDs, hashes, and artifact expiry clocks. Checkpointed source-state bytes remain on the pinned Git commits. An Actions ZIP container is not claimed identical to a Git-generated archive.

Repeated full intelligence-status exports are mapped to their exact published files. Where an included copy already exists, the map points to it. A differently formatted API readback is marked as parsed-JSON equivalent rather than byte-identical.

The first working SQLite file and checkpoint backup have different physical bytes but identical logical table values. The map distinguishes these forms and identifies the original working-copy artifact.

## Preserved receipts

- [First failed-run receipt](first-run/verification-receipt.json): eb8e46ceaa04151cd97de1656f1742342a8c2e7c8e6010e018cd12e199a3c631
- [Repaired-run receipt](repaired-run/verification-receipt.json): aefa880b8378a258ab274e94500e3628da6aa19413272f6b8ee8d660e886890b
- [Complete path, hash, and location map](provenance-map.json)

Copied scripts retain their original absolute workspace paths. This map identifies the relocated and pinned inputs. No standalone reproduction from the compact packet is implied. All verification reported in the receipts was completed before packaging.
