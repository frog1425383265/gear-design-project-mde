"""CSV table and the three diagnostic plots for the tooth-count sweep."""

import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLUMNS = (
    "case", "N1", "N2", "psi_deg", "undercut",
    "mn_req_mm", "mn_mm", "mt_mm", "d1_mm", "d2_mm", "b_mm",
    "C_req_mm", "C_mm", "v_mps", "contact_ratio", "face_contact_ratio",
    "governing", "sized_by", "Wt_N", "Wr_N", "Wa_N",
    "sigma_b1", "sigma_b2", "sigma_c",
    "n_b1", "n_b2", "n_c1", "n_c2", "n_min",
    "J1", "J2", "I", "iterations",
)

FLOAT_DIGITS = {
    "mn_req_mm": 4, "mn_mm": 4, "mt_mm": 4,
    "d1_mm": 3, "d2_mm": 3, "b_mm": 3,
    "C_req_mm": 3, "C_mm": 3, "v_mps": 3,
    "contact_ratio": 3, "face_contact_ratio": 3,
    "Wt_N": 2, "Wr_N": 2, "Wa_N": 2,
    "sigma_b1": 2, "sigma_b2": 2, "sigma_c": 2,
    "n_b1": 3, "n_b2": 3, "n_c1": 3, "n_c2": 3, "n_min": 3,
    "J1": 4, "J2": 4, "I": 4, "psi_deg": 1,
}


def _cell(key, value):
    if isinstance(value, float):
        return ("%.*f" % (FLOAT_DIGITS.get(key, 6), value))
    return value


def write_csv(path, labeled_rows):
    """labeled_rows is a list of (case_name, row_dict)."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for case, row in labeled_rows:
            record = {"case": case}
            for key in COLUMNS:
                if key == "case":
                    continue
                record[key] = _cell(key, row[key])
            writer.writerow(record)


def _series(rows, key):
    return [row["N1"] for row in rows], [row[key] for row in rows]


def write_plots(folder, spur_rows, helical_rows):
    os.makedirs(folder, exist_ok=True)
    _distance_plot(os.path.join(folder, "center_distance.png"), spur_rows, helical_rows)
    _module_plot(os.path.join(folder, "module.png"), spur_rows, helical_rows)
    _safety_plot(os.path.join(folder, "safety_factor.png"), spur_rows, helical_rows)


def _distance_plot(path, spur_rows, helical_rows):
    figure, axis = plt.subplots(figsize=(8, 5))
    for rows, name, color in (
        (spur_rows, "Spur", "C0"),
        (helical_rows, "Helical", "C1"),
    ):
        teeth, required = _series(rows, "C_req_mm")
        _, standard = _series(rows, "C_mm")
        axis.plot(teeth, required, color=color, linestyle="--", label="%s, required" % name)
        axis.plot(teeth, standard, color=color, marker="o", label="%s, ISO module" % name)
    axis.set_xlabel("Pinion teeth N1")
    axis.set_ylabel("Center distance C (mm)")
    axis.set_title("Minimum center distance vs pinion teeth")
    axis.grid(True, alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def _module_plot(path, spur_rows, helical_rows):
    figure, axis = plt.subplots(figsize=(8, 5))
    for rows, name, color in (
        (spur_rows, "Spur", "C0"),
        (helical_rows, "Helical", "C1"),
    ):
        teeth, required = _series(rows, "mn_req_mm")
        _, standard = _series(rows, "mn_mm")
        axis.plot(teeth, required, color=color, linestyle="--", label="%s, required" % name)
        axis.plot(teeth, standard, color=color, marker="o", label="%s, ISO module" % name)
    axis.set_xlabel("Pinion teeth N1")
    axis.set_ylabel("Normal module (mm)")
    axis.set_title("Required module vs pinion teeth")
    axis.grid(True, alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)


def _safety_plot(path, spur_rows, helical_rows):
    figure, axis = plt.subplots(figsize=(8, 5))
    for rows, name, color in (
        (spur_rows, "Spur", "C0"),
        (helical_rows, "Helical", "C1"),
    ):
        teeth, safety = _series(rows, "n_min")
        axis.plot(teeth, safety, color=color, marker="o", label=name)
    axis.axhline(2.0, color="k", linestyle=":", label="Required n = 2")
    axis.set_xlabel("Pinion teeth N1")
    axis.set_ylabel("Minimum safety factor")
    axis.set_title("Safety factor at the selected ISO module")
    axis.grid(True, alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)
