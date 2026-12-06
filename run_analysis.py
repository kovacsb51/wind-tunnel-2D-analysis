"""Run the full 2D analysis: python run_analysis.py

Writes tables to results/tables and figures to results/figures.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import pandas as pd  # noqa: E402

from wt2d import config as cfg  # noqa: E402
from wt2d import corrections, loader, plotting, reference, surface, wake, wake_figures  # noqa: E402

CP_ALPHAS = [-6, -2, 0, 4, 8, 11, 14, 15]        # angles shown in the Cp figure
WAKE_ALPHAS = [-6, 0, 4, 8, 12, 15]              # angles shown in the wake figure


def main() -> None:
    raw = loader.load_raw()
    raw = raw[~raw.Run_nr.isin(cfg.EXCLUDE_RUNS)]
    taps = loader.load_taps()
    rake = loader.load_rake()
    airfoil = loader.load_airfoil()

    ref = reference.reference_conditions(raw)

    rows, cp_by_run, wake_by_run, static_by_run = [], {}, {}, {}
    for i in raw.index:
        cp = surface.cp_distribution(raw.loc[i], ref.loc[i], taps)
        loads = surface.integrate_loads(cp, raw.at[i, "Alpha"])
        cp_by_run[i] = cp
        if raw.at[i, "Run_nr"] in cfg.EXCLUDE_WAKE_RUNS:
            wd = dict.fromkeys(["D_wake", "cd_wake", "cd_wake_momentum", "cd_wake_pressure"], float("nan"))
        else:
            prof = wake.wake_profile(raw.loc[i], ref.loc[i], rake)
            wd = wake.wake_drag(prof, ref.loc[i])
            wake_by_run[i] = prof
            static_by_run[i] = wake.static_profile(raw.loc[i], ref.loc[i], rake)
        rows.append({**loads, **wd})

    res = pd.concat([ref, pd.DataFrame(rows, index=raw.index)], axis=1)

    t_c = cfg.MAX_THICKNESS_RATIO or surface.thickness_ratio(airfoil)
    res = corrections.apply_corrections(res, cd_col="cd_wake", t_c=t_c)

    # ---- tables -------------------------------------------------------
    cfg.TABLE_DIR.mkdir(parents=True, exist_ok=True)
    res.to_csv(cfg.TABLE_DIR / "results_all_runs.csv", index=False, float_format="%.6g")
    ref.to_csv(cfg.TABLE_DIR / "reference_conditions.csv", index=False, float_format="%.6g")
    cp_long = pd.concat(
        [pd.concat([d.assign(side=s) for s, d in cp.items()]).assign(run=raw.at[i, "Run_nr"], alpha_deg=raw.at[i, "Alpha"])
         for i, cp in cp_by_run.items()]
    )
    cp_long.to_csv(cfg.TABLE_DIR / "cp_all_runs.csv", index=False, float_format="%.6g")
    wk_long = pd.concat(
        [p.assign(run=raw.at[i, "Run_nr"], alpha_deg=raw.at[i, "Alpha"]) for i, p in wake_by_run.items()]
    )
    wk_long.to_csv(cfg.TABLE_DIR / "wake_profiles_all_runs.csv", index=False, float_format="%.6g")

    # ---- figures ------------------------------------------------------
    plotting.plot_geometry(taps, airfoil)
    plotting.plot_cp(cp_by_run, CP_ALPHAS, res)
    plotting.plot_wake(wake_by_run, WAKE_ALPHAS, res)
    plotting.plot_coefficients(res)
    plotting.plot_corrections(res)
    wake_tab = wake_figures.make_all(wake_by_run, static_by_run, res, cfg.TABLE_DIR)

    # ---- console summary ---------------------------------------------
    print("Ambient / reference (mean over runs)")
    print(f"  rho   = {res.rho.mean():.4f} kg/m^3   (file value {res.rho_file.mean():.3f})")
    print(f"  mu    = {res.mu.mean():.4e} Pa s")
    print(f"  q_inf = {res.q_inf.mean():.1f} Pa,  U_inf = {res.U_inf.mean():.2f} m/s,  Re = {res.Re.mean():.3e}")
    print(f"  p_s,inf (eq.4, gauge) = {res.ps_inf.mean():.1f} Pa  vs measured ps channel = {res.ps_measured.mean():.1f} Pa")
    print(f"  t/c used for blockage = {t_c:.3f}")
    cols = ["run", "alpha_deg", "sweep", "cl", "cd_p", "cd_wake", "cm", "x_cp", "alpha_corr", "cl_corr", "cd_corr"]
    print()
    print(res[cols].round(4).to_string(index=False))
    print(f"\nTables  -> {cfg.TABLE_DIR}\nFigures -> {cfg.FIG_DIR}")


if __name__ == "__main__":
    main()
