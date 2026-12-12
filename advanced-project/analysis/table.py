"""One row per mesh: the manual solution beside the AGMA 2001 rating."""

import csv
from pathlib import Path

COLUMNS = (
    "case", "N1", "N2", "psi_deg",
    "mn_manual", "mn_library", "C_manual", "C_library",
    "sigma_b1_manual", "sigma_b1_library", "sigma_b2_manual", "sigma_b2_library",
    "sigma_c_manual", "sigma_c_library",
    "n_b1_manual", "n_b1_library", "n_b2_manual", "n_b2_library",
    "n_c1_manual", "n_c1_library", "n_c2_manual", "n_c2_library",
    "n_min_manual", "n_min_library",
    "J1_manual", "J1_library", "J2_manual", "J2_library",
    "I_manual", "I_library",
    "x1_opt", "x2_opt", "C_opt",
    "sigma_b1_opt", "sigma_c_opt", "n_b1_opt", "n_c1_opt", "n_min_opt",
    "x1_bend", "x2_bend",
    "sigma_b1_bend", "sigma_c_bend", "n_b1_bend", "n_c1_bend", "n_min_bend",
)

_DIGITS = {
    "psi_deg": 1, "mn_manual": 4, "mn_library": 4,
    "C_manual": 3, "C_library": 3,
    "sigma_b1_manual": 2, "sigma_b1_library": 2,
    "sigma_b2_manual": 2, "sigma_b2_library": 2,
    "sigma_c_manual": 2, "sigma_c_library": 2,
    "n_b1_manual": 3, "n_b1_library": 3, "n_b2_manual": 3, "n_b2_library": 3,
    "n_c1_manual": 3, "n_c1_library": 3, "n_c2_manual": 3, "n_c2_library": 3,
    "n_min_manual": 3, "n_min_library": 3, "n_min_opt": 3, "n_min_bend": 3,
    "n_b1_opt": 3, "n_c1_opt": 3, "n_b1_bend": 3, "n_c1_bend": 3,
    "J1_manual": 4, "J1_library": 4, "J2_manual": 4, "J2_library": 4,
    "I_manual": 4, "I_library": 4,
    "x1_opt": 4, "x2_opt": 4, "x1_bend": 4, "x2_bend": 4, "C_opt": 3,
    "sigma_b1_opt": 2, "sigma_c_opt": 2, "sigma_b1_bend": 2, "sigma_c_bend": 2,
}


_OPT_BLANK = (
    "x1_opt", "x2_opt", "C_opt",
    "sigma_b1_opt", "sigma_c_opt", "n_b1_opt", "n_c1_opt", "n_min_opt",
    "x1_bend", "x2_bend",
    "sigma_b1_bend", "sigma_c_bend", "n_b1_bend", "n_c1_bend", "n_min_bend",
)


def comparison_row(case, manual_row, library_mesh):
    """Flat record. Optimized columns stay empty except on the selected design."""
    row = {
        "case": case,
        "N1": manual_row["N1"],
        "N2": manual_row["N2"],
        "psi_deg": manual_row["psi_deg"],
        "mn_manual": manual_row["mn_mm"],
        "mn_library": library_mesh.module_mm,
        "C_manual": manual_row["C_mm"],
        "C_library": library_mesh.center_mm,
        "sigma_b1_manual": manual_row["sigma_b1"],
        "sigma_b1_library": library_mesh.sigma_b1,
        "sigma_b2_manual": manual_row["sigma_b2"],
        "sigma_b2_library": library_mesh.sigma_b2,
        "sigma_c_manual": manual_row["sigma_c"],
        "sigma_c_library": library_mesh.sigma_c,
        "n_b1_manual": manual_row["n_b1"],
        "n_b1_library": library_mesh.n_b1,
        "n_b2_manual": manual_row["n_b2"],
        "n_b2_library": library_mesh.n_b2,
        "n_c1_manual": manual_row["n_c1"],
        "n_c1_library": library_mesh.n_c1,
        "n_c2_manual": manual_row["n_c2"],
        "n_c2_library": library_mesh.n_c2,
        "n_min_manual": manual_row["n_min"],
        "n_min_library": library_mesh.n_min,
        "J1_manual": manual_row["J1"],
        "J1_library": library_mesh.j1,
        "J2_manual": manual_row["J2"],
        "J2_library": library_mesh.j2,
        "I_manual": manual_row["I"],
        "I_library": library_mesh.geometry_i,
    }
    for key in _OPT_BLANK:
        row[key] = ""
    return row


def record_optimization(row, contact, bending):
    """Fill the library-optimized columns. Contact stress is the plotted optimum."""
    row["x1_opt"] = contact.pinion_shift
    row["x2_opt"] = contact.wheel_shift
    row["C_opt"] = contact.center_mm
    row["sigma_b1_opt"] = contact.sigma_b1
    row["sigma_c_opt"] = contact.sigma_c
    row["n_b1_opt"] = contact.n_b1
    row["n_c1_opt"] = contact.n_c1
    row["n_min_opt"] = contact.n_min
    row["x1_bend"] = bending.pinion_shift
    row["x2_bend"] = bending.wheel_shift
    row["sigma_b1_bend"] = bending.sigma_b1
    row["sigma_c_bend"] = bending.sigma_c
    row["n_b1_bend"] = bending.n_b1
    row["n_c1_bend"] = bending.n_c1
    row["n_min_bend"] = bending.n_min
    return row


def write_comparison(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: _cell(key, row[key]) for key in COLUMNS})
    return path


def _cell(key, value):
    if value == "" or isinstance(value, str):
        return value
    if key in ("N1", "N2"):
        return str(int(value))
    return "%.*f" % (_DIGITS.get(key, 6), value)
