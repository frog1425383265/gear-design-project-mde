"""Spur and helical homework meshes: manual solution, AGMA 2001, CAD, and plots.

Run from anywhere:

    python advanced-project/main_advanced.py
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from loader.manual import MANUAL
from analysis.mesh_views import write_mesh_views
from analysis.plots import write_dashboard, write_static_plots, write_tooth
from analysis.report import write_summary
from analysis.table import comparison_row, record_optimization, write_comparison
from animation.render import publish_showcase, render_clean, render_mesh
from mechanism_integration.study import write_mechanism_study
from cad.solids import export_fea, gear_stl, pair_stl, stl_to_step, write_pair_step, write_step
from library_solver.rating import DUTY, optimize_selected, recommend_mesh

OUTPUT = ROOT / "outputs"
_BINDING = ("bending_pinion", "bending_gear", "contact_pinion", "contact_gear")


def _sweep(teeth, helix_deg):
    spec = MANUAL.design.default_spec()
    return MANUAL.design.sweep(teeth, MANUAL.basis.RATIO, helix_deg, spec)


def _rate_case(case, manual_rows):
    rated = []
    for manual_row in manual_rows:
        mesh = recommend_mesh(manual_row)
        rated.append((manual_row, mesh, comparison_row(case, manual_row, mesh)))
    return rated


def _print_table(title, lines):
    print(title)
    print("%4s %6s %8s %8s %8s %8s %s" % ("N1", "mn", "C", "n_b1", "n_c1", "n_min", "governs"))
    for line in lines:
        print("%4d %6.2f %8.1f %8.2f %8.2f %8.2f %s" % line)


def _binding(mesh):
    safeties = (mesh.n_b1, mesh.n_b2, mesh.n_c1, mesh.n_c2)
    return _BINDING[min(range(4), key=lambda index: safeties[index])]


def _library_line(manual_row, mesh):
    return (
        manual_row["N1"], mesh.module_mm, mesh.center_mm,
        mesh.n_b1, mesh.n_c1, mesh.n_min, _binding(mesh),
    )


def _manual_line(row):
    return (row["N1"], row["mn_mm"], row["C_mm"], row["n_b1"], row["n_c1"], row["n_min"], row["governing"])


def _forces(mesh):
    """Tangential, radial and axial force at the pinion pitch point, and pitch-line speed."""
    pinion = mesh.transmission.pinion
    tangential = 2.0 * MANUAL.basis.pinion_torque_nmm() / pinion.reference_diameter
    phi_t = MANUAL.geometry.transverse_pressure_angle(MANUAL.basis.PRESSURE_ANGLE_DEG, pinion.helix_angle)
    radial = tangential * math.tan(phi_t)
    axial = tangential * math.tan(math.radians(pinion.helix_angle))
    velocity = math.pi * pinion.reference_diameter * DUTY.pinion_rpm / 60000.0
    return tangential, radial, axial, velocity


def _print_choice(label, manual_row, mesh, record, shifted):
    print(
        "%s minimum center distance, manual solution: N1=%d, N2=%d, mn=%.2f mm, "
        "b=%.1f mm, C=%.1f mm, n_min=%.2f (%s)"
        % (
            label, manual_row["N1"], manual_row["N2"], manual_row["mn_mm"], manual_row["b_mm"],
            manual_row["C_mm"], manual_row["n_min"], manual_row["governing"],
        )
    )
    print(
        "  d1=%.1f mm, d2=%.1f mm, v=%.2f m/s, Wt=%.0f N, Wr=%.0f N, Wa=%.0f N"
        % (
            manual_row["d1_mm"], manual_row["d2_mm"], manual_row["v_mps"],
            manual_row["Wt_N"], manual_row["Wr_N"], manual_row["Wa_N"],
        )
    )
    tangential, radial, axial, velocity = _forces(mesh)
    pinion = mesh.transmission.pinion
    wheel = mesh.transmission.wheel
    print(
        "%s library design, used for the zero-shift CAD: N1=%d, N2=%d, mn=%.2f mm, "
        "b=%.1f mm, C=%.1f mm, n_min=%.2f (%s)"
        % (label, pinion.number_of_teeth, wheel.number_of_teeth, mesh.module_mm,
           mesh.face_mm, mesh.center_mm, mesh.n_min, _binding(mesh))
    )
    print(
        "  material: Grade 1 through-hardened steel, 350 HB, s_at=%.2f MPa, s_ac=%.2f MPa"
        % (DUTY.bending_allowable, DUTY.contact_allowable)
    )
    print(
        "  d1=%.1f mm, d2=%.1f mm, bore=%.2f mm, v=%.2f m/s, Wt=%.0f N, Wr=%.0f N, Wa=%.0f N"
        % (pinion.reference_diameter, wheel.reference_diameter, pinion.shaft_diameter,
           velocity, tangential, radial, axial)
    )
    print(
        "  J1 %.3f vs %.3f, I %.3f vs %.3f (manual vs library)"
        % (record["J1_manual"], record["J1_library"], record["I_manual"], record["I_library"])
    )
    if shifted is not None:
        print(
            "  profile shift for lower contact stress: x1=%.3f, x2=%.3f, n_min=%.2f (center distance unchanged)"
            % (shifted.pinion_shift, shifted.wheel_shift, shifted.n_min)
        )


def _note(role, gear, mesh, helix_deg, shifts=None):
    text = (
        "%s. Grade 1 through-hardened steel, 350 HB. "
        "s_at %.2f MPa, s_ac %.2f MPa. "
        "Normal module %.2f mm, teeth %d, helix %.1f deg, face %.1f mm, bore %.2f mm, "
        "pressure angle %.0f deg, center distance %.3f mm. "
        "Power %.0f kW, pinion %.0f rpm, safety factor %.0f."
        % (
            role, DUTY.bending_allowable, DUTY.contact_allowable,
            gear.module, gear.number_of_teeth, helix_deg, gear.face_width, gear.shaft_diameter,
            gear.pressure_angle, mesh.center_mm, DUTY.power_kw, DUTY.pinion_rpm, DUTY.safety,
        )
    )
    if shifts is None:
        return text
    return text + " Profile shift x1 %.3f, x2 %.3f." % shifts


def _part_label(case, role, gear):
    return "%s %s z%d mn%.2f Grade 1 steel 350 HB" % (case.capitalize(), role, gear.number_of_teeth, gear.module)


def _write_cad(name, mesh, sew=True, fea=True, overlay=None):
    pinion = mesh.transmission.pinion
    wheel = mesh.transmission.wheel
    gear_stl(pinion, OUTPUT / (name + "_pinion.stl"))
    gear_stl(wheel, OUTPUT / (name + "_gear.stl"), helix_deg=-wheel.helix_angle)
    pair_stl(pinion, wheel, mesh.center_mm, OUTPUT / (name + "_pair.stl"))
    shifts = None
    if abs(pinion.profile_shift_coefficient) > 1.0e-9:
        shifts = (pinion.profile_shift_coefficient, wheel.profile_shift_coefficient)
    pinion_note = _note("Pinion", pinion, mesh, pinion.helix_angle, shifts)
    wheel_helix = -wheel.helix_angle
    wheel_note = _note("Gear, opposite hand of the pinion", wheel, mesh, wheel_helix, shifts)
    pair_note = pinion_note + " " + wheel_note
    pinion_path, pinion_solid = write_step(
        pinion, OUTPUT / (name + "_pinion.step"), _part_label(name, "pinion", pinion), pinion_note
    )
    wheel_path, wheel_solid = write_step(
        wheel, OUTPUT / (name + "_gear.step"), _part_label(name, "gear", wheel), wheel_note, wheel_helix
    )
    pair_path = write_pair_step(
        pinion_solid, wheel_solid, mesh.center_mm, wheel.number_of_teeth,
        OUTPUT / (name + "_pair.step"),
        "%s pair C%.3f Grade 1 steel 350 HB" % (name.capitalize(), mesh.center_mm),
        pair_note,
    )
    mesh_note = "Triangulated tooth solid, no bore. " + pinion_note
    written = [pinion_path, wheel_path, pair_path]
    if sew:
        for part in ("pinion", "gear", "pair"):
            stl_path = OUTPUT / ("%s_%s.stl" % (name, part))
            try:
                step_path = stl_to_step(
                    stl_path, OUTPUT / ("%s_%s_stl.step" % (name, part)),
                    "%s %s mesh Grade 1 steel 350 HB" % (name.capitalize(), part),
                    mesh_note if part != "gear" else "Triangulated tooth solid, no bore. " + wheel_note,
                )
            except Exception as error:
                print("  STL STEP skipped for %s: %s" % (part, error))
                step_path = None
            if step_path is not None:
                written.append(step_path)
    if fea:
        export_fea(mesh.transmission, OUTPUT / "fea", name)
    other = None if overlay is None else overlay.transmission.pinion
    write_tooth(OUTPUT / (name + "_tooth.png"), pinion, other)
    return written


def _print_library(title, group):
    print(title)
    print("%4s %6s %8s %8s %8s %8s %8s %8s %s" % (
        "N1", "mn", "C", "n_b1", "n_c1", "n_min", "x1_opt", "n_opt", "governs",
    ))
    for manual_row, mesh, record in group:
        x1 = "-" if record["x1_opt"] == "" else "%.3f" % record["x1_opt"]
        n_opt = "-" if record["n_min_opt"] == "" else "%.2f" % record["n_min_opt"]
        print("%4d %6.2f %8.1f %8.2f %8.2f %8.2f %8s %8s %s" % (
            manual_row["N1"], mesh.module_mm, mesh.center_mm,
            mesh.n_b1, mesh.n_c1, mesh.n_min, x1, n_opt, _binding(mesh),
        ))


def _print_opt(label, contact, bending):
    print("%s profile shift, center distance stays %.1f mm" % (label, contact.center_mm))
    print("%12s %8s %8s %10s %10s %8s %8s %8s" % (
        "objective", "x1", "x2", "sigma_b1", "sigma_c", "n_b1", "n_c1", "n_min",
    ))
    for name, mesh in (("contact", contact), ("max shift", bending)):
        print("%12s %8.3f %8.3f %10.1f %10.1f %8.2f %8.2f %8.2f" % (
            name, mesh.pinion_shift, mesh.wheel_shift,
            mesh.sigma_b1, mesh.sigma_c, mesh.n_b1, mesh.n_c1, mesh.n_min,
        ))


def _print_case(label, helix_deg, group):
    manual_rows = [item[0] for item in group]
    title_psi = "psi = %.0f deg" % helix_deg
    _print_table(label + " manual (" + title_psi + ")", [_manual_line(row) for row in manual_rows])
    print()
    _print_library(label + " library (" + title_psi + ")", group)
    print("  x1_opt and n_opt are the contact-stress optimum, filled only on the minimum-C row")
    print()


def main():
    print(
        "Material, both gears: Grade 1 through-hardened steel, %.0f HB, s_at=%.2f MPa, s_ac=%.2f MPa"
        % (DUTY.brinell, DUTY.bending_allowable, DUTY.contact_allowable)
    )
    print(
        "Duty: %.0f kW, %.0f rpm to %.0f rpm, safety factor %.0f, pressure angle %.0f deg, face = %.0f x module"
        % (DUTY.power_kw, DUTY.pinion_rpm, DUTY.pinion_rpm / MANUAL.basis.RATIO,
           DUTY.safety, DUTY.pressure_deg, DUTY.alpha)
    )
    print()
    spur = _rate_case("spur", _sweep(range(16, 41), 0.0))
    helical = _rate_case("helical", _sweep(range(12, 41), MANUAL.basis.HELIX_ANGLE_DEG))
    print("Optimizing the two minimum-center-distance designs")
    selected = []
    for label, group in (("Spur", spur), ("Helical", helical)):
        manual_rows = [item[0] for item in group]
        best = MANUAL.design.minimum_center_row(manual_rows)
        match = next(item for item in group if item[0]["N1"] == best["N1"])
        contact, bending = optimize_selected(match[1])
        record_optimization(match[2], contact, bending)
        selected.append((label, match, contact, bending))
    _print_case("Spur", 0.0, spur)
    _print_case("Helical", MANUAL.basis.HELIX_ANGLE_DEG, helical)
    records = [item[2] for item in spur + helical]
    chosen = []
    summary = []
    for label, match, contact, bending in selected:
        chosen.append(match[2])
        _print_choice(label, match[0], match[1], match[2], contact)
        _print_opt(label, contact, bending)
        name = label.lower()
        written = _write_cad(name, match[1], overlay=contact)
        written += _write_cad(name + "_opt", contact, sew=False, fea=False)
        print("  STEP:", ", ".join(path.name for path in written))
        print()
        summary.append({
            "label": label,
            "name": name,
            "manual": match[0],
            "library": match[1],
            "contact": contact,
            "bending": bending,
            "library_governs": _binding(match[1]),
            "contact_governs": _binding(contact),
            "bending_governs": _binding(bending),
        })
    write_comparison(OUTPUT / "comparison.csv", records)
    write_static_plots(OUTPUT, records, chosen)
    write_dashboard(OUTPUT / "dashboard.html", records, chosen)
    write_summary(OUTPUT / "summary.md", DUTY, summary)
    write_mechanism_study(OUTPUT, summary)
    pictures = write_mesh_views(OUTPUT, summary)
    video = render_mesh(OUTPUT, summary)
    clean = render_clean(OUTPUT)
    publish_showcase(pictures, clean)
    print("Animation:", video.name)
    print("Showcase:", clean.name)
    print("Wrote", OUTPUT)


if __name__ == "__main__":
    main()
