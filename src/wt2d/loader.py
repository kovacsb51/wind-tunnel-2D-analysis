"""Read the raw tunnel file and the geometry tables."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfg


def load_raw(path: Path = cfg.RAW_FILE) -> pd.DataFrame:
    """Load raw_2D_Data.txt (tab/space separated, second line holds units).

    Adds:
      * ``p_bar_pa``  barometric pressure in Pa (the file stores hPa)
      * ``T_K``       temperature in K
      * ``sweep``     "up" until the maximum angle is reached, "down" afterwards
                      (the run goes -10 -> 15 deg and back to 8 deg: hysteresis)
    """
    df = pd.read_csv(path, sep=r"\s+", skiprows=[1], engine="python").copy()
    df["p_bar_pa"] = df["P_bar"] * cfg.P_BAR_TO_PA
    df["T_K"] = df["T"] + 273.15
    i_max = int(df["Alpha"].values.argmax())
    df["sweep"] = np.where(np.arange(len(df)) <= i_max, "up", "down")
    return df


def load_taps(path: Path = cfg.TAPS_FILE) -> pd.DataFrame:
    """Tap coordinates indexed by software channel (P001..P049): columns x_c, y_c."""
    return pd.read_csv(path, comment="#").set_index("channel")


def load_rake(path: Path = cfg.RAKE_FILE) -> pd.DataFrame:
    """Columns: kind ('total'|'static'), channel, y_mm."""
    return pd.read_csv(path, comment="#")


def load_airfoil(path: Path = cfg.AIRFOIL_FILE) -> pd.DataFrame:
    """Selig-format coordinate file (name on line 1, then x y)."""
    return pd.read_csv(path, sep=r"\s+", skiprows=1, names=["x_c", "y_c"], engine="python")
