from dataclasses import dataclass, asdict
import json

CONSTRAINTS = {
    "pseudo_scalar_quarantine": "~/janus_mosse/pseudo_scalar/ (read-only, untouched)",
    "ruo2_spintronics": "~/RuO2_Spintronics (HOLD)",
    "additional_dft_sweeps": False,
}

ABSTRACT_TEXT = (
    "First-principles DFT audit of biaxial strain (-2% to +2%) on Janus MoSSe "
    "monolayers shows nearly constant vertical asymmetry (d_Se-Mo - d_Mo-S = "
    "+0.177 to +0.181 A) while the out-of-plane dipole rises monotonically from "
    "0.1746 to 0.1813 D and both chalcogen-metal separations contract under "
    "tension. Despite this, grid-extracted Gamma-centred Rashba energy drops "
    "96.3% (10.691 to 0.391 meV), whereas K-valley splitting at fixed index 100 "
    "(bands 35-36, no crossings) shifts by +8.422 meV across the sweep "
    "(163.526 to 171.948 meV; +5.15% vs -2%, and -3.07% to +1.92% vs 0%). "
    "At +2% (strain_p2), plane-wave spinor expectation values show opposite-spin "
    "in-plane polarization near Gamma (|S_xy| = 0.9966, S_z ~ 0) and "
    "out-of-plane polarization at K (|S_z| ~ 1, |S_xy| ~ 0)."
)

SWEEP_ROWS = [
    {"strain_pct": -2, "a_ang": 3.1850, "d_mo_s_ang": 1.551, "d_se_mo_ang": 1.732, "dz_ang": 0.181, "dipole_d": 0.1746, "er_grid_mev": 10.691, "kr_grid_inv_ang": 0.18368, "ek_idx100_mev": 163.526},
    {"strain_pct": -1, "a_ang": 3.2175, "d_mo_s_ang": 1.541, "d_se_mo_ang": 1.719, "dz_ang": 0.178, "dipole_d": 0.1760, "er_grid_mev": 3.586,  "kr_grid_inv_ang": 0.10390, "ek_idx100_mev": 166.379},
    {"strain_pct":  0, "a_ang": 3.2500, "d_mo_s_ang": 1.530, "d_se_mo_ang": 1.707, "dz_ang": 0.177, "dipole_d": 0.1778, "er_grid_mev": 1.282,  "kr_grid_inv_ang": 0.05143, "ek_idx100_mev": 168.703},
    {"strain_pct": +1, "a_ang": 3.2825, "d_mo_s_ang": 1.518, "d_se_mo_ang": 1.696, "dz_ang": 0.178, "dipole_d": 0.1797, "er_grid_mev": 0.590,  "kr_grid_inv_ang": 0.02546, "ek_idx100_mev": 170.537},
    {"strain_pct": +2, "a_ang": 3.3150, "d_mo_s_ang": 1.508, "d_se_mo_ang": 1.685, "dz_ang": 0.177, "dipole_d": 0.1813, "er_grid_mev": 0.391,  "kr_grid_inv_ang": 0.02521, "ek_idx100_mev": 171.948},
]

