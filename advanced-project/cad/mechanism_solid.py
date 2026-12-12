"""Spur STEP solids whose outline is a mechanism tooth, not the python-gearbox profile."""

import math
from pathlib import Path

from cad.solids import _closed, _shoelace, write_pair_step


def write_mechanism_spur(pinion_outline, wheel_outline, face_mm, bore_pinion, bore_wheel, center_mm, wheel_teeth, folder, description):
    """Pinion, wheel, and the pair. Lengths are millimetres. Tooth 0 of each outline points along +y."""
    folder = Path(folder)
    pinion, pinion_solid = _write_one(pinion_outline, face_mm, bore_pinion, folder / "spur_mechanism_pinion.step", "Spur mechanism pinion", description)
    wheel, wheel_solid = _write_one(wheel_outline, face_mm, bore_wheel, folder / "spur_mechanism_gear.step", "Spur mechanism gear", description)
    pair = write_pair_step(
        pinion_solid, wheel_solid, center_mm, wheel_teeth,
        folder / "spur_mechanism_pair.step",
        "Spur mechanism pair C%.3f" % center_mm,
        description,
    )
    return pinion, wheel, pair


def _write_one(outline, face_mm, bore_mm, path, label, description):
    from build123d import Color, Polyline, Pos, Vector, export_step, make_face
    from build123d.topology import Solid
    from cad.solids import _stamp_step

    points = _closed(outline)
    area = _shoelace(points)
    vectors = [Vector(x_coord, y_coord) for x_coord, y_coord in points]
    face = make_face(Polyline(*vectors, vectors[0])).faces()[0]
    solid = Solid.extrude(face, (0.0, 0.0, face_mm))
    bore = Pos(0, 0, -1.0) * Solid.make_cylinder(bore_mm / 2.0, face_mm + 2.0)
    solid = solid.cut(bore)
    expected = (area - math.pi * (bore_mm / 2.0) ** 2) * face_mm
    if not 0.9 * expected <= solid.volume <= 1.1 * expected:
        raise ValueError("mechanism solid volume %.0f mm^3 is outside the outline" % solid.volume)
    solid.color = Color(0.62, 0.64, 0.67)
    solid.label = label
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    export_step(solid, path)
    _stamp_step(path, description)
    return path, solid
