"""Size the spur mesh and the helical mesh, then sweep pinion teeth."""

import os

from gearbox import basis
from gearbox.design import default_spec, minimum_center_row, sweep
from gearbox.report import write_csv, write_plots

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
SPUR_TEETH = range(16, 41)
HELICAL_TEETH = range(12, 41)


def _print_table(title, rows):
    print(title)
    header = "%4s %6s %8s %8s %8s %8s %s" % (
        "N1", "mn", "C", "n_b1", "n_c1", "n_min", "governs",
    )
    print(header)
    for row in rows:
        print("%4d %6.2f %8.1f %8.2f %8.2f %8.2f %s" % (
            row["N1"], row["mn_mm"], row["C_mm"],
            row["n_b1"], row["n_c1"], row["n_min"], row["governing"],
        ))


def _print_choice(label, row):
    print(
        "%s minimum center distance: N1=%d, N2=%d, mn=%.2f mm, "
        "b=%.1f mm, C=%.1f mm, n_min=%.2f (%s)"
        % (
            label, row["N1"], row["N2"], row["mn_mm"], row["b_mm"],
            row["C_mm"], row["n_min"], row["governing"],
        )
    )
    print(
        "  d1=%.1f mm, d2=%.1f mm, v=%.2f m/s, Wt=%.0f N, Wr=%.0f N, Wa=%.0f N"
        % (row["d1_mm"], row["d2_mm"], row["v_mps"], row["Wt_N"], row["Wr_N"], row["Wa_N"])
    )


def main():
    spec = default_spec()
    spur = sweep(SPUR_TEETH, basis.RATIO, 0.0, spec)
    helical = sweep(HELICAL_TEETH, basis.RATIO, basis.HELIX_ANGLE_DEG, spec)
    labeled = [("spur", row) for row in spur] + [("helical", row) for row in helical]
    write_csv(os.path.join(OUTPUT, "sweep.csv"), labeled)
    write_plots(OUTPUT, spur, helical)
    _print_table("Spur (psi = 0)", spur)
    print()
    _print_table("Helical (psi = %.0f deg)" % basis.HELIX_ANGLE_DEG, helical)
    print()
    _print_choice("Spur", minimum_center_row(spur))
    _print_choice("Helical", minimum_center_row(helical))
    print("Wrote %s" % OUTPUT)


if __name__ == "__main__":
    main()
