"""Spur and helical gear solids.

The tooth outline comes from python-gearbox. A binary STL is always written.
STEP files are AP214 solids for SolidWorks: the design solid has the bore, and
the STL is also sewn into a solid when the kernel is available.
"""

import math
import re
import struct
from pathlib import Path

import loader.manual  # must run before python-gearbox is imported
from gearbox.export import ExportTarget, export_gear, export_pair
from gearbox.profile import ToothProfile

STEEL_RGB = (0.62, 0.64, 0.67)
_STEP_POINTS = (24, 16, 12)


def _tooth_polyline(gear, points_per_tooth):
    """One tooth, from one gap centre to the next, in the transverse plane."""
    half = ToothProfile(gear).formcoords
    tooth = half + [[-x, y] for x, y in reversed(half[:-1])]
    if len(tooth) <= points_per_tooth:
        return tooth
    step = (len(tooth) - 1) / (points_per_tooth - 1)
    return [tooth[int(round(i * step))] for i in range(points_per_tooth)]


def gear_outline(gear, points_per_tooth=36):
    """Closed transverse outline of every tooth, axis at the origin. Tooth 0 points along +y."""
    tooth = _tooth_polyline(gear, points_per_tooth)
    outline = []
    for index in range(gear.number_of_teeth):
        # The tooth polyline runs clockwise, so the next tooth is a negative rotation.
        angle = -2.0 * math.pi * index / gear.number_of_teeth
        cosine, sine = math.cos(angle), math.sin(angle)
        source = tooth if index == 0 else tooth[1:]
        for x_coord, y_coord in source:
            outline.append((x_coord * cosine - y_coord * sine, x_coord * sine + y_coord * cosine))
    return outline


def _rotate_z(point, angle):
    cosine, sine = math.cos(angle), math.sin(angle)
    return (point[0] * cosine - point[1] * sine, point[0] * sine + point[1] * cosine, point[2])


def _rings(outline, face_mm, helix_deg, pitch_radius, slices):
    """Transverse copies from z = 0 to z = face, twisted by the helix on the pitch cylinder."""
    twist = face_mm * math.tan(math.radians(helix_deg)) / pitch_radius if helix_deg else 0.0
    count = 1 if abs(twist) < 1.0e-9 else slices
    rings = []
    for index in range(count + 1):
        fraction = index / count
        angle = twist * fraction
        height = face_mm * fraction
        rings.append([_rotate_z((x, y, height), angle) for x, y in outline])
    return rings


def _normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    if length == 0.0:
        return (0.0, 0.0, 0.0)
    return (nx / length, ny / length, nz / length)


def _volume(triangles):
    total = 0.0
    for a, b, c in triangles:
        total += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            + a[1] * (b[2] * c[0] - b[0] * c[2])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        )
    return total / 6.0


def _triangles(rings):
    triangles = []
    count = len(rings[0])
    for lower, upper in zip(rings, rings[1:]):
        for index in range(count):
            nxt = (index + 1) % count
            triangles.append((lower[index], lower[nxt], upper[nxt]))
            triangles.append((lower[index], upper[nxt], upper[index]))
    origin_z = lambda ring: (0.0, 0.0, ring[0][2])
    for ring, outward in ((rings[0], -1), (rings[-1], 1)):
        for index in range(1, count - 1):
            if outward > 0:
                triangles.append((origin_z(ring), ring[index], ring[index + 1]))
            else:
                triangles.append((origin_z(ring), ring[index + 1], ring[index]))
    if _volume(triangles) < 0.0:
        triangles = [(c, b, a) for a, b, c in triangles]
    return triangles


