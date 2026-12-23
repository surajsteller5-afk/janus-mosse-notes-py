from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np

NOTES_DIR = Path.home() / "janus_mosse/spin_check/notes_py"
if str(NOTES_DIR) not in sys.path:
    sys.path.insert(0, str(NOTES_DIR))

from mosse_notes import SPINOR_P2, SWEEP_ROWS  # noqa: E402


def plot_sweep_and_spinors(out_path: Path) -> None:
    plt.rcParams["text.usetex"] = False
    plt.rcParams["mathtext.fontset"] = "dejavusans"

    strains = np.array([r["strain_pct"] for r in SWEEP_ROWS], dtype=float)
    er = np.array([r["er_grid_mev"] for r in SWEEP_ROWS], dtype=float)
    ek = np.array([r["ek_idx100_mev"] for r in SWEEP_ROWS], dtype=float)
    dz = np.array([r["dz_ang"] for r in SWEEP_ROWS], dtype=float)
    dipole = np.array([r["dipole_d"] for r in SWEEP_ROWS], dtype=float)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5), constrained_layout=True)

    ax = axes[0, 0]
    ax.plot(strains, er, marker="o", linewidth=2)
    ax.set_title("Gamma Rashba Energy (grid)")
    ax.set_xlabel("Biaxial strain (%)")
    ax.set_ylabel("dE_R (meV)")
    ax.grid(True, alpha=0.3)
    ax.annotate("strain_p2: under-resolved fit", xy=(2, er[-1]), xytext=(0.1, 4.5),
                arrowprops=dict(arrowstyle="->", lw=1), fontsize=8.5)

    ax = axes[0, 1]
    ax.plot(strains, ek, marker="s", linewidth=2)
    ax.set_title("K-Valley Splitting (fixed idx=100, bands 35-36)")
    ax.set_xlabel("Biaxial strain (%)")
    ax.set_ylabel("dE_K (meV)")
    ax.grid(True, alpha=0.3)

    ax = axes[1, 0]
    l1 = ax.plot(strains, dz, marker="^", linewidth=2, label="dz = d_Se-Mo - d_Mo-S (A)")
    ax.set_xlabel("Biaxial strain (%)")
    ax.set_ylabel("Vertical asymmetry dz (A)")
    ax.grid(True, alpha=0.3)
    ax_r = ax.twinx()
    l2 = ax_r.plot(strains, dipole, marker="D", linestyle="--", linewidth=2, label="Dipole (D)")
    ax_r.set_ylabel("Dipole (D)")
    lines = l1 + l2
    ax.legend(lines, [x.get_label() for x in lines], loc="best", fontsize=8.5)
    ax.set_title("Asymmetry vs. Dipole")

    ax = axes[1, 1]
    labels = [f"{r['file'].replace('.dat', '')} b{r['band']}" for r in SPINOR_P2]
    s_xy = np.array([r["s_xy"] for r in SPINOR_P2], dtype=float)
    s_z_abs = np.array([abs(r["s"][2]) for r in SPINOR_P2], dtype=float)
    y = np.arange(len(labels))
    h = 0.38

    ax.barh(y - h / 2, s_xy, height=h, label="|S_xy| (in-plane)")
    ax.barh(y + h / 2, s_z_abs, height=h, label="|S_z| (out-of-plane)")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.12)
    ax.set_xlabel("Magnitude (plane-wave, no aug/overlap)")
    ax.set_title("strain_p2 Spinor Projections (b35/b36)")
    ax.grid(True, axis="x", alpha=0.3)
    ax.legend(loc="lower right", fontsize=8.5)

    fig.suptitle(
        "Janus MoSSe (-2% to +2%): Audited Sweep & strain_p2 Spinors\n"
        "Note: Gamma wfc1/wfc221 are gauge-dependent; non-Gamma contrasts are opposite-spin branches",
        fontsize=11,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    out_path = NOTES_DIR / "mosse_sweep_and_p2_spinors.png"
    plot_sweep_and_spinors(out_path)
    print(f"Saved figure to: {out_path}")


if __name__ == "__main__":
    main()
