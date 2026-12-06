"""Report sections 3.2.1 and 3.2.3: surface pressure coefficient and integrated loads."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg


def cp_distribution(raw_row: pd.Series, ref_row: pd.Series, taps: pd.DataFrame) -> dict:
    """Cp on both sides for one run.

    Returns {"suction": DataFrame, "pressure": DataFrame}, each with columns
    tap, x_c, y_c, cp, ordered from the leading edge to the trailing edge.
    """
    q, ps = ref_row["q_inf"], ref_row["ps_inf"]
    out = {}
    for side, chans, tap_ids in (
        ("suction", cfg.SUCTION_CHANNELS, cfg.SUCTION_TAPS),
        ("pressure", cfg.PRESSURE_CHANNELS, cfg.PRESSURE_TAPS),
    ):
        p = raw_row[chans].to_numpy(float)
        geo = taps.loc[chans]
        out[side] = pd.DataFrame(
            {"tap": tap_ids, "x_c": geo["x_c"].to_numpy(), "y_c": geo["y_c"].to_numpy(),
             "cp": (p - ps) / q}
        )
    return out


def _contour(cp: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Closed counter-clockwise contour: TE -> suction side -> LE -> pressure side -> TE."""
    s, p = cp["suction"], cp["pressure"]
    x = np.concatenate([s["x_c"].to_numpy()[::-1], p["x_c"].to_numpy()[1:]])
    y = np.concatenate([s["y_c"].to_numpy()[::-1], p["y_c"].to_numpy()[1:]])
    c = np.concatenate([s["cp"].to_numpy()[::-1], p["cp"].to_numpy()[1:]])
    return x, y, c


def integrate_loads(cp: dict, alpha_deg: float, x_ref: float = cfg.X_REF) -> dict:
    """Trapezoidal integration of Cp around the contour.

    For a counter-clockwise contour the outward normal times ds is (dy, -dx), so
        c_n =  sum(Cp dx)          (normal force, positive "up" in body axes)
        c_a = -sum(Cp dy)          (axial force, positive towards the TE)
        c_m = sum(-(x-x_ref) dCn + y dCa)   (nose-up positive)
    """
    x, y, c = _contour(cp)
    dx, dy = np.diff(x), np.diff(y)
    cm_mid = 0.5 * (c[1:] + c[:-1])
    xm, ym = 0.5 * (x[1:] + x[:-1]), 0.5 * (y[1:] + y[:-1])
    dcn = cm_mid * dx
    dca = -cm_mid * dy
    cn, ca = dcn.sum(), dca.sum()
    cm_ref = np.sum(-(xm - x_ref) * dcn + ym * dca)
    cm_le = np.sum(-xm * dcn + ym * dca)
    a = np.radians(alpha_deg)
    cl = cn * np.cos(a) - ca * np.sin(a)
    cd = cn * np.sin(a) + ca * np.cos(a)
    x_cp = -cm_le / cn if abs(cn) > 1e-6 else np.nan   # centre of pressure, x/c
    return {"cn": cn, "ca": ca, "cl": cl, "cd_p": cd, "cm": cm_ref, "cm_le": cm_le, "x_cp": x_cp}


def thickness_ratio(airfoil: pd.DataFrame) -> float:
    """Max t/c from a Selig-format contour (TE -> upper -> LE -> lower -> TE)."""
    i_le = int(airfoil.x_c.values.argmin())
    up = airfoil.iloc[: i_le + 1].sort_values("x_c")
    lo = airfoil.iloc[i_le:].sort_values("x_c")
    xs = np.linspace(0.0, 1.0, 1001)
    return float(np.max(np.interp(xs, up.x_c, up.y_c) - np.interp(xs, lo.x_c, lo.y_c)))
