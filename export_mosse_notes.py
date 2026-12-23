import argparse
import csv
from pathlib import Path
from mosse_notes import (
    ABSTRACT_TEXT,
    CAVEATS_AND_OPEN,
    CONSTRAINTS,
    EVIDENCE_GATES,
    SPINOR_P2,
    SWEEP_ROWS,
    to_json_bundle,
)

def print_report() -> None:
    print("=== CONSTRAINTS ===")
    for k, v in CONSTRAINTS.items():
        print(f"- {k}: {v}")

    print("\n=== ABSTRACT (PLAIN TEXT) ===")
    print(ABSTRACT_TEXT)

    print("\n=== AUDIT EVIDENCE GATES ===")
    for g in EVIDENCE_GATES:
        print(f"- {g.item}: {g.status}")

    print("\n=== CAVEATS & OPEN QUESTIONS ===")
    for k, v in CAVEATS_AND_OPEN.items():
        if isinstance(v, list):
            print(f"- {k}: " + "; ".join(v))
        else:
            print(f"- {k}: {v}")

def write_exports(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "mosse_notes_bundle.json").write_text(to_json_bundle() + "\n", encoding="utf-8")

    with (out_dir / "sweep_audited_notes.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(SWEEP_ROWS[0].keys()))
        writer.writeheader()
        writer.writerows(SWEEP_ROWS)

    with (out_dir / "strain_p2_spinors_notes.csv").open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["file", "region", "band", "sx", "sy", "sz", "s_xy", "regime"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in SPINOR_P2:
            sx, sy, sz = row["s"]
            writer.writerow({
                "file": row["file"],
                "region": row["region"],
                "band": row["band"],
                "sx": sx,
                "sy": sy,
                "sz": sz,
                "s_xy": row["s_xy"],
                "regime": row["regime"],
            })

def main() -> None:
    parser = argparse.ArgumentParser(description="Print and export Janus MoSSe notes.")
    parser.add_argument("--out-dir", type=Path, default=Path.home() / "janus_mosse/spin_check/notes_py")
    args = parser.parse_args()
    print_report()
    write_exports(args.out_dir)
    print(f"\nExported JSON and CSV notes to: {args.out_dir}")

if __name__ == "__main__":
    main()
