"""Report-ready figures. Every function saves a PNG (and PDF) into results/figures."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import config as cfg

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 300, "font.size": 10,
    "axes.grid": True, "grid.alpha": 0.3, "legend.frameon": False,
    "lines.markersize": 4,
})

UP = dict(marker="o", linestyle="-")
DOWN = dict(marker="o", linestyle="--", markerfacecolor="none")


def _save(fig, name: str, fig_dir: Path = cfg.FIG_DIR):
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(fig_dir / f"{name}.png", bbox_inches="tight")
    fig.savefig(fig_dir / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def _by_sweep(ax, df, x, y, label, color=None):
    for sweep, style in (("up", UP), ("down", DOWN)):
        # connect points in measurement order (i.e. along alpha), never sorted by the x-quantity
        d = df[df.sweep == sweep].dropna(subset=[x, y]).sort_values("run")
        if d.empty:
            continue
        lab = label if sweep == "up" else f"{label} (decreasing $\\alpha$)"
        ax.plot(d[x], d[y], color=color, label=lab, **style)


def plot_cp(cp_by_run: dict, alphas_to_show, results: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    cmap = plt.get_cmap("viridis")
    for k, a in enumerate(alphas_to_show):
        sel = results[(results.sweep == "up") & np.isclose(results.alpha_deg, a)]
        if sel.empty:
            continue
        cp = cp_by_run[int(sel.index[0])]
        col = cmap(k / max(1, len(alphas_to_show) - 1))
        ax.plot(cp["suction"].x_c, cp["suction"].cp, "-o", color=col, label=f"$\\alpha$ = {a:g}°")
        ax.plot(cp["pressure"].x_c, cp["pressure"].cp, "--s", color=col, markerfacecolor="none")
    ax.invert_yaxis()
    ax.set_xlabel("$x/c$ [-]")
    ax.set_ylabel("$C_p$ [-]")
    ax.set_title("Surface pressure (solid: suction side, dashed: pressure side)", fontsize=9)
    ax.legend(ncol=2, fontsize=8)
    _save(fig, "cp_distributions")


def plot_wake(profiles: dict, alphas_to_show, results: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    for a in alphas_to_show:
        sel = results[(results.sweep == "up") & np.isclose(results.alpha_deg, a)]
        if sel.empty or int(sel.index[0]) not in profiles:
            continue
        p = profiles[int(sel.index[0])]
        ax.plot(p.U_over_Uinf, p.y_m * 1000, "-o", label=f"$\\alpha$ = {a:g}°")
    ax.set_xlabel("$U/U_\\infty$ [-]")
    ax.set_ylabel("$y$ [mm]")
    ax.legend(fontsize=8)
    _save(fig, "wake_profiles")


def plot_coefficients(res: pd.DataFrame):
    # Cl - alpha
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    _by_sweep(ax, res, "alpha_deg", "cl", "$C_l$ (pressure taps)")
    ax.set_xlabel("$\\alpha$ [°]"); ax.set_ylabel("$C_l$ [-]")
    ax.legend(fontsize=8)
    _save(fig, "cl_alpha")

    # Cd - alpha: pressure vs wake
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    _by_sweep(ax, res, "alpha_deg", "cd_p", "$C_d$ surface pressure", color="C0")
    _by_sweep(ax, res, "alpha_deg", "cd_wake", "$C_d$ wake rake", color="C1")
    ax.set_xlabel("$\\alpha$ [°]"); ax.set_ylabel("$C_d$ [-]")
    ax.legend(fontsize=8)
    _save(fig, "cd_alpha")

    # Drag polar
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    _by_sweep(ax, res, "cd_wake", "cl", "wake rake", color="C1")
    _by_sweep(ax, res, "cd_p", "cl", "surface pressure", color="C0")
    ax.set_xlabel("$C_d$ [-]"); ax.set_ylabel("$C_l$ [-]")
    ax.legend(fontsize=8)
    _save(fig, "drag_polar")

    # Cm and centre of pressure
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.8))
    _by_sweep(a1, res, "alpha_deg", "cm", "$C_{m,c/4}$")
    a1.set_xlabel("$\\alpha$ [°]"); a1.set_ylabel("$C_{m,c/4}$ [-]"); a1.legend(fontsize=8)
    # x_cp = -Cm_le/Cn blows up as Cn -> 0, so leave out |Cl| < 0.1 and draw the
    # negative- and positive-lift branches as separate lines (no line across Cl = 0).
    ok = res[res.cl.abs() > 0.1]
    for branch, lab in ((ok[ok.cl < 0], "$x_{cp}/c$ ($C_l<0$)"), (ok[ok.cl > 0], "$x_{cp}/c$ ($C_l>0$)")):
        _by_sweep(a2, branch, "alpha_deg", "x_cp", lab, color="C0" if "<" in lab else "C1")
    a2.set_xlabel("$\\alpha$ [°]"); a2.set_ylabel("$x_{cp}/c$ [-]")
    lo, hi = ok.x_cp.min(), ok.x_cp.max()
    pad = 0.05 * (hi - lo)
    a2.set_ylim(lo - pad, hi + pad); a2.legend(fontsize=8)
    _save(fig, "cm_xcp_alpha")


def plot_corrections(res: pd.DataFrame):
    up = res[res.sweep == "up"].sort_values("alpha_deg")
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
    axs[0].plot(up.alpha_deg, up.cl, "-o", label="uncorrected")
    axs[0].plot(up.alpha_corr, up.cl_corr, "-s", label="corrected")
    axs[0].set_xlabel("$\\alpha$ [°]"); axs[0].set_ylabel("$C_l$ [-]")
    axs[1].plot(up.alpha_deg, up.cd_wake, "-o", label="uncorrected")
    axs[1].plot(up.alpha_corr, up.cd_corr, "-s", label="corrected")
    axs[1].set_xlabel("$\\alpha$ [°]"); axs[1].set_ylabel("$C_d$ (wake) [-]")
    axs[2].plot(up.alpha_deg, up.cm, "-o", label="uncorrected")
    axs[2].plot(up.alpha_corr, up.cm_corr, "-s", label="corrected")
    axs[2].set_xlabel("$\\alpha$ [°]"); axs[2].set_ylabel("$C_{m,c/4}$ [-]")
    for a in axs:
        a.legend(fontsize=8)
    _save(fig, "raw_vs_corrected")

    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    ax.plot(up.alpha_deg, up.dcl_streamline, "-o", label="streamline curvature ($\\sigma$)")
    ax.plot(up.alpha_deg, up.dcl_solid, "-s", label="solid blockage ($2\\varepsilon_{sb}$)")
    ax.plot(up.alpha_deg, up.dcl_wake, "-^", label="wake blockage ($2\\varepsilon_{wb}$)")
    ax.set_xlabel("$\\alpha$ [°]"); ax.set_ylabel("$\\Delta C_l$ [-]")
    ax.legend(fontsize=8)
    _save(fig, "correction_contributions")


def plot_geometry(taps: pd.DataFrame, airfoil: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(7, 3.0))
    ax.plot(airfoil.x_c, airfoil.y_c, "-", color="0.6", lw=1, label="SD6060 contour")
    ax.plot(taps.loc[cfg.SUCTION_CHANNELS].x_c, taps.loc[cfg.SUCTION_CHANNELS].y_c, "o", label="suction side taps")
    ax.plot(taps.loc[cfg.PRESSURE_CHANNELS].x_c, taps.loc[cfg.PRESSURE_CHANNELS].y_c, "s", label="pressure side taps")
    ax.set_aspect("equal"); ax.set_xlabel("$x/c$ [-]"); ax.set_ylabel("$y/c$ [-]")
    # legend outside the axes (below the x label) so it never covers the contour
    ax.legend(fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.02))
    _save(fig, "tap_geometry")
