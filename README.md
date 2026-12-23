Janus MoSSe Strain-Dependent Decoupling Notes (notes_py)
========================================================

Overview
This directory contains a self-contained, non-LaTeX Python record of the
audited biaxial strain sweep (-2% to +2%) and +2% (strain_p2) plane-wave
spinor checks for monolayer Janus MoSSe. No additional DFT computations are
included or requested.

Contents
- mosse_notes.py              : Single source of truth for sweep rows,
                                strain_p2 spinors, evidence gates, caveats,
                                and project constraints.
- export_mosse_notes.py       : Prints plain-text summary and writes JSON/CSV
                                exports.
- plot_mosse_notes.py         : Generates the 4-panel diagnostic figure
                                (matplotlib/numpy, TeX/LaTeX disabled).
- validate_mosse_exports.py   : Verifies JSON and CSV exports against
                                mosse_notes.py schemas and tolerances.
- mosse_notes_bundle.json     : Full structured export of notes and gates.
- sweep_audited_notes.csv     : Five-point strain sweep (-2% to +2%).
- strain_p2_spinors_notes.csv : Spinor expectation values for bands 35 and 36
                                across wfc*.dat files at +2% strain.
- mosse_sweep_and_p2_spinors.png : 200-DPI diagnostic figure.
- SHA256SUMS.txt              : SHA-256 checksums for the 8 core files above.

Key Findings & Caveats
- Under -2% to +2% biaxial strain, vertical asymmetry stays nearly constant
  (+0.177 to +0.181 A) while the dipole rises monotonically (0.1746 to
  0.1813 D).
- Grid-extracted Gamma Rashba energy drops 96.3% (10.691 to 0.391 meV);
  strain_p2 parabolic fit is omitted due to under-resolution.
- Fixed-index 100 K-valley splitting (bands 35-36) shifts by +8.422 meV
  (163.526 to 171.948 meV).
- Spinors at +2% are first-order plane-wave estimates (no augmentation or
  overlap corrections). Gamma visits (wfc1, wfc221) reflect gauge-dependent
  subspaces; non-Gamma contrasts represent opposite-spin branches.
- p2_bands.dat.gnu (0 B) is a bands.x early-exit artifact from a duplicate
  adjacent k-point, not a data corruption event.

Scope & Open Questions
- ~/janus_mosse/pseudo_scalar/ remains read-only and untouched.
- ~/RuO2_Spintronics remains on HOLD.
- Open questions: complete helical winding, multi-strain spin-texture
  evolution (-2% to +1%), and microscopic orbital weights.

Reproduction
python3 -m py_compile mosse_notes.py export_mosse_notes.py plot_mosse_notes.py validate_mosse_exports.py
python3 export_mosse_notes.py
python3 validate_mosse_exports.py
python3 plot_mosse_notes.py
shasum -a 256 -c SHA256SUMS.txt

### Archive Record (`mosse-notes-v1.0.0`)
- **GitHub Release:** https://github.com/surajsteller5-afk/janus-mosse-notes-py/releases/tag/mosse-notes-v1.0.0
- **Tag / Commit:** `mosse-notes-v1.0.0` (`cc0bd78e...` -> `baab9e3b...`, `HEAD` at `36f73ae`)
- **Zenodo DOI:** `10.5281/zenodo.<PENDING>` (URL: `https://doi.org/10.5281/zenodo.<PENDING>`)
- **License / Date:** CC-BY-4.0, 2026-12-23
- **Integrity:** Verified via `SHA256SUMS.txt` (8 core artifacts)
