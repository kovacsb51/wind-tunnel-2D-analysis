# AE2130-II Low-speed wind tunnel test: 2D aerofoil processing

Processes `data/raw_2D_Data.txt` into everything section 3.1 and 3.2 of the report asks for
(AE2130-II report assignment).

## Run it

Open this folder in VS Code (File > Open Folder), then press **F5** and pick
**"Run full 2D analysis"**. Or from a terminal in this folder:

```powershell
python run_analysis.py
```

You need Python 3.11+ with numpy, pandas and matplotlib. If you don't have them, either
`pip install -r requirements.txt` or use an isolated environment:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## What it computes

| Report item | Where | Output |
|---|---|---|
| 3.1 density (ideal gas), viscosity (Sutherland), q∞ (calibration eq. 3), p∞ = pt − q∞ (eq. 4), U∞, Re | `src/wt2d/reference.py` | `results/tables/reference_conditions.csv` |
| 3.2.1 Cp on both surfaces | `src/wt2d/surface.py` | `cp_distributions.png`, `cp_all_runs.csv` |
| 3.2.2 wake velocity profiles | `src/wt2d/wake.py` | `wake_profiles.png`, `wake_profiles_all_runs.csv` |
| 3.2.3 Cl, Cd (pressure), Cm c/4, centre of pressure | `src/wt2d/surface.py` | `cl_alpha.png`, `cm_xcp_alpha.png` |
| 3.2.3 Cd from wake rake, eq. 5 (momentum + static-pressure term) | `src/wt2d/wake.py` | `cd_alpha.png`, `drag_polar.png` |
| 3.2.4 corrections (streamline curvature, solid + wake blockage) | `src/wt2d/corrections.py` | `raw_vs_corrected.png`, `correction_contributions.png` |

All per-run numbers are in `results/tables/results_all_runs.csv`. Runs 33–45 are the decreasing-α
sweep after stall, so the plots draw them dashed with open markers (hysteresis).
Every figure is saved as PNG and PDF.

## Channel map

Taken from the channel sheet photographed at the test (`docs/channel_map_photo.jpg`) and coded in
`src/wt2d/config.py`:

* P001 = tap 1 (LE), P002–P024 = taps 24–46 (suction side), P025 = tap 47 (TE)
* P026 = tap 1 (LE), P027–P048 = taps 2–23 (pressure side), P049 = TE duplicate
* P050–P096 = wake rake total tubes 1–47, P097 = reference total pressure pt
* P098–P109 = wake rake static tubes 1–12, P110 = reference static pressure ps

`P_bar` in the file is in hPa (≈1024), even though the header says Pa.

## Geometry and tunnel values

* `data/geometry/pressure_taps.csv` and `wake_rake.csv` are generated from
  `docs/SLT practical coordinates.xlsx` with `python tools/import_geometry.py "docs/SLT practical coordinates.xlsx"`.
* `data/geometry/SD6060-104-88_180.dat` is the model contour (t/c = 0.104, used for solid blockage).
* `src/wt2d/config.py`, from the manual (`docs/manual_v1.6.pdf`, ch. 3): chord 0.160 m, model span
  0.400 m, SLT test section 0.9 m wide × 0.6 m high. The model stands vertically, so the 0.9 m width
  is the wall distance used in the corrections (`TUNNEL_HEIGHT`). Change it there if your supervisor
  says otherwise.

## Things to look at in the data

* Run 45 (α = 8°, decreasing sweep): the wake rake was not positioned correctly, so its wake data are
  **excluded** (`EXCLUDE_WAKE_RUNS` in `src/wt2d/config.py`). Its surface pressures are kept. To drop a
  run from everything, add it to `EXCLUDE_RUNS`. The raw data file itself is left untouched.
* At moderate and high α the surface-pressure Cd is higher than the wake Cd. With only a few taps
  around the leading-edge suction peak, the integrated axial force is sensitive to tap spacing.
  This is worth a sentence in the "compare pressure and wake drag" discussion.

> **Note:** the `docs/` folder (lab manual, assignment PDF, coordinate spreadsheet, channel map photo)
> is course material and is not included in this repository. Everything needed to run the analysis
> is in `data/`.

## Layout

```
data/            raw data + geometry tables
docs/            assignment PDF, lab manual, coordinate spreadsheet, channel map photo
src/wt2d/        config, loader, reference, surface, wake, corrections, plotting
tools/           geometry importer (xlsx -> csv)
run_analysis.py  entry point
results/         generated tables and figures (safe to delete)
```
