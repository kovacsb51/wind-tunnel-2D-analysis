"""Constants, file paths and the measurement channel map for the AE2130-II 2D test.

Everything that depends on the lab manual (model chord, tap coordinates, wake
rake tube positions, tunnel size) lives here or in data/geometry/*.csv, so the
analysis code never has to change when you plug in the real values.
"""
from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RAW_FILE = DATA_DIR / "raw_2D_Data.txt"
TAPS_FILE = DATA_DIR / "geometry" / "pressure_taps.csv"
RAKE_FILE = DATA_DIR / "geometry" / "wake_rake.csv"
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"
TABLE_DIR = RESULTS_DIR / "tables"

# --------------------------------------------------------------------------
# Physical constants (report section 3.1)
# --------------------------------------------------------------------------
M_AIR = 0.0289644        # kg/mol, molar mass of dry air
R_UNIVERSAL = 8.314462   # J/(mol K)
MU0 = 1.716e-5           # kg/(m s), Sutherland reference viscosity
T0_SUTH = 273.15         # K
S_SUTH = 110.4           # K

# q_inf = a0 + a1*dPb + a2*dPb^2   (eq. 3 of the report instructions)
CALIB = (0.211804, 1.928442, 1.879374e-4)

# P_bar in the raw file is written in hPa (≈1024), despite the "Pa" header.
P_BAR_TO_PA = 100.0

# --------------------------------------------------------------------------
# Model and tunnel geometry (manual v1.6, ch. 3: SLT tunnel, fig. 3.2b)
# --------------------------------------------------------------------------
AIRFOIL_FILE = DATA_DIR / "geometry" / "SD6060-104-88_180.dat"
CHORD = 0.160            # m   SD6060 model chord
MODEL_SPAN = 0.400       # m   model span between floor and end plate (S = 0.064 m^2)
# Test section is 0.9 m wide x 0.6 m high x 1.8 m long. The 2D model stands
# vertically on the turntable, so the lift acts horizontally and the wall
# distance that matters for lift interference/blockage is the 0.9 m width.
TUNNEL_HEIGHT = 0.90     # m   test-section dimension in the plane of the lift
MAX_THICKNESS_RATIO = None  # t/c; None = take it from the SD6060 coordinate file
K1_SOLID_BLOCKAGE = 0.52    # Barlow/Rae: 0.52 for a 2D model spanning the tunnel height (vertical model)

# --------------------------------------------------------------------------
# Channel map (from the channel-map sheet photographed at the test,
# docs/channel_map_photo.jpg)
#
#   software P001 = tap 1 (LE)            suction side
#   software P002..P024 = taps 24..46     suction side, LE -> TE
#   software P025 = tap 47 (TE)
#   software P026 = tap 1 (LE, again)     pressure side
#   software P027..P048 = taps 2..23      pressure side, LE -> TE
#   software P049 = tap 47 (TE, duplicate of P025)
#   software P050..P096 = wake rake total-pressure tubes 1..47
#   software P097 = pt (reference total pressure)
#   software P098..P109 = wake rake static tubes 1..12
#   software P110 = ps (reference static pressure)
#   software P111..P113 = unused
# --------------------------------------------------------------------------
def _p(i: int) -> str:
    return f"P{i:03d}"

SUCTION_CHANNELS = [_p(i) for i in range(1, 26)]     # LE -> TE
SUCTION_TAPS = [1] + list(range(24, 47)) + [47]
PRESSURE_CHANNELS = [_p(i) for i in range(26, 50)]   # LE -> TE
PRESSURE_TAPS = [1] + list(range(2, 24)) + [47]
# Tap coordinates per software channel: data/geometry/pressure_taps.csv
# (imported from 'SLT practical coordinates.xlsx' by tools/import_geometry.py)

RAKE_TOTAL_CHANNELS = [_p(i) for i in range(50, 97)]     # 47 tubes
RAKE_STATIC_CHANNELS = [_p(i) for i in range(98, 110)]   # 12 tubes
PT_REF_CHANNEL = _p(97)
PS_REF_CHANNEL = _p(110)

# --------------------------------------------------------------------------
# Data quality (the raw file is never edited; bad points are excluded here)
# --------------------------------------------------------------------------
# Run_nr whose WAKE RAKE data are invalid. Run 45 (alpha = 8 deg, decreasing
# sweep): the rake was not positioned correctly at the end of the test, so the
# wake deficit is almost missing (Cd_wake 0.0045 vs 0.016 at 8 deg on the way up).
# Its surface pressures are fine and stay in the Cp / Cl / Cm results.
EXCLUDE_WAKE_RUNS = [45]
# Run_nr to drop from EVERYTHING (surface and wake). Empty by default.
EXCLUDE_RUNS: list[int] = []

# Moment reference point (fraction of chord)
X_REF = 0.25
