"""Short text report of the two selected designs."""

from pathlib import Path


def write_summary(path, duty, selections):
    """``selections`` holds the manual row, the library mesh, and both profile-shift results."""
    lines = [
        "# Gearbox summary",
        "",
        "Grade 1 through-hardened steel, %.0f HB. s_at = %.2f MPa, s_ac = %.2f MPa."
        % (duty.brinell, duty.bending_allowable, duty.contact_allowable),
        "Duty %.0f kW, pinion %.0f rpm, safety factor %.0f, pressure angle %.0f deg, face = %.0f x module."
        % (duty.power_kw, duty.pinion_rpm, duty.safety, duty.pressure_deg, duty.alpha),
        "",
        "Profile shift is applied only to the minimum-center-distance design of each case.",
        "The shift sum stays zero, so the center distance does not change.",
        "library-optimized is the shift that minimises AGMA contact stress, because contact governs.",
        "The max pinion shift column is the largest pinion shift the tooth limits allow. On these two designs it matches library-optimized.",
        "Other tooth counts leave the optimized columns blank.",
        "",
    ]
    for item in selections:
        manual = item["manual"]
        library = item["library"]
        contact = item["contact"]
        bending = item["bending"]
        lines.extend([
            "## %s" % item["label"],
            "",
            "| | manual | library | library-optimized | max pinion shift |",
            "|---|---:|---:|---:|---:|",
            "| N1 | %d | %d | %d | %d |" % (manual["N1"], library.transmission.pinion.number_of_teeth, contact.transmission.pinion.number_of_teeth, bending.transmission.pinion.number_of_teeth),
            "| mn (mm) | %.2f | %.2f | %.2f | %.2f |" % (manual["mn_mm"], library.module_mm, contact.module_mm, bending.module_mm),
            "| C (mm) | %.3f | %.3f | %.3f | %.3f |" % (manual["C_mm"], library.center_mm, contact.center_mm, bending.center_mm),
            "| x1 | 0 | 0 | %.4f | %.4f |" % (contact.pinion_shift, bending.pinion_shift),
            "| x2 | 0 | 0 | %.4f | %.4f |" % (contact.wheel_shift, bending.wheel_shift),
            "| sigma_b1 (MPa) | %.2f | %.2f | %.2f | %.2f |" % (manual["sigma_b1"], library.sigma_b1, contact.sigma_b1, bending.sigma_b1),
            "| sigma_c (MPa) | %.2f | %.2f | %.2f | %.2f |" % (manual["sigma_c"], library.sigma_c, contact.sigma_c, bending.sigma_c),
            "| n_b1 | %.3f | %.3f | %.3f | %.3f |" % (manual["n_b1"], library.n_b1, contact.n_b1, bending.n_b1),
            "| n_c1 | %.3f | %.3f | %.3f | %.3f |" % (manual["n_c1"], library.n_c1, contact.n_c1, bending.n_c1),
            "| n_min | %.3f | %.3f | %.3f | %.3f |" % (manual["n_min"], library.n_min, contact.n_min, bending.n_min),
            "| governs | %s | %s | %s | %s |" % (manual["governing"], item["library_governs"], item["contact_governs"], item["bending_governs"]),
            "",
            "STEP for the library mesh: `%s_pinion.step`, `%s_gear.step`, `%s_pair.step`."
            % (item["name"], item["name"], item["name"]),
            "STEP for the contact-stress shift: `%s_opt_pinion.step`, `%s_opt_gear.step`, `%s_opt_pair.step`."
            % (item["name"], item["name"], item["name"]),
            "",
        ])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
