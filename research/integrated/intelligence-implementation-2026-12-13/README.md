# Market intelligence: persistence and feedback implementation

**13 December 2026.** This packet implements the next bounded step after the [approach audit](../intelligence-approach-audit-2026-12-13/README.md). The objective is evidence that survives, decisions that can be traced, and outcomes that can change the method.

**14 December status update:** Publication is now authorized and completed. PR647 and PR648 are merged, the 13-snapshot recovery is active, and the repaired run verifies recent news acquisition and persistence with partial financial intake. The dated 13 December blocker below remains historical. See the [14 December activation assessment and runtime receipts](../intelligence-activation-2026-12-14/README.md).

## What changed

| Operating gap | Implemented change | What the result establishes |
|---|---|---|
| Source checkpoint stopped at the combined expanded-size cap | Separate bounded metadata from immutable original-source objects on the existing state branch | The dated 12 December recovery preserves all 596 original blobs and every database row under the original 80 MiB compressed budget |
| Only five of 27 named structured decision files could be read | Explicit format adapters preserve original documents, rows, dates, hashes and JSON pointers | All 27 files yield 78 dated primary records, with no parse errors |
| Fifteen versus twenty assisted forecasts | Recover five exact records from a pinned PR624 head and verify complete cohort identities | 20 distinct assisted records in the original fixed 100 cohort, with four separate pilot records excluded |
| Seven missing entry anchors | Apply the original first-session-after-27-November rule to retained official source bytes | Seven verified 30 November closes, with a separate actual 13 December recovery clock |
| Separate diagnostics could fail as one combined report | Preserve errors and missing data within their own source lane | Independent readable lanes remain available without pretending a failed source is current |