SPINOR_P2 = [
    {"file": "wfc1.dat",   "region": "Gamma",      "band": 35, "s": (-0.4690, -0.2199, -0.8485), "s_xy": 0.5179, "regime": "gauge-dependent subspace"},
    {"file": "wfc1.dat",   "region": "Gamma",      "band": 36, "s": (+0.4690, +0.2199, +0.8485), "s_xy": 0.5179, "regime": "gauge-dependent subspace"},
    {"file": "wfc2.dat",   "region": "near Gamma", "band": 35, "s": (+0.4983, -0.8631, -0.0000), "s_xy": 0.9966, "regime": "opposite-spin in-plane branch"},
    {"file": "wfc2.dat",   "region": "near Gamma", "band": 36, "s": (-0.4983, +0.8631, +0.0000), "s_xy": 0.9966, "regime": "opposite-spin in-plane branch"},
    {"file": "wfc3.dat",   "region": "near Gamma", "band": 35, "s": (+0.4983, -0.8631, -0.0000), "s_xy": 0.9966, "regime": "opposite-spin in-plane branch"},
    {"file": "wfc3.dat",   "region": "near Gamma", "band": 36, "s": (-0.4983, +0.8631, +0.0000), "s_xy": 0.9966, "regime": "opposite-spin in-plane branch"},
    {"file": "wfc101.dat", "region": "K",          "band": 35, "s": (-0.0000, -0.0000, -0.9948), "s_xy": 0.0000, "regime": "out-of-plane valley"},
    {"file": "wfc101.dat", "region": "K",          "band": 36, "s": (+0.0000, +0.0000, +1.0000), "s_xy": 0.0000, "regime": "out-of-plane valley"},
    {"file": "wfc159.dat", "region": "near Gamma", "band": 35, "s": (+0.8631, -0.4983, -0.0019), "s_xy": 0.9966, "regime": "in-plane rotated branch"},
    {"file": "wfc159.dat", "region": "near Gamma", "band": 36, "s": (-0.8631, +0.4983, +0.0019), "s_xy": 0.9966, "regime": "in-plane rotated branch"},
    {"file": "wfc221.dat", "region": "Gamma",      "band": 35, "s": (+0.3924, -0.1743, -0.8962), "s_xy": 0.4294, "regime": "gauge-dependent subspace"},
    {"file": "wfc221.dat", "region": "Gamma",      "band": 36, "s": (-0.3924, +0.1743, +0.8962), "s_xy": 0.4294, "regime": "gauge-dependent subspace"},
]

CAVEATS_AND_OPEN = {
    "parabolic_fit_p2": "Omitted at +2% due to under-resolution (peak_idx = 1).",
    "plane_wave_spinors": "First-order plane-wave estimates from wfc*.dat; no augmentation or overlap corrections.",
    "kramers_vs_branches": (
        "Time-reversal relates S_n(k) = -S_nbar(-k) across opposite momenta. "
        "At Gamma (wfc1, wfc221), opposite vectors reflect degenerate-subspace "
        "gauge freedom, not net spin polarization. Away from Gamma, same-k "
        "contrasts denote opposite-spin split branches."
    ),
    "open_questions": [
        "Complete helical spin winding",
        "Spin-texture evolution across -2% to +1%",
        "Microscopic orbital weights (projwfc.x blocked by zero atomic WF)",
    ],
    "artifact_note": "p2_bands.dat.gnu (0 B) is an early-exit artifact from duplicate adjacent k-point in bands.x.",
}

@dataclass
class EvidenceGate:
    item: str
    status: str

EVIDENCE_GATES = [
    EvidenceGate("Five distinct strain geometries", "Passed"),
    EvidenceGate("K-valley band-pair identification (fixed idx 100)", "Passed"),
    EvidenceGate("Nearly constant vertical asymmetry", "Passed"),
    EvidenceGate("Contrasting Gamma and K energy responses", "Supported"),
    EvidenceGate("In-plane spin character near Gamma at +2%", "Supported"),
    EvidenceGate("Out-of-plane spin character at K at +2%", "Supported"),
    EvidenceGate("Complete helical winding", "Open"),
    EvidenceGate("Spin-texture evolution across all five strains", "Open"),
    EvidenceGate("Microscopic orbital mechanism", "Open"),
]

def to_json_bundle() -> str:
    return json.dumps({
        "constraints": CONSTRAINTS,
        "abstract": ABSTRACT_TEXT,
        "sweep_rows": SWEEP_ROWS,
        "spinor_p2": SPINOR_P2,
        "caveats_and_open": CAVEATS_AND_OPEN,
        "evidence_gates": [asdict(g) for g in EVIDENCE_GATES],
    }, indent=2)
