"""Report section 3.1: ambient conditions and reference speed."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg


def air_density(p_pa, T_K):
    """Ideal gas law, eq. (1): rho = M p / (R T)."""
    return cfg.M_AIR * p_pa / (cfg.R_UNIVERSAL * T_K)


def sutherland_viscosity(T_K):
    """Sutherland's law, eq. (2)."""
    return cfg.MU0 * (T_K / cfg.T0_SUTH) ** 1.5 * (cfg.T0_SUTH + cfg.S_SUTH) / (T_K + cfg.S_SUTH)


def q_from_delta_pb(dpb):
    """Calibration polynomial, eq. (3)."""
    a0, a1, a2 = cfg.CALIB
    return a0 + a1 * dpb + a2 * dpb**2


def reference_conditions(raw: pd.DataFrame, chord: float = cfg.CHORD) -> pd.DataFrame:
    """Per run: rho, mu, q_inf, p_t,inf, p_s,inf (eq. 4), U_inf, Re.

    Pressures from the scanners are gauge values relative to the scanner
    reference; p_s,inf is computed in that same gauge frame so it can be
    compared directly with the measured reference static channel (P110).
    """
    out = pd.DataFrame(index=raw.index)
    out["run"] = raw["Run_nr"]
    out["alpha_deg"] = raw["Alpha"]
    out["sweep"] = raw["sweep"]
    out["T_K"] = raw["T_K"]
    out["p_bar_pa"] = raw["p_bar_pa"]
    out["rho"] = air_density(raw["p_bar_pa"], raw["T_K"])
    out["rho_file"] = raw["rho"]
    out["mu"] = sutherland_viscosity(raw["T_K"])
    out["delta_pb"] = raw["Delta_Pb"]
    out["q_inf"] = q_from_delta_pb(raw["Delta_Pb"])
    out["pt_inf"] = raw[cfg.PT_REF_CHANNEL]                 # gauge
    out["ps_inf"] = out["pt_inf"] - out["q_inf"]            # eq. (4), gauge
    out["ps_measured"] = raw[cfg.PS_REF_CHANNEL]            # gauge, for comparison
    out["U_inf"] = np.sqrt(2.0 * (out["pt_inf"] - out["ps_inf"]) / out["rho"])  # Bernoulli
    out["Re"] = out["rho"] * out["U_inf"] * chord / out["mu"]
    return out