The daily workflow now writes an integrated status projection after its durable checkpoint. The two recovery manifests are passed explicitly. The [current state projection](https://github.com/roylkng/market-research/blob/cc001-state/intelligence-status.json) is the operational output. Code publication and a successful current-code state run are separate events and must be verified separately.

## Completed local recovery and publication status

The [local recovery chain](persistence/chain-receipt.json) contains 13 retrospectively created commits, rooted at the exact original state head. It preserves each failed-run snapshot's complete database values and actual source clocks. The latest snapshot is at local head `dc5fc4fdab621c72b72bf31fb0001acce152c73c`. Recovery commits are dated 13 December, without pretending they were published on the historical source dates.

The [independent chain review](persistence/chain-independent-review.json) checks every snapshot against its original artifact and the actual Git objects. The cumulative store retains 638 original payloads, including 39 absent from the newest snapshot. All 991 capture IDs and their 1,973 exact historical row variants remain accessible, as do 841 extraction IDs and 1,789 variants. The 40 capture IDs absent from the newest snapshot are session-close and corporate-action context responses, not 40 missing company decisions. All 35 generated report-history files and their dated provenance are retained.

The current metadata ZIP plus cumulative original-source objects occupy 25,745,927 bytes under the existing 83,886,080-byte active compressed bound. Historical metadata versions remain in Git history. Final restore and news storage preflight pass locally. No new network acquisition was run. Existing news and price reports retain historical, unvalidated-after-recovery flags until a current-code daily run exports them again.

**Publication blocked:** Automatic approval review rejected the implementation-branch push because publishing recovered research and source artifacts to the public `roylkng/market-research` repository requires explicit destination-and-payload approval. No alternate publication route was used. The remote main and source-state heads were checked unchanged, and no PR or remote CI result exists for this change. The complete code and source-history branches are prepared locally for review and later approved publication.

## Source preservation

The [12 December migration verification](persistence/verification-2026-12-12.json) records the exact failed-run archive, old checkpoint, metadata ZIP, source objects, database row hashes and source hashes. That dated snapshot contains 947 captures and 841 extraction versions, versus 865 and 762 in the last saved v1 state. It preserves all old core records and every original blob. It contains zero recorded reviews and zero decisions in the automated CC001 ledger. Those zeroes do not describe all assisted company research in the repository.

The restored workspace expands to 144,525,811 bytes. Its v2 metadata and source objects occupy 16,682,202 compressed bytes under the existing 83,886,080-byte bound. The [persistence contract](../../../docs/company-change-persistence-v2.md) explains v1 compatibility, exact bounds, news admission, restore staging, recovery ordering and monitoring. The implementation does not make the Git-backed store unlimited.

The original failed-run archive and daily-export archive are preserved separately. Newer top-level reports are not assumed to describe an older saved checkpoint. A separate check inventories other retained failed-run snapshots because repeated restores from the same old checkpoint need not form a cumulative history.

## Retrospective company followthrough

The original comparison chose four conditional candidates and three other reviewed names. The [recovery packet](recovery/README.md) retains the exact 27 November plan, official market source bytes, price rows, identity checks and the actual retrieval clocks. The original plan's null entry marks and outcomes are unchanged. An append-only companion supplies the recovered evidence.

| Original group | Company | 30 November close | 11 December close | Raw price change |
|---|---|---:|---:|---:|
| Conditional candidate | HDFC Bank | ₹874.30 | ₹867.65 | −0.76% |
| Conditional candidate | ICICI Bank | ₹1,685.10 | ₹1,674.00 | −0.66% |
| Conditional candidate | CMS Info Systems | ₹208.11 | ₹207.81 | −0.14% |
| Conditional candidate | R Systems | ₹239.50 | ₹270.12 | +12.78% |
| Other reviewed | Infosys | ₹1,184.40 | ₹1,204.00 | +1.65% |
| Other reviewed | TCS | ₹2,600.20 | ₹2,646.60 | +1.78% |
| Other reviewed | Power Grid | ₹279.75 | ₹265.45 | −5.11% |

The arithmetic mean is +2.81% for the four conditional candidates, −0.56% for the other three and +1.36% for all seven. The Nifty500 price index changed −0.67%. R Systems drives the positive candidate mean. The other three candidate prices declined. This is nine completed regular sessions after the entry reference, and all prespecified outcome horizons remain immature.

These are raw-price diagnostics. They do not include stock distributions, complete corporate-action certification, dealing costs or fills. The packet separately retains the two official TRI starting levels needed for eventual economic-return comparisons. No price-only observation is relabeled a total return or investment-skill estimate.

## Forecast reconciliation and remaining information gaps

The five recovered records are MARICO, AIAENG, ITC, PFIZER and FINEORG. Each retains its original source status, forecast value, cutoff precision and original Git provenance. The identity and arithmetic recovery is not a new independent review of their financial inputs. The December-quarter target period has not ended.

The fixed cohort remains 100. Twenty distinct assisted records reconcile as three original records, twelve November supplements and five dated recoveries. The separate four-company pilot remains outside that denominator. Later supplements have later information cutoffs, so eventual accuracy differences must not be attributed solely to better reasoning.

Of the 78 parsed primary decision records, 76 lack an explicit source-cutoff field, 15 lack a mapped price date and none has an accepted full-identity forecast link. These are structured-record gaps, not a finding that all underlying research lacks dates or sources. Original documents and field provenance remain available for scoped reconciliation. Symbol-only forecast matches are review candidates. Scenario IRRs are not ranked as comparable expected returns.

For new work, use the [common decision record](../../../docs/integrated-decision-record-v1.md) so historical-format recovery does not become a growing set of special cases. Existing dated records remain unchanged.

## How incremental improvement is measured

The [improvement ledger](improvement-ledger.json) records three implemented rules, their application scope, supporting evidence and observed effect. They close persistence, timing and denominator defects. Their effects on investment forecasting remain unproven.

The next substantive measure is whether new evidence changes an existing decision on time, with a traceable reason and a later scored outcome. A higher number of notes, parsed files or passing software checks does not establish better selection. Continue company research through the current queue, but attach each material update to its original thesis, decisive evidence and next observable result.

## Reproduce the retained checks

```bash
python research/integrated/intelligence-implementation-2026-12-13/recovery/verify_recovery.py --repo .

python scripts/build_intelligence_status.py \
  --repo . \
  --cc001-dir /absolute/path/to/current-state-export \
  --as-of 2026-12-13 \
  --supplemental-forecasts research/integrated/intelligence-implementation-2026-12-13/recovery/forecast_supplement_manifest.json \
  --entry-recovery research/integrated/intelligence-implementation-2026-12-13/recovery/seven_name_entry_recovery.json \
  --output /absolute/path/outside-repository/intelligence-status.json
```

The verifier uses retained files without network access. CI also checks the real repository's named decision coverage. A malformed source records its exact failed bytes and hash without aborting unrelated lanes. An earlier display date explicitly flags recovery evidence acquired after that date. This board is not a point-in-time backtest reconstruction.

Schedules, source-acceptance semantics, the frozen H/PF/HG/AE protocols and live-capital restrictions remain unchanged.
