#!/usr/bin/env python3
"""Verify the retained TCI calculation and optional companion originals.

Examples from an extracted archive root:
  python research/tci_verify.py --evidence evidence
The evidence path is an argument, never a required historical scratch path.
"""

import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

from tci_model import all_results

HERE = Path(__file__).resolve().parent


def same(a, b, path="root"):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        for k in a:
            same(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (left, right) in enumerate(zip(a, b)):
            same(left, right, f"{path}[{i}]")
    elif isinstance(a, (float, int)) and not isinstance(a, bool):
        assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-9), (path, a, b)
    else:
        assert a == b, (path, a, b)


def verify(evidence=None):
    inputs = json.loads((HERE / "tci_inputs.json").read_text())
    saved = json.loads((HERE / "tci_results.json").read_text())
    registry = json.loads((HERE / "tci_sources.json").read_text())
    same(all_results(inputs), saved)
    facts = inputs["facts"]
    assert facts["issued_shares"] == 75_268_642 + 12_055
    market_cap = Decimal(str(facts["price_rupees"])) * facts["issued_shares"] / 10_000_000
    assert market_cap == Decimal("5646.428678485")
    assert abs(165.9 + 33.3 - 390.2 - 9.4 - 11.7 - 0.6 - facts["h1_selected_cash_cr"]) < 1e-9
    assert abs(378.5 + 72.1 - 601.8 - 16.7 - 21.6 - 0.6 - facts["ttm_selected_cash_cr"]) < 1e-9
    assert abs(502.8 - 81.9 - 40.6 + 25.8 - facts["ttm_core_ebit_cr"]) < 1e-9
    assert abs(facts["ttm_core_ebit_cr"] + facts["ttm_da_cr"] - facts["ttm_core_ebitda_cr"]) < 1e-9
    checks = 0
    max_irr_npv = 0.0
    for name, cases in saved["scenarios"].items():
        p = inputs["scenarios"][name]
        for horizon, case in cases.items():
            cf = case["per_share_cashflows_rupees"]
            npv = sum(v / (1 + case["irr"]) ** i for i, v in enumerate(cf))
            max_irr_npv = max(max_irr_npv, abs(npv))
            assert abs(npv) < 1e-7
            for label, entry in case["entry_values_rupees"].items():
                rate = float(label.rstrip("%")) / 100
                residual = -entry * (1 + p["entry_cost_rate"]) + sum(v / (1 + rate) ** i for i, v in enumerate(cf) if i)
                assert abs(residual) < 1e-7
                checks += 1
            assert case["peak_bank_debt_cr"] >= facts["gross_bank_debt_cr"]
            row = case["years"][-1]
            terminal = case["terminal"]
            equity = max(terminal["enterprise_value_cr"] + terminal["excess_cash_credited_once_cr"] + terminal["noncore_assets_recovery_cr"] - terminal["bank_debt_subtracted_cr"], 0)
            assert abs(equity - terminal["equity_value_cr"]) < 1e-8
            assert abs(terminal["excess_cash_credited_once_cr"] - max(row["end_cash_cr"] - row["minimum_operating_cash_cr"], 0)) < 1e-8

    original_checks = []
    if evidence is not None:
        evidence = Path(evidence)
        for source in registry["sources"]:
            relative = Path(source["file"])
            assert not relative.is_absolute() and ".." not in relative.parts
            path = evidence / relative
            if not source.get("sha256"):
                assert not path.exists(), f"Unregistered original appeared: {relative}"
                original_checks.append({"source_id": source["source_id"], "file": str(relative), "status": "FAILED_CAPTURE_PRESERVED"})
                continue
            raw = path.read_bytes()
            assert len(raw) == source["bytes"], str(relative)
            assert hashlib.sha256(raw).hexdigest() == source["sha256"], str(relative)
            original_checks.append({"source_id": source["source_id"], "file": str(relative), "status": "HASH_AND_SIZE_PASS"})
        with zipfile.ZipFile(evidence / "nse_20261127.zip") as archive:
            members = [m for m in archive.namelist() if m.endswith(".csv")]
            assert len(members) == 1
            raw_csv = archive.read(members[0])
            assert hashlib.sha256(raw_csv).hexdigest() == "2c2af4f26d7e76098e5e9ddcb6654fafdf6eb418b64a5f3cd8c80aed21a5685e"
            rows = list(csv.DictReader(io.StringIO(raw_csv.decode("utf-8-sig"))))
            matched = [r for r in rows if r["ISIN"] == "INE688A01022" and r["SctySrs"] == "EQ"]
            assert len(matched) == 1
            row = matched[0]
            assert row["TckrSymb"] == "TCI" and row["TradDt"] == "2026-11-27"
            assert Decimal(row["ClsPric"]) == Decimal("750.05")
            assert Decimal(row["LastPric"]) == Decimal("750.00")
            assert row == json.loads((evidence / "tci_price_row.json").read_text())
    hashes = {}
    for name in ("tci_model.py", "tci_inputs.json", "tci_results.json", "tci_sources.json", "tci.json", "tci.md"):
        path = HERE / name
        if path.exists():
            raw = path.read_bytes()
            hashes[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    return {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_reproduction": "PASS",
        "source_scope": "Companion archive root evidence/ supplied explicitly" if evidence else "NOT_CHECKED_NO_EVIDENCE_DIRECTORY",
        "scenario_irr_checks": 6, "entry_value_checks": checks,
        "maximum_irr_npv_residual_rupees": max_irr_npv,
        "annual_cash_debt_dilution_assertions": "PASS via all scenario and sensitivity reconstructions",
        "share_count": facts["issued_shares"], "market_cap_cr_decimal": str(market_cap),
        "selected_cash_and_core_earnings_bridges": "PASS",
        "original_checks": original_checks, "artifact_hashes": hashes,
        "limitations": "Computational/source-custody verification does not validate analyst replacement costs, margins, tax proxies, financing availability or exit multiples. Independent review is separately retained.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "verification.json")
    args = parser.parse_args()
    result = verify(args.evidence)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("original_checks", "artifact_hashes")}, indent=2))
