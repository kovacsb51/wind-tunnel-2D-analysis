"""Report section 3.2.4: 2D closed-test-section corrections (Barlow, Rae & Pope / Allen & Vincenti).

    sigma  = (pi^2/48) (c/h)^2                      streamline curvature (lift interference)
    eps_sb = K1 * V_model / C^1.5,  V_model ≈ 0.7 t c^2 b, C = h b   solid (model) blockage
    eps_wb = (c / 2h) * cd_u                          wake blockage
    eps    = eps_sb + eps_wb

    alpha  = alpha_u + (57.3 sigma / 2pi) (cl_u + 4 cm_c/4,u)
    cl     = cl_u (1 - sigma - 2 eps)
    cm_c/4 = cm_u (1 - 2 eps) + sigma cl / 4
    cd     = cd_u (1 - 3 eps_sb - 2 eps_wb)
    q      = q_u (1 + eps)^2,  U = U_u (1 + eps)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg


def apply_corrections(df: pd.DataFrame, cd_col: str, t_c: float,
                      chord: float = cfg.CHORD, h: float = cfg.TUNNEL_HEIGHT) -> pd.DataFrame:
    out = df.copy()
    sigma = np.pi**2 / 48.0 * (chord / h) ** 2
    b = cfg.MODEL_SPAN
    volume = 0.7 * t_c * chord**2 * b    # model volume (m^3)
    eps_sb = cfg.K1_SOLID_BLOCKAGE * volume / (h * b) ** 1.5
    eps_wb = chord / (2.0 * h) * out[cd_col]
    eps = eps_sb + eps_wb

    out["sigma"] = sigma
    out["eps_sb"] = eps_sb
    out["eps_wb"] = eps_wb
    out["alpha_corr"] = out["alpha_deg"] + 57.3 * sigma / (2 * np.pi) * (out["cl"] + 4 * out["cm"])
    out["cl_corr"] = out["cl"] * (1 - sigma - 2 * eps)
    out["cm_corr"] = out["cm"] * (1 - 2 * eps) + sigma * out["cl_corr"] / 4
    out["cd_corr"] = out[cd_col] * (1 - 3 * eps_sb - 2 * eps_wb)
    out["U_inf_corr"] = out["U_inf"] * (1 + eps)
    # Split of the lift correction into its sources (for the "contribution" plot)
    out["dcl_streamline"] = -out["cl"] * sigma
    out["dcl_solid"] = -out["cl"] * 2 * eps_sb
    out["dcl_wake"] = -out["cl"] * 2 * eps_wb
    return out
