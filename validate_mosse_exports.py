from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

NOTES_DIR = Path.home() / "janus_mosse/spin_check/notes_py"
if str(NOTES_DIR) not in sys.path:
    sys.path.insert(0, str(NOTES_DIR))

from mosse_notes import (  # noqa: E402
    ABSTRACT_TEXT,
    CAVEATS_AND_OPEN,
    CONSTRAINTS,
    EVIDENCE_GATES,
    SPINOR_P2,
    SWEEP_ROWS,
)


def assert_close(
    actual: float,
    expected: float,
    label: str,
    tol: float = 1e-9,
    errors: list[str] | None = None,
) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tol):
        msg = f"{label}: expected {expected!r}, got {actual!r} (tol={tol})"
        if errors is not None:
            errors.append(msg)
        else:
            raise AssertionError(msg)


def validate_json_bundle(bundle_path: Path, errors: list[str]) -> None:
    if not bundle_path.exists():
        errors.append(f"Missing JSON bundle: {bundle_path}")
        return

    data = json.loads(bundle_path.read_text(encoding="utf-8"))
    expected_keys = {
        "constraints",
        "abstract",
        "sweep_rows",
        "spinor_p2",
        "caveats_and_open",
        "evidence_gates",
    }
    missing = expected_keys - set(data.keys())
    if missing:
        errors.append(f"JSON bundle missing keys: {sorted(missing)}")
        return

    if data["constraints"] != CONSTRAINTS:
        errors.append("JSON constraints mismatch against mosse_notes.CONSTRAINTS")
    if data["abstract"] != ABSTRACT_TEXT:
        errors.append("JSON abstract mismatch against mosse_notes.ABSTRACT_TEXT")
    if data["caveats_and_open"] != CAVEATS_AND_OPEN:
        errors.append("JSON caveats_and_open mismatch against mosse_notes.CAVEATS_AND_OPEN")

    expected_gates = [{"item": g.item, "status": g.status} for g in EVIDENCE_GATES]
    if data["evidence_gates"] != expected_gates:
        errors.append("JSON evidence_gates mismatch against mosse_notes.EVIDENCE_GATES")

    if len(data["sweep_rows"]) != len(SWEEP_ROWS):
        errors.append(f"JSON sweep_rows count mismatch: {len(data['sweep_rows'])} vs {len(SWEEP_ROWS)}")
    else:
        for i, (actual, expected) in enumerate(zip(data["sweep_rows"], SWEEP_ROWS)):
            for k, v in expected.items():
                if isinstance(v, float):
                    assert_close(float(actual[k]), v, f"JSON sweep[{i}].{k}", tol=1e-9, errors=errors)
                elif actual[k] != v:
                    errors.append(f"JSON sweep[{i}].{k}: expected {v!r}, got {actual[k]!r}")

    if len(data["spinor_p2"]) != len(SPINOR_P2):
        errors.append(f"JSON spinor_p2 count mismatch: {len(data['spinor_p2'])} vs {len(SPINOR_P2)}")
    else:
        for i, (actual, expected) in enumerate(zip(data["spinor_p2"], SPINOR_P2)):
            for k in ("file", "region", "band", "regime"):
                if actual[k] != expected[k]:
                    errors.append(f"JSON spinor[{i}].{k}: expected {expected[k]!r}, got {actual[k]!r}")
            assert_close(float(actual["s_xy"]), float(expected["s_xy"]), f"JSON spinor[{i}].s_xy", tol=1e-9, errors=errors)
            actual_s = [float(x) for x in actual["s"]]
            for j, (a_val, e_val) in enumerate(zip(actual_s, expected["s"])):
                assert_close(a_val, e_val, f"JSON spinor[{i}].s[{j}]", tol=1e-9, errors=errors)


