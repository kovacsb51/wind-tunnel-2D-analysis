"""Report section 3.2.2 figures, built only from wake rake data.

* wake_profiles_alpha   : U/U_inf across the rake for pre-stall and stall/post-stall angles
* wake_static_pressure  : static-pressure coefficient across the rake (static tubes)
* wake_blockage_summary : velocity outside the wake vs alpha, and wake deficit/width vs alpha
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .plotting import _save

PRE_STALL = [-6, -2, 0, 4, 8, 11]
STALL = [12, 13, 14, 14.5, 15]
STATIC_ALPHAS = [-6, 0, 8, 12, 15]
EDGE_MM = 25.0   # tubes within this distance of the rake ends count as "outside the wake"


def _pick(res, a, sweep="up"):
    sel = res[(res.sweep == sweep) & np.isclose(res.alpha_deg, a)]
    return None if sel.empty else int(sel.index[0])


def plot_profiles(profiles: dict, res: pd.DataFrame):
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 4.6), sharey=True)
    for ax, alphas, title in ((axs[0], PRE_STALL, "Attached flow"), (axs[1], STALL, "Around and beyond stall")):
        cmap = plt.get_cmap("viridis")
        for k, a in enumerate(alphas):
            i = _pick(res, a)
            if i is None or i not in profiles:
                continue
            p = profiles[i].sort_values("y_m")
            # The rake was re-positioned for each angle to keep the wake in the middle,
            # so the absolute rake position is not comparable between runs: centre each
            # profile on its own wake (deficit-weighted centroid).
            y = p.y_m.to_numpy() * 1000
            deficit = np.clip(1 - p.U_over_Uinf.to_numpy(), 0, None)
            y0 = (y * deficit).sum() / deficit.sum()
            ax.plot(p.U_over_Uinf, y - y0, "-o", ms=3, color=cmap(k / max(1, len(alphas) - 1)),
                    label=f"$\\alpha$ = {a:g}°")
        ax.axvline(1.0, color="k", lw=0.8, ls="--")
        ax.set_xlabel("$U/U_\\infty$ [-]")
        ax.set_title(title, fontsize=9)
        ax.legend(fontsize=8, loc="lower left")
    axs[0].set_ylabel("$y - y_{wake}$ [mm]")
    _save(fig, "wake_profiles_alpha")


def _wake_centre_mm(p: pd.DataFrame) -> float:
    y = p.y_m.to_numpy() * 1000
    deficit = np.clip(1 - p.U_over_Uinf.to_numpy(), 0, None)
    return float((y * deficit).sum() / deficit.sum())


def plot_static(statics: dict, res: pd.DataFrame, profiles: dict):
    fig, ax = plt.subplots(figsize=(5.5, 4.6))
    for a in STATIC_ALPHAS:
        i = _pick(res, a)
        if i is None or i not in statics:
            continue
        s = statics[i].sort_values("y_m")
        y0 = _wake_centre_mm(profiles[i])   # same centring as the velocity profiles
        ax.plot(s.cp_s, s.y_m * 1000 - y0, "-s", ms=4, label=f"$\\alpha$ = {a:g}°")
    ax.axvline(0.0, color="k", lw=0.8, ls="--")
    ax.set_xlabel("$C_{p,s} = (p_s - p_\\infty)/q_\\infty$ [-]")
    ax.set_ylabel("$y - y_{wake}$ [mm]")
    ax.legend(fontsize=8)
    _save(fig, "wake_static_pressure")


def summary_table(profiles: dict, res: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for i, p in profiles.items():
        p = p.sort_values("y_m")
        y = p.y_m.to_numpy() * 1000
        u = p.U_over_Uinf.to_numpy()
        edge = (y <= y.min() + EDGE_MM) | (y >= y.max() - EDGE_MM)
        deficit = np.clip(1 - u, 0, None)
        # wake = contiguous region around the minimum where the deficit (w.r.t. the outer flow)
        # exceeds 10 % of its peak value
        u_e = u[edge].mean()
        thr = u_e - 0.1 * (u_e - u.min())
        k0 = int(u.argmin()); lo = hi = k0
        while lo > 0 and u[lo - 1] < thr:
            lo -= 1
        while hi < len(u) - 1 and u[hi + 1] < thr:
            hi += 1
        in_wake = np.zeros_like(u, bool); in_wake[lo:hi + 1] = True
        rows.append({
            "run": res.at[i, "run"], "alpha_deg": res.at[i, "alpha_deg"], "sweep": res.at[i, "sweep"],
            "U_edge_over_Uinf": u[edge].mean(),
            "U_min_over_Uinf": u.min(),
            # rake was re-positioned per run, so this is only the wake position ON the rake
            "wake_centre_on_rake_mm": float((y * deficit).sum() / deficit.sum()) if deficit.sum() > 0 else np.nan,
            "wake_width_mm": float(y[in_wake].max() - y[in_wake].min()) if in_wake.sum() > 1 else np.nan,
            "cd_wake": res.at[i, "cd_wake"],
        })
    return pd.DataFrame(rows).sort_values("run")


def plot_summary(tab: pd.DataFrame):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    for sweep, style in (("up", dict(marker="o", ls="-")), ("down", dict(marker="o", ls="--", mfc="none"))):
        d = tab[tab.sweep == sweep]
        suffix = "" if sweep == "up" else " (decreasing $\\alpha$)"
        axs[0].plot(d.alpha_deg, d.U_edge_over_Uinf, color="C0", label="outside the wake" + suffix, **style)
        axs[0].plot(d.alpha_deg, d.U_min_over_Uinf, color="C3", label="wake centre (minimum)" + suffix, **style)
        axs[1].plot(d.alpha_deg, d.wake_width_mm, color="C2", label="wake width" + suffix, **style)
    axs[0].axhline(1.0, color="k", lw=0.8, ls="--")
    axs[0].set_xlabel("$\\alpha$ [°]"); axs[0].set_ylabel("$U/U_\\infty$ [-]"); axs[0].legend(fontsize=7)
    axs[1].set_xlabel("$\\alpha$ [°]"); axs[1].set_ylabel("wake width [mm]"); axs[1].legend(fontsize=7)
    _save(fig, "wake_blockage_summary")


def make_all(profiles: dict, statics: dict, res: pd.DataFrame, table_dir) -> pd.DataFrame:
    plot_profiles(profiles, res)
    plot_static(statics, res, profiles)
    tab = summary_table(profiles, res)
    plot_summary(tab)
    tab.to_csv(table_dir / "wake_summary.csv", index=False, float_format="%.5g")
    return tab
