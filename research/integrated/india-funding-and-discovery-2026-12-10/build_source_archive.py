"""Preserve and replay the exact originals used by this four-lane research packet."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

HERE = Path(__file__).resolve().parent
PACKET_RELATIVE = Path("research/integrated/india-funding-and-discovery-2026-12-10")
PRIOR_INVENTORY = Path("research/integrated/india-capacity-and-value-2026-12-10/source-originals.json")
LANES = ("cms", "pricol", "vintage", "discovery")
MEMBER_TIME = (2026, 12, 10, 0, 0, 0)
ORIGINAL_EXTENSIONS = {".pdf", ".json", ".xml", ".html", ".htm", ".csv", ".zip"}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": digest(raw)}


def safe_relative(value):
    value = str(value)
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value:
        raise ValueError(f"Unsafe relative path: {value}")
    return path


def original_path(repo, value):
    relative = safe_relative(value)
    path = repo / relative
    if path.is_symlink() or not path.resolve().is_relative_to(repo):
        raise ValueError(f"Unsafe original path: {value}")
    if path.suffix.lower() not in ORIGINAL_EXTENSIONS or "derived" in relative.parts:
        raise ValueError(f"Derivative or unsupported original format: {value}")
    return path


def classification(record, common=False):
    if common:
        return "PRIOR_ORIGINAL_REUSED"
    values = [record.get(k) for k in ("capture_status", "original_byte_status", "status")]
    text = " ".join(str(x).upper() for x in values if isinstance(x, str))
    if "REUSE" in text or "PRIOR" in text:
        return "PRIOR_ORIGINAL_REUSED"
    if "CAPTURE" in text:
        return "NEW_ORIGINAL_CAPTURE"
    raise ValueError(f"Unclassified original source state: {values}")


def format_check(path, raw):
    suffix = path.suffix.lower()
    result = {"kind": suffix[1:].upper(), "semantic_claim_validation": False}
    if suffix == ".pdf":
        if b"%PDF-" not in raw[:1024]:
            raise ValueError(f"PDF signature absent: {path}")
        result["method"] = "PDF signature only, not all-page review"
    elif suffix == ".json":
        value = json.loads(raw)
        result.update(method="Standard-library JSON parse", top_level_type=type(value).__name__)
    elif suffix == ".zip":
        with zipfile.ZipFile(io.BytesIO(raw)) as source_zip:
            if source_zip.testzip() is not None:
                raise ValueError(f"Original ZIP CRC failure: {path}")
            result.update(method="Every original ZIP member CRC checked", member_count=len(source_zip.infolist()))
    else:
        result["method"] = "Exact byte and SHA256 verification, no full semantic parse"
    result["status"] = "PASS_LIMITED_FORMAT_CHECK"
    return result


def load_json(repo, relative):
    path = repo / relative
    raw = path.read_bytes()
    return json.loads(raw), {"path": str(relative), "bytes": len(raw), "sha256": digest(raw)}


def assemble(repo):
    started = utc_now()
    prior, prior_pin = load_json(repo, PRIOR_INVENTORY)
    prior_by_sha = {row["sha256"]: row for row in prior["originals"]}
    original_map = {}
    manifest_inputs = []
    lane_records = []
    retrieval_failures = []
    processing_events = []

    def add(record, lane, manifest_path, common=False):
        value = next((record[k] for k in ("relative_original_path", "path", "original_path") if record.get(k)), None)
        if value is None:
            raise ValueError(f"Original path absent: {lane} {record}")
        path = original_path(repo, value)
        raw = path.read_bytes()
        if len(raw) != record["bytes"] or digest(raw) != record["sha256"]:
            raise ValueError(f"Original mismatch: {value}")
        sha = record["sha256"]
        alias = {
            "lane": lane,
            "source_id": record.get("source_id", record.get("id", "COMMON_MARKET" if common else None)),
            "source_manifest": manifest_path,
            "original_path": str(safe_relative(value)),
            "capture_classification": classification(record, common),
            "requested_url": next((record[k] for k in ("requested_url", "url", "source_url") if record.get(k)), None),
            "final_url": record.get("final_url"),
            "source_dates_and_periods": {k: v for k, v in record.items() if k in {"source_date", "publication_date", "filing_date", "report_date", "source_period", "period_end", "trade_date", "reporting_period_end"}},
            "capture_timestamps": {k: v for k, v in record.items() if any(part in k for part in ("observed", "original_capture_at", "retrieval_started", "retrieval_completion", "retrieval_date"))},
            "verification_timestamps": {k: v for k, v in record.items() if "reverified" in k or "verified_after" in k},
            "eligible_for_current_case": record.get("eligible_for_current_case"),
            "source_record": record,
        }
        if sha not in original_map:
            original_map[sha] = {
                "sha256": sha,
                "bytes": len(raw),
                "repository_paths": [],
                "aliases": [],
                "format_check": format_check(path, raw),
                "upstream_capture_provenance": [],
            }
        item = original_map[sha]
        if item["bytes"] != len(raw):
            raise ValueError("Same SHA256 with different byte count")
        item["repository_paths"].append(str(safe_relative(value)))
        item["aliases"].append(alias)
        if alias["capture_classification"] == "PRIOR_ORIGINAL_REUSED" and sha in prior_by_sha and not item["upstream_capture_provenance"]:
            item["upstream_capture_provenance"].append({"inventory": str(PRIOR_INVENTORY), "inventory_pin": prior_pin, "source_record": prior_by_sha[sha]})

    for lane in LANES:
        relative = PACKET_RELATIVE / lane / "source-manifest.json"
        manifest, input_pin = load_json(repo, relative)
        rows = manifest.get("sources", manifest.get("entries"))
        if not isinstance(rows, list):
            raise ValueError(f"Unrecognized manifest source-list schema: {relative}")
        manifest_inputs.append(input_pin)
        lane_records.append({"lane": lane, "manifest": input_pin, "source_alias_count": len(rows), "non_payload_metadata": {k: v for k, v in manifest.items() if k not in {"sources", "entries"}}})
        for key, value in manifest.items():
            if "fail" in key and "processing" not in key:
                retrieval_failures.append({"lane": lane, "manifest_key": key, "records": value})
            elif "processing" in key or "ocr" in key:
                processing_events.append({"lane": lane, "manifest_key": key, "records": value})
        for row in rows:
            add(row, lane, str(relative))

    common_relative = PACKET_RELATIVE / "market-reference.json"
    common, common_pin = load_json(repo, common_relative)
    manifest_inputs.append(common_pin)
    add(common, "common_market", str(common_relative), common=True)
    originals = []
    for sha, item in sorted(original_map.items()):
        item["repository_paths"] = sorted(set(item["repository_paths"]))
        item["canonical_repository_path"] = item["repository_paths"][0]
        item["archive_member"] = "originals/" + sha + "/" + PurePosixPath(item["canonical_repository_path"]).name
        safe_relative(item["archive_member"])
        item["aliases"].sort(key=lambda x: (x["lane"], str(x["source_id"])))
        item["capture_classes"] = sorted({x["capture_classification"] for x in item["aliases"]})
        originals.append(item)
    aliases = [alias for item in originals for alias in item["aliases"]]
    source_alias_bytes = sum(item["bytes"] * len(item["aliases"]) for item in originals)
    total_original_bytes = sum(item["bytes"] for item in originals)
    by_lane = {}
    for lane in (*LANES, "common_market"):
        selected = [x for x in aliases if x["lane"] == lane]
        payloads = [x for x in originals if any(a["lane"] == lane for a in x["aliases"])]
        by_lane[lane] = {"source_aliases": len(selected), "unique_payloads_within_lane": len(payloads), "original_bytes_before_cross_lane_dedup": sum(x["bytes"] for x in payloads), "capture_classes": dict(Counter(x["capture_classification"] for x in selected))}
    return {
        "schema_version": 1,
        "scope": "Exact original-source payload custody for the India funding and discovery packet, 10 December 2026. Selected disclosure evidence is not a claim of exhaustive coverage or independent truth.",
        "assembled_at_utc": started,
        "verified_after_assembly_at_utc": utc_now(),
        "deduplication_rule": "One payload per SHA256, with every source alias, original path and raw lane record retained.",
        "path_conventions": "repository_paths are relative to the repository root. archive_member names are exact ZIP paths. No extracted text, OCR or rendered images are source payloads.",
        "timestamp_rule": "Keep original capture, request start, rehash and source/publication dates distinct. No missing completion or publication timestamp is invented. Lossless source_record values govern over normalized convenience fields.",
        "source_manifest_inputs": manifest_inputs,
        "upstream_provenance_inventory": prior_pin,
        "lane_manifests": lane_records,
        "originals": originals,
        "retrieval_failures": retrieval_failures,
        "processing_events_and_limits": processing_events,
        "excluded_payload_policy": "Only originals explicitly listed by the four lane manifests plus the common official market source are bundled. Derivative TXT, OCR, PNG, calculator outputs and capture-receipt metadata are not original payloads. The wrong-year annual PDF is retained as an excluded-evidence original, not discarded.",
        "totals": {
            "source_alias_count": len(aliases),
            "unique_original_payload_count": len(originals),
            "original_bytes": total_original_bytes,
            "source_alias_bytes_before_deduplication": source_alias_bytes,
            "duplicate_payload_aliases_removed": len(aliases) - len(originals),
            "duplicate_bytes_removed": source_alias_bytes - total_original_bytes,
            "alias_capture_classes": dict(Counter(x["capture_classification"] for x in aliases)),
            "originals_with_any_excluded_evidence_alias": sum(any(a["eligible_for_current_case"] is False for a in x["aliases"]) for x in originals),
            "by_lane": by_lane,
        },
        "limitations": [
            "The builder validates original bytes, hashes, limited formats and archive replay. It does not independently certify the issuer, agency or court statements.",
            "Inspection scope is attributed to the lane source records. Capturing a PDF does not mean every page was read.",
            "Prior-capture aliases and historical parser failures remain in upstream provenance. Resolved web-reader failures do not turn into failed original downloads.",
            "An empty scoped announcement response does not prove that no other disclosure exists.",
            "Unknown source dates remain unknown. Discovery retrieval_started_at_utc is request start, not download completion.",
        ],
        "new_numerical_research_outputs": 0,
        "new_independent_market_trials": 0,
        "new_independent_validation_units": 0,
    }


def readme_text(inventory):
    totals = inventory["totals"]
    lines = [
        "# India new leads and funding: original-source archive",
        "",
        "**Research cutoff: 10 December 2026. Scope: exact source custody, not independent confirmation of every source statement.**",
        "",
        f"The archive preserves **{totals['unique_original_payload_count']} unique original payloads** and **{totals['source_alias_count']} source aliases**, totaling **{totals['original_bytes']:,} original bytes** before ZIP compression. Byte-identical payloads are stored once by SHA256. Every alias, original repository path and complete lane source record remains in `source-originals.json`.",
        "",
        "| Lane | Aliases | New captures | Prior originals reused | Original bytes before cross-lane deduplication |",
        "|---|---:|---:|---:|---:|",
    ]
    for lane, count in totals["by_lane"].items():
        classes = count["capture_classes"]
        lines.append(f"| {lane} | {count['source_aliases']} | {classes.get('NEW_ORIGINAL_CAPTURE', 0)} | {classes.get('PRIOR_ORIGINAL_REUSED', 0)} | {count['original_bytes_before_cross_lane_dedup']:,} |")
    lines.extend([
        "",
        "## Contents and interpretation",
        "",
        "The ZIP contains two metadata files, `README.md` and `source-originals.json`, plus the original payloads under `originals/<SHA256>/<filename>`. Original PDF, HTML, JSON, XML and the official NSE equity ZIP retain their exact bytes. Extracted text, OCR, screenshots, rendered pages and numerical results are excluded from original-payload counts.",
        "",
        "The Vintage wrong-year BSE annual report is retained and explicitly ineligible for FY26 evidence. The correct annual copies remain separate originals because their bytes differ. Prior same-day originals are labeled as reused. A repeated source alias is not a new independent observation.",
        "",
        "Source publication dates, reporting periods, original request/capture clocks and later verification clocks are preserved separately. Discovery request timestamps record the start of the request. No download-completion timestamps were recorded there, and none are invented. Prior provenance is retained by exact-hash matches to the earlier packet's source inventory.",
        "",
        "Retrieval failures and processing limitations are recorded apart from original payloads. They include resolved web-reader failures, the Vintage issuer-home HTTP 406, unavailable initial Python dependencies, scanned or partially readable documents, render-selection corrections and earlier parser limitations. Successful original retrieval through another route is not relabeled as a failed source download.",
        "",
        "## Verification and generation receipt",
        "",
        "The builder checks every listed original path, byte count and SHA256 before writing. It excludes derivative file types, rejects unsafe paths, checks PDF signatures and parses JSON. The shared original NSE ZIP receives an internal CRC check. After generation, the builder checks the exact archive member set, all member byte counts and hashes, and ZIP CRCs.",
        "",
        "The external `.receipt.json` beside the ZIP records the actual generation start and finish, interpreter, builder hash, input metadata pins, original and archive counts, uncompressed bytes, final ZIP bytes and SHA256, and replay results. The ZIP hash stays outside the ZIP to avoid self-reference. The repository's `source-originals.json` is byte-identical to the inventory embedded in the ZIP.",
        "",
        "This verification establishes custody and reproducibility. It does not prove business claims, lender availability, document completeness or that every page was read. Selected inspection scope remains attributed to each lane. The archive generation creates no numerical research output, independent market trial or validation unit.",
        "",
        "## Reproduce without overwriting",
        "",
        "Run from the repository root with Python 3.12.14. The first generation uses the four current lane manifests and the common market reference. It refuses to overwrite an existing ZIP, receipt, inventory or README.",
        "",
        "```bash",
        "python3 research/integrated/india-funding-and-discovery-2026-12-10/build_source_archive.py --output work/india-funding-discovery/deliverables/India_New_Leads_and_Funding_Sources_2026-12-10.zip",
        "```",
        "",
        "To replay the preserved inventory and README into a new destination, add `--replay` and choose a new output filename. This uses the preserved metadata bytes and exact original paths, rather than silently regenerating metadata from later edits. Each new archive execution writes a new external receipt.",
        "",
    ])
    return "\n".join(lines)


def verify_originals(repo, inventory):
    originals = inventory["originals"]
    totals = inventory["totals"]
    if len(originals) != totals["unique_original_payload_count"] or sum(x["bytes"] for x in originals) != totals["original_bytes"]:
        raise ValueError("Inventory totals mismatch")
    seen = set()
    for row in originals:
        if row["sha256"] in seen:
            raise ValueError("Inventory did not deduplicate SHA256")
        seen.add(row["sha256"])
        for value in row["repository_paths"]:
            actual = pin(original_path(repo, value))
            if actual["bytes"] != row["bytes"] or actual["sha256"] != row["sha256"]:
                raise ValueError(f"Original bytes changed: {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=HERE.parents[2])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, default=HERE / "source-originals.json")
    parser.add_argument("--readme", type=Path, default=HERE / "SOURCE_ARCHIVE_README.md")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    output = args.output.resolve()
    receipt_path = output.with_suffix(".receipt.json")
    if output.exists() or receipt_path.exists():
        raise FileExistsError("Archive or receipt already exists. Choose a fresh output path.")
    if not args.replay and (args.inventory.exists() or args.readme.exists()):
        raise FileExistsError("Metadata exists. Use --replay or fresh metadata paths.")
    receipt = {"status": "STARTED", "started_at_utc": utc_now(), "command": [sys.executable, *sys.argv], "cwd": str(Path.cwd()), "runtime": sys.version, "builder": {"path": str(Path(__file__).resolve()), **pin(Path(__file__))}, "mode": "PRESERVED_METADATA_REPLAY" if args.replay else "FIRST_GENERATION", "numerical_research_outputs": 0, "independent_market_trials": 0, "independent_validation_units": 0}
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        if args.replay:
            inventory_raw = args.inventory.read_bytes()
            inventory = json.loads(inventory_raw)
            readme_raw = args.readme.read_bytes()
        else:
            inventory = assemble(repo)
            inventory_raw = (json.dumps(inventory, indent=2, ensure_ascii=False) + "\n").encode()
            readme_raw = readme_text(inventory).encode()
        verify_originals(repo, inventory)
        expected = {"README.md": {"bytes": len(readme_raw), "sha256": digest(readme_raw)}, "source-originals.json": {"bytes": len(inventory_raw), "sha256": digest(inventory_raw)}}
        for row in inventory["originals"]:
            member = safe_relative(row["archive_member"]).as_posix()
            if member in expected:
                raise ValueError(f"Duplicate member: {member}")
            expected[member] = {"bytes": row["bytes"], "sha256": row["sha256"]}
        if not args.replay:
            args.inventory.parent.mkdir(parents=True, exist_ok=True)
            with args.inventory.open("xb") as stream:
                stream.write(inventory_raw)
            with args.readme.open("xb") as stream:
                stream.write(readme_raw)
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
            def put(name, raw):
                info = zipfile.ZipInfo(name, date_time=MEMBER_TIME)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            put("README.md", readme_raw)
            put("source-originals.json", inventory_raw)
            for row in inventory["originals"]:
                put(row["archive_member"], original_path(repo, row["canonical_repository_path"]).read_bytes())
        with zipfile.ZipFile(output) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or set(names) != set(expected):
                raise ValueError("ZIP member set mismatch")
            if archive.testzip() is not None:
                raise ValueError("ZIP CRC mismatch")
            for name, expected_pin in expected.items():
                raw = archive.read(name)
                if len(raw) != expected_pin["bytes"] or digest(raw) != expected_pin["sha256"]:
                    raise ValueError(f"ZIP member replay mismatch: {name}")
        receipt.update(status="PASS_SOURCE_CUSTODY_ONLY", archive={"path": str(output), **pin(output)}, source_alias_count=inventory["totals"]["source_alias_count"], unique_original_payload_count=inventory["totals"]["unique_original_payload_count"], original_bytes=inventory["totals"]["original_bytes"], metadata_member_count=2, total_member_count=len(expected), total_uncompressed_bytes=sum(x["bytes"] for x in expected.values()), metadata={"README.md": expected["README.md"], "source-originals.json": expected["source-originals.json"]}, input_manifest_pins=inventory["source_manifest_inputs"], prior_inventory_pin=inventory["upstream_provenance_inventory"], validation={"all_original_byte_counts_and_hashes": True, "every_alias_path_verified": True, "sha256_deduplication": True, "exact_member_set": True, "every_member_byte_count_and_sha256": True, "zip_crc": True, "derivative_payloads_excluded": True, "semantic_claim_validation": False})
    except Exception as error:
        receipt.update(status="FAILED_ATTEMPT_PRESERVED", error_type=type(error).__name__, error=str(error))
        if output.exists():
            receipt["partial_archive"] = {"path": str(output), **pin(output)}
        raise
    finally:
        receipt["finished_at_utc"] = utc_now()
        with receipt_path.open("x", encoding="utf-8") as stream:
            json.dump(receipt, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    print(json.dumps({"receipt": str(receipt_path), "status": receipt["status"], "archive": receipt["archive"], "unique_original_payload_count": receipt["unique_original_payload_count"], "source_alias_count": receipt["source_alias_count"], "original_bytes": receipt["original_bytes"], "total_member_count": receipt["total_member_count"]}, indent=2))


if __name__ == "__main__":
    main()