def write_stl(path, triangles):
    """Binary STL. ``triangles`` is a list of 3-point faces."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        handle.write(b"gear solid".ljust(80, b"\0"))
        handle.write(struct.pack("<I", len(triangles)))
        for tri in triangles:
            handle.write(struct.pack("<3f", *_normal(*tri)))
            for point in tri:
                handle.write(struct.pack("<3f", *point))
            handle.write(struct.pack("<H", 0))
    return path


def _transform(triangles, angle, origin):
    cosine, sine = math.cos(angle), math.sin(angle)
    moved = []
    for tri in triangles:
        face = []
        for x_coord, y_coord, z_coord in tri:
            face.append((
                x_coord * cosine - y_coord * sine + origin[0],
                x_coord * sine + y_coord * cosine + origin[1],
                z_coord + origin[2],
            ))
        moved.append(tuple(face))
    return moved


def gear_stl(gear, path, slices=16, helix_deg=None):
    """Write one gear. ``helix_deg`` overrides the hand, so a mating wheel can be the opposite helix."""
    helix = gear.helix_angle if helix_deg is None else helix_deg
    outline = gear_outline(gear)
    pitch = gear.reference_diameter / 2.0
    triangles = _triangles(_rings(outline, gear.face_width, helix, pitch, slices))
    return write_stl(path, triangles)


def pair_stl(pinion, wheel, center_mm, path, slices=12):
    """Pinion at the origin, wheel at x = center, with a tooth gap facing the pinion tooth."""
    pinion_tris = _triangles(_rings(
        gear_outline(pinion), pinion.face_width, pinion.helix_angle, pinion.reference_diameter / 2.0, slices
    ))
    wheel_tris = _triangles(_rings(
        gear_outline(wheel), wheel.face_width, -wheel.helix_angle, wheel.reference_diameter / 2.0, slices
    ))
    pinion_turned = _transform(pinion_tris, -math.pi / 2.0, (0.0, 0.0, 0.0))
    gap_angle = math.pi - math.pi / wheel.number_of_teeth
    wheel_turned = _transform(wheel_tris, gap_angle, (center_mm, 0.0, 0.0))
    return write_stl(path, pinion_turned + wheel_turned)


def _closed(points):
    """Drop the repeated seam and any zero-length steps."""
    cleaned = [points[0]]
    for point in points[1:]:
        if math.hypot(point[0] - cleaned[-1][0], point[1] - cleaned[-1][1]) > 1.0e-7:
            cleaned.append(point)
    if len(cleaned) > 2 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= 1.0e-6:
        cleaned.pop()
    return cleaned


def _shoelace(points):
    area = 0.0
    for index, (x_coord, y_coord) in enumerate(points):
        x_next, y_next = points[(index + 1) % len(points)]
        area += x_coord * y_next - x_next * y_coord
    return abs(area) / 2.0


def _blank_area(gear):
    """Root-cylinder area. A real outline is larger than this, because it includes the teeth."""
    root_radius = gear.reference_diameter / 2.0 - 1.25 * gear.module
    return math.pi * root_radius * root_radius


def gear_solid(gear, helix_deg=None, points_per_tooth=24):
    """One gear as a solid, with the shaft bore. ``helix_deg`` sets the hand of the tooth."""
    from build123d import Color, Polyline, Pos, Vector, make_face
    from build123d.topology import Solid

    helix = gear.helix_angle if helix_deg is None else helix_deg
    outline = _closed(gear_outline(gear, points_per_tooth))
    area = _shoelace(outline)
    if area < 0.95 * _blank_area(gear):
        raise ValueError("tooth outline does not cover the blank")
    vectors = [Vector(x_coord, y_coord) for x_coord, y_coord in outline]
    face = make_face(Polyline(*vectors, vectors[0])).faces()[0]
    if abs(helix) < 1.0e-9:
        solid = Solid.extrude(face, (0.0, 0.0, gear.face_width))
    else:
        radius = gear.reference_diameter / 2.0
        twist = math.degrees(gear.face_width * math.tan(math.radians(helix)) / radius)
        solid = Solid.extrude_linear_with_rotation(
            face, (0.0, 0.0, 0.0), (0.0, 0.0, gear.face_width), twist
        )
    bore = Pos(0, 0, -1.0) * Solid.make_cylinder(gear.shaft_diameter / 2.0, gear.face_width + 2.0)
    solid = solid.cut(bore)
    expected = (area - math.pi * (gear.shaft_diameter / 2.0) ** 2) * gear.face_width
    if not 0.9 * expected <= solid.volume <= 1.1 * expected:
        raise ValueError("gear volume %.0f mm^3 is outside the blank" % solid.volume)
    solid.color = Color(*STEEL_RGB)
    return solid


def _stamp_step(path, description):
    """Put the design text where SolidWorks reads the file description and the product."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    safe = description.replace("'", "''")
    text = re.sub(
        r"FILE_DESCRIPTION\(\('(?:[^']|'')*'\),'2;1'\);",
        "FILE_DESCRIPTION(('%s'),'2;1');" % safe,
        text,
        count=1,
    )
    text = re.sub(
        r"PRODUCT\('((?:[^']|'')*)','(?:[^']|'')*','(?:[^']|'')*',\((#\d+)\)\);",
        lambda match: "PRODUCT('%s','%s','%s',(%s));" % (match.group(1), match.group(1), safe, match.group(2)),
        text,
    )
    path.write_text(text, encoding="utf-8")


