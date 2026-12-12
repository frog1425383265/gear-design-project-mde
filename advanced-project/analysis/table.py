"""One row per mesh: course solver beside the AGMA 2001 rating."""

import csv
from pathlib import Path

COLUMNS = (
    "case", "N1", "N2", "psi_deg",
    "mn_basic", "mn_library", "C_basic", "C_library",
    "sigma_b1_basic", "sigma_b1_library", "sigma_b2_basic", "sigma_b2_library",
    "sigma_c_basic", "sigma_c_library",
    "n_b1_basic", "n_b1_library", "n_b2_basic", "n_b2_library",
    "n_c1_basic", "n_c1_library", "n_c2_basic", "n_c2_library",
    "n_min_basic", "n_min_library",
    "J1_basic", "J1_library", "J2_basic", "J2_library",
    "I_basic", "I_library",
    "x1_opt", "x2_opt", "C_opt",
    "sigma_b1_opt", "sigma_c_opt", "n_b1_opt", "n_c1_opt", "n_min_opt",
    "x1_bend", "x2_bend",
    "sigma_b1_bend", "sigma_c_bend", "n_b1_bend", "n_c1_bend", "n_min_bend",
)

_DIGITS = {
    "psi_deg": 1, "mn_basic": 4, "mn_library": 4,
    "C_basic": 3, "C_library": 3,
    "sigma_b1_basic": 2, "sigma_b1_library": 2,
    "sigma_b2_basic": 2, "sigma_b2_library": 2,
    "sigma_c_basic": 2, "sigma_c_library": 2,
    "n_b1_basic": 3, "n_b1_library": 3, "n_b2_basic": 3, "n_b2_library": 3,
    "n_c1_basic": 3, "n_c1_library": 3, "n_c2_basic": 3, "n_c2_library": 3,
    "n_min_basic": 3, "n_min_library": 3, "n_min_opt": 3, "n_min_bend": 3,
    "n_b1_opt": 3, "n_c1_opt": 3, "n_b1_bend": 3, "n_c1_bend": 3,
    "J1_basic": 4, "J1_library": 4, "J2_basic": 4, "J2_library": 4,
    "I_basic": 4, "I_library": 4,
    "x1_opt": 4, "x2_opt": 4, "x1_bend": 4, "x2_bend": 4, "C_opt": 3,
    "sigma_b1_opt": 2, "sigma_c_opt": 2, "sigma_b1_bend": 2, "sigma_c_bend": 2,
}


_OPT_BLANK = (
    "x1_opt", "x2_opt", "C_opt",
    "sigma_b1_opt", "sigma_c_opt", "n_b1_opt", "n_c1_opt", "n_min_opt",
    "x1_bend", "x2_bend",
    "sigma_b1_bend", "sigma_c_bend", "n_b1_bend", "n_c1_bend", "n_min_bend",
)


def comparison_row(case, course_row, library_mesh):
    """Flat record. Optimized columns stay empty except on the selected design."""
    row = {
        "case": case,
        "N1": course_row["N1"],
        "N2": course_row["N2"],
        "psi_deg": course_row["psi_deg"],
        "mn_basic": course_row["mn_mm"],
        "mn_library": library_mesh.module_mm,
        "C_basic": course_row["C_mm"],
        "C_library": library_mesh.center_mm,
        "sigma_b1_basic": course_row["sigma_b1"],
        "sigma_b1_library": library_mesh.sigma_b1,
        "sigma_b2_basic": course_row["sigma_b2"],
        "sigma_b2_library": library_mesh.sigma_b2,
        "sigma_c_basic": course_row["sigma_c"],
        "sigma_c_library": library_mesh.sigma_c,
        "n_b1_basic": course_row["n_b1"],
        "n_b1_library": library_mesh.n_b1,
        "n_b2_basic": course_row["n_b2"],
        "n_b2_library": library_mesh.n_b2,
        "n_c1_basic": course_row["n_c1"],
        "n_c1_library": library_mesh.n_c1,
        "n_c2_basic": course_row["n_c2"],
        "n_c2_library": library_mesh.n_c2,
        "n_min_basic": course_row["n_min"],
        "n_min_library": library_mesh.n_min,
        "J1_basic": course_row["J1"],
        "J1_library": library_mesh.j1,
        "J2_basic": course_row["J2"],
        "J2_library": library_mesh.j2,
        "I_basic": course_row["I"],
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
