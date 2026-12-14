# Petronet decision and breadth copy audit

Status: PASS.

The original 96-file copied packet matched byte for byte. The final scratch and repository copies still match across all 96 files. Exactly five breadth files changed: two derived extraction wrappers, two reproduction helpers and the source manifest. Raw PDFs, receipts and economic records did not change.

The two wrappers retain source PDF path/hash and the original page arrays. Serializing the arrays by the recorded rule reproduces the pre-wrapper bytes and SHA256 exactly.

The builder now accepts an explicit repository root or discovers its repository ancestor. It preserves the original economic-review clock and enforces the fixed feed hash. Reproduction in an isolated scratch copy matched all 96 current files exactly. No acquisition helper was rerun.

The new common Petronet record retains WATCH_CAPITAL_ALLOCATION, null current price and forecast, pinned prior report/register blobs, and the explicit 2027 replacement-supply and normalized-cash condition. Its exact source cutoff is 14 December 20:30:46.071 IST, the latest admitted artifact acquisition. The latest primary PDF acquisition was 20:28:48.608605 IST. Neither is the later write clock.

The actual existing common adapter returned one flat_symbol_decision_v1 record with no errors. Source bindings, prior Git blobs and every evidence link were independently checked. The default interpreter initially lacked requests, then validation passed under the existing verification environment.

Full checksums and scope: final-audit.json.
