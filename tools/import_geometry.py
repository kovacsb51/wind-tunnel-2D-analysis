"""Build data/geometry/*.csv from the course spreadsheet 'SLT practical coordinates.xlsx'.

    python tools/import_geometry.py "<path to SLT practical coordinates.xlsx>"

Reads the xlsx with the standard library only (no openpyxl needed).
"""
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
GEO = Path(__file__).resolve().parents[1] / "data" / "geometry"


def read_cells(xlsx: Path) -> dict:
    z = zipfile.ZipFile(xlsx)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        r = ET.fromstring(z.read("xl/sharedStrings.xml"))
        ss = ["".join(t.text or "" for t in si.iter(M + "t")) for si in r.findall(M + "si")]
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {}
    for c in sheet.iter(M + "c"):
        v = c.find(M + "v")
        if v is None:
            continue
        cells[c.get("r")] = ss[int(v.text)] if c.get("t") == "s" else v.text
    return cells


def column(cells, key_col, val_cols, first_row=3, last_row=200):
    rows = []
    for r in range(first_row, last_row):
        k = cells.get(f"{key_col}{r}", "").strip()
        if not k.startswith("P"):
            continue
        rows.append([k] + [float(cells[f"{c}{r}"]) for c in val_cols])
    return rows


def main(xlsx: Path):
    cells = read_cells(xlsx)
    taps = column(cells, "A", ["B", "C"])
    total = column(cells, "E", ["F"])
    static = column(cells, "H", ["I"])
    GEO.mkdir(parents=True, exist_ok=True)

    lines = [f"# Source: {xlsx.name} (x, y in % chord -> fraction of chord)", "channel,x_c,y_c"]
    lines += [f"{ch},{x / 100:.7f},{y / 100:.7f}" for ch, x, y in taps]
    (GEO / "pressure_taps.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    rl = [f"# Source: {xlsx.name} (probe positions in mm)", "kind,channel,y_mm"]
    rl += [f"total,{ch},{y:g}" for ch, y in total]
    rl += [f"static,{ch},{y:g}" for ch, y in static]
    (GEO / "wake_rake.csv").write_text("\n".join(rl) + "\n", encoding="utf-8")
    print(f"{len(taps)} taps, {len(total)} total tubes, {len(static)} static tubes -> {GEO}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