def validate_sweep_csv(csv_path: Path, errors: list[str]) -> None:
    if not csv_path.exists():
        errors.append(f"Missing sweep CSV: {csv_path}")
        return

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    expected_fields = list(SWEEP_ROWS[0].keys())
    if reader.fieldnames != expected_fields:
        errors.append(f"sweep CSV header mismatch: {reader.fieldnames} vs {expected_fields}")
        return

    if len(rows) != len(SWEEP_ROWS):
        errors.append(f"sweep CSV row count mismatch: {len(rows)} vs {len(SWEEP_ROWS)}")
        return

    dipoles: list[float] = []
    er_vals: list[float] = []
    for i, (actual, expected) in enumerate(zip(rows, SWEEP_ROWS)):
        for k, exp_val in expected.items():
            raw = actual[k]
            if isinstance(exp_val, int) and not isinstance(exp_val, bool):
                if int(raw) != exp_val:
                    errors.append(f"sweep CSV row {i} {k}: expected {exp_val}, got {raw}")
            else:
                assert_close(float(raw), float(exp_val), f"sweep CSV row {i}.{k}", tol=1e-6, errors=errors)
        dipoles.append(float(actual["dipole_d"]))
        er_vals.append(float(actual["er_grid_mev"]))

    if not all(dipoles[i] <= dipoles[i + 1] for i in range(len(dipoles) - 1)):
        errors.append(f"sweep CSV dipole_d is not non-decreasing: {dipoles}")

    drop_pct = (er_vals[0] - er_vals[-1]) / er_vals[0] * 100.0
    assert_close(drop_pct, 96.3427, "sweep ER drop pct (~96.3%)", tol=0.1, errors=errors)


def validate_spinor_csv(csv_path: Path, errors: list[str]) -> None:
    if not csv_path.exists():
        errors.append(f"Missing spinor CSV: {csv_path}")
        return

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    expected_fields = ["file", "region", "band", "sx", "sy", "sz", "s_xy", "regime"]
    if reader.fieldnames != expected_fields:
        errors.append(f"spinor CSV header mismatch: {reader.fieldnames} vs {expected_fields}")
        return

    if len(rows) != len(SPINOR_P2):
        errors.append(f"spinor CSV row count mismatch: {len(rows)} vs {len(SPINOR_P2)}")
        return

    for i, (actual, expected) in enumerate(zip(rows, SPINOR_P2)):
        for k in ("file", "region", "regime"):
            if actual[k] != expected[k]:
                errors.append(f"spinor CSV row {i} {k}: expected {expected[k]!r}, got {actual[k]!r}")
        if int(actual["band"]) != int(expected["band"]):
            errors.append(f"spinor CSV row {i} band: expected {expected['band']}, got {actual['band']}")

        sx, sy, sz = float(actual["sx"]), float(actual["sy"]), float(actual["sz"])
        ex, ey, ez = expected["s"]
        assert_close(sx, ex, f"spinor CSV row {i}.sx", tol=1e-6, errors=errors)
        assert_close(sy, ey, f"spinor CSV row {i}.sy", tol=1e-6, errors=errors)
        assert_close(sz, ez, f"spinor CSV row {i}.sz", tol=1e-6, errors=errors)

        computed_sxy = math.hypot(sx, sy)
        assert_close(float(actual["s_xy"]), float(expected["s_xy"]), f"spinor CSV row {i}.s_xy", tol=1e-6, errors=errors)
        assert_close(computed_sxy, float(actual["s_xy"]), f"spinor CSV row {i} hypot(sx,sy)==s_xy", tol=1e-4, errors=errors)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Janus MoSSe exported notes against mosse_notes.py.")
    parser.add_argument("--dir", type=Path, default=NOTES_DIR, help="Directory containing exported JSON/CSV files.")
    args = parser.parse_args()

    errors: list[str] = []
    validate_json_bundle(args.dir / "mosse_notes_bundle.json", errors)
    validate_sweep_csv(args.dir / "sweep_audited_notes.csv", errors)
    validate_spinor_csv(args.dir / "strain_p2_spinors_notes.csv", errors)

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"VALIDATION PASSED: JSON bundle, sweep CSV, and spinor CSV match mosse_notes.py in {args.dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
