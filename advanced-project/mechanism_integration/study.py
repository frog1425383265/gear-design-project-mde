"""Write the spur mechanism profiles, the mesh drawing, and a short comparison."""

import math
from pathlib import Path

from cad.mechanism_solid import write_mechanism_spur
from mechanism_integration.kinematics import save_mesh_gif, save_mesh_still, save_tooth_plot
from mechanism_integration.profiles import gear_polygon, metric_spur, save_tooth_coordinates


def write_mechanism_study(folder, selections):
    """Spur minimum-center-distance design only. ``mechanism`` has no helical tooth."""
    folder = Path(folder)
    spur = next(item for item in selections if item["name"] == "spur")
    library = spur["library"]
    pinion_gear = library.transmission.pinion
    wheel_gear = library.transmission.wheel
    module_mm = library.module_mm
    pinion = metric_spur(pinion_gear.number_of_teeth, module_mm)
    wheel = metric_spur(wheel_gear.number_of_teeth, module_mm)
    target = folder / "mechanism"
    save_tooth_coordinates(pinion, target / "spur_pinion_tooth.txt")
    save_tooth_coordinates(wheel, target / "spur_gear_tooth.txt")
    save_tooth_plot(pinion, folder / "spur_mechanism_tooth.png")
    save_mesh_still(pinion, wheel, library.center_mm, folder / "spur_mechanism_mesh.png")
    save_mesh_gif(pinion, wheel, library.center_mm, folder / "spur_mechanism_mesh.gif")
    note = (
        "Spur profile from mechanism SpurGear, agma=True, zero profile shift. "
        "Module %.2f mm, teeth %d/%d, center %.3f mm. "
        "The library has no profile-shift input, so the shifted solids stay the python-gearbox STEP files."
        % (module_mm, pinion.N, wheel.N, library.center_mm)
    )
    write_mechanism_spur(
        gear_polygon(pinion), gear_polygon(wheel),
        pinion_gear.face_width, pinion_gear.shaft_diameter, wheel_gear.shaft_diameter,
        library.center_mm, wheel.N, folder, note,
    )
    report = _report(spur, pinion, wheel, module_mm)
    path = folder / "mechanism.md"
    path.write_text(report, encoding="utf-8")
    _point_summary_at(folder / "summary.md")
    return path


def _report(spur, pinion, wheel, module_mm):
    manual = spur["manual"]
    library = spur["library"]
    contact = spur["contact"]
    standard_thickness = math.pi * module_mm / 2.0
    lines = [
        "# mechanism spur profile",
        "",
        "The selected spur mesh, zero profile shift, from `mechanism.SpurGear` with `agma=True`.",
        "Diametral pitch is `1 / module`, so the library's pitch diameter is the metric `N * mn`.",
        "`mechanism` draws spur teeth only. The helical solids stay the python-gearbox STEP files.",
        "`SpurGear` has no profile-shift argument, and a thicker tooth would need a negative backlash, which it rejects.",
        "The shifted spur STEP files (`spur_opt_*.step`) are still the python-gearbox profiles, x1 = %.4f, x2 = %.4f."
        % (contact.pinion_shift, contact.wheel_shift),
        "",
        "A 19-tooth full-depth pinion has its dedendum inside the base circle, so the flank below the base circle is the library's straight undercut line.",
        "",
        "| | mechanism pinion | standard full depth |",
        "|---|---:|---:|",
        "| pitch diameter (mm) | %.3f | %.3f |" % (pinion.d, pinion.N * module_mm),
        "| addendum (mm) | %.3f | %.3f |" % (pinion.a, module_mm),
        "| dedendum (mm) | %.3f | %.3f |" % (pinion.b, 1.25 * module_mm),
        "| base radius (mm) | %.3f | %.3f |" % (pinion.r_base, pinion.r * math.cos(pinion.pressure_angle)),
        "| circular thickness (mm) | %.3f | %.3f |" % (pinion.tooth_thickness, standard_thickness),
        "| backlash (mm) | %.3f | 0 |" % pinion.backlash,
        "",
        "The thickness is shorter than `pi * mn / 2` by half of the AGMA backlash `0.04 * mn` that `agma=True` inserts.",
        "Geometry factors are not a mechanism result. They stay in `comparison.csv`:",
        "",
        "| | manual | python-gearbox |",
        "|---|---:|---:|",
        "| J1 | %.4f | %.4f |" % (manual["J1"], library.j1),
        "| J2 | %.4f | %.4f |" % (manual["J2"], library.j2),
        "| I | %.4f | %.4f |" % (manual["I"], library.geometry_i),
        "",
        "Wheel pitch diameter from mechanism: %.3f mm (%d teeth)." % (wheel.d, wheel.N),
        "Files: `mechanism/spur_pinion_tooth.txt`, `mechanism/spur_gear_tooth.txt`, `spur_mechanism_tooth.png`, `spur_mechanism_mesh.png`, `spur_mechanism_mesh.gif`, `spur_mechanism_pinion.step`, `spur_mechanism_gear.step`, `spur_mechanism_pair.step`.",
        "",
    ]
    return "\n".join(lines)


def _point_summary_at(path):
    pointer = "\nmechanism spur profile: see `mechanism.md`. The shifted STEP files are unchanged.\n"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if "mechanism spur profile:" in text:
        return
    path.write_text(text + pointer, encoding="utf-8")