def write_step(gear, path, label, description, helix_deg=None):
    """AP214 STEP of one gear. Returns ``(path, solid)``, or raises if the kernel is missing."""
    from build123d import export_step

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    last_error = None
    solid = None
    for points in _STEP_POINTS:
        try:
            solid = gear_solid(gear, helix_deg, points)
            break
        except Exception as error:
            last_error = error
            solid = None
    if solid is None:
        raise RuntimeError("STEP solid was not built") from last_error
    solid.label = label
    export_step(solid, path)
    _stamp_step(path, description)
    return path, solid


def write_pair_step(pinion_solid, wheel_solid, center_mm, wheel_teeth, path, label, description):
    """Pinion at the origin, wheel at the center distance, as one STEP assembly."""
    from build123d import Compound, Pos, Rot, export_step

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pinion = Rot(0, 0, -90) * pinion_solid
    gap = math.degrees(math.pi - math.pi / wheel_teeth)
    wheel = Pos(center_mm, 0, 0) * Rot(0, 0, gap) * wheel_solid
    assembly = Compound(children=[pinion, wheel], label=label)
    if assembly.is_empty:
        assembly = Compound(obj=[pinion, wheel], label=label)
    export_step(assembly, path)
    _stamp_step(path, description)
    return path


def stl_to_step(stl_path, step_path, label, description):
    """Sew a closed STL into an AP214 solid. Returns the path, or None if it is not a solid."""
    from OCP.BRep import BRep_Builder
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
    from OCP.RWStl import RWStl
    from OCP.TopoDS import TopoDS_Face, TopoDS_Shell
    from build123d import Color, export_step
    from build123d.topology import Solid

    mesh = RWStl.ReadFile_s(str(stl_path))
    face = TopoDS_Face()
    builder = BRep_Builder()
    builder.MakeFace(face, mesh)
    shell = TopoDS_Shell()
    builder.MakeShell(shell)
    builder.Add(shell, face)
    maker = BRepBuilderAPI_MakeSolid(shell)
    if not maker.IsDone():
        return None
    solid = Solid(maker.Solid())
    if not solid.volume > 0:
        return None
    solid.label = label
    solid.color = Color(*STEEL_RGB)
    step_path = Path(step_path)
    export_step(solid, step_path)
    _stamp_step(step_path, description)
    return step_path


def export_fea(transmission, folder, name):
    """Library tooth scripts for an external FEA program. Returns the written paths."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    pinion = export_gear(transmission.pinion, ExportTarget.ABAQUS, folder, name + "_pinion", "3D")
    pair = export_pair(transmission, ExportTarget.ABAQUS, folder, name + "_pair", "2D")
    return pinion, pair
