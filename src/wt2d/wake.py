"""Report section 3.2.2 and wake-rake drag (eq. 5)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg


def wake_profile(raw_row: pd.Series, ref_row: pd.Series, rake: pd.DataFrame) -> pd.DataFrame:
    """Velocity profile behind the model for one run.

    The static pressure at each total tube is interpolated linearly from the
    12 static tubes. U(y) = sqrt(2 (pt(y) - ps(y)) / rho).
    """
    tot = rake[rake.kind == "total"]
    sta = rake[rake.kind == "static"]
    y_t = tot.y_mm.to_numpy() / 1000.0
    y_s = sta.y_mm.to_numpy() / 1000.0
    pt = raw_row[tot.channel].to_numpy(float)
    ps_tubes = raw_row[sta.channel].to_numpy(float)
    order = np.argsort(y_s)
    ps = np.interp(y_t, y_s[order], ps_tubes[order])
    rho = ref_row["rho"]
    U = np.sqrt(np.clip(2.0 * (pt - ps) / rho, 0.0, None))
    return pd.DataFrame({"y_m": y_t, "pt": pt, "ps": ps, "U": U, "U_over_Uinf": U / ref_row["U_inf"]})


def static_profile(raw_row: pd.Series, ref_row: pd.Series, rake: pd.DataFrame) -> pd.DataFrame:
    """Static pressure measured by the 12 static rake tubes, as Cp_s = (p_s(y) - p_inf) / q_inf."""
    sta = rake[rake.kind == "static"]
    ps = raw_row[sta.channel].to_numpy(float)
    return pd.DataFrame({"y_m": sta.y_mm.to_numpy() / 1000.0, "ps": ps,
                         "cp_s": (ps - ref_row["ps_inf"]) / ref_row["q_inf"]})


def wake_drag(profile: pd.DataFrame, ref_row: pd.Series) -> dict:
    """D' = rho ∫(U∞-U)U dy + ∫(p∞-p) dy   (velocity-fluctuation term neglected)."""
    rho, U_inf, q = ref_row["rho"], ref_row["U_inf"], ref_row["q_inf"]
    p_inf = ref_row["ps_inf"]
    prof = profile.sort_values("y_m")
    y = prof.y_m.to_numpy()
    U = prof.U.to_numpy()
    mom = rho * np.trapezoid((U_inf - U) * U, y)
    prs = np.trapezoid(p_inf - prof.ps.to_numpy(), y)
    D = mom + prs
    c = cfg.CHORD
    return {"D_wake": D, "cd_wake": D / (q * c),
            "cd_wake_momentum": mom / (q * c), "cd_wake_pressure": prs / (q * c)}
