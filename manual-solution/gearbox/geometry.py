"""Tooth geometry: center distance, AGMA I, and the bending geometry factor J.

J is built from a rack-generated tooth. The critical section is the fillet
point whose tangent makes 30 degrees with the tooth centerline, and

    J = 1 / (Y_F * Y_S)

with the ISO 6336-3 expressions for the form factor and the stress correction.
The fillet radius in Y_S is the basic-rack tip radius. Checked against the
course chart reading J(16, 48) = 0.27.

Helical bending uses the virtual spur gear, N / cos(psi)^3, at the normal
pressure angle. Contact geometry I stays in the transverse plane.
"""

import math
from functools import lru_cache

from gearbox.basis import RACK_ADDENDUM, RACK_TIP_RADIUS


def transverse_pressure_angle(pressure_deg, helix_deg):
    pressure = math.radians(pressure_deg)
    helix = math.radians(helix_deg)
    return math.atan(math.tan(pressure) / math.cos(helix))


def transverse_module(normal_module, helix_deg):
    return normal_module / math.cos(math.radians(helix_deg))


def center_distance(normal_module, teeth_pinion, teeth_gear, helix_deg):
    """Millimetres, when normal_module is in millimetres."""
    module_t = transverse_module(normal_module, helix_deg)
    return module_t * (teeth_pinion + teeth_gear) / 2.0


def minimum_pinion_teeth(ratio, pressure_deg=20.0, addendum_factor=1.0):
    """Course interference limit. `ratio` is N_gear / N_pinion, not the module."""
    s2 = math.sin(math.radians(pressure_deg)) ** 2
    bracket = 1.0 + 2.0 * ratio
    return (2.0 * addendum_factor / (bracket * s2)) * (
        ratio + math.sqrt(ratio ** 2 + bracket * s2)
    )


def undercut(teeth_pinion, teeth_gear, pressure_deg, helix_deg):
    """True when the virtual pinion is below the course interference limit."""
    cosine = math.cos(math.radians(helix_deg))
    virtual = teeth_pinion / cosine ** 3
    limit = minimum_pinion_teeth(teeth_gear / teeth_pinion, pressure_deg)
    return virtual < limit


def _line_of_action(teeth_pinion, teeth_gear, normal_module, helix_deg, pressure_deg):
    """Length of action Z and the pitches, all in the same length unit as the module."""
    phi_t = transverse_pressure_angle(pressure_deg, helix_deg)
    module_t = transverse_module(normal_module, helix_deg)
    radius_p = teeth_pinion * module_t / 2.0
    radius_g = teeth_gear * module_t / 2.0
    base_p = radius_p * math.cos(phi_t)
    base_g = radius_g * math.cos(phi_t)
    outside_p = radius_p + normal_module
    outside_g = radius_g + normal_module
    length = (
        math.sqrt(outside_p ** 2 - base_p ** 2)
        + math.sqrt(outside_g ** 2 - base_g ** 2)
        - (radius_p + radius_g) * math.sin(phi_t)
    )
    base_pitch_t = math.pi * module_t * math.cos(phi_t)
    normal_base_pitch = math.pi * normal_module * math.cos(math.radians(pressure_deg))
    return length, base_pitch_t, normal_base_pitch, phi_t


def contact_geometry_factor(teeth_pinion, teeth_gear, pressure_deg, helix_deg):
    """AGMA I (ZI). Spur load-sharing ratio is 1. Helical uses p_N / (0.95 Z)."""
    length, _, normal_base_pitch, phi_t = _line_of_action(
        teeth_pinion, teeth_gear, 1.0, helix_deg, pressure_deg
    )
    if helix_deg == 0.0:
        sharing = 1.0
    else:
        sharing = normal_base_pitch / (0.95 * length)
    ratio = teeth_gear / teeth_pinion
    return (math.cos(phi_t) * math.sin(phi_t) / (2.0 * sharing)) * (ratio / (ratio + 1.0))


def contact_ratio(teeth_pinion, teeth_gear, pressure_deg, helix_deg):
    length, base_pitch_t, _, _ = _line_of_action(
        teeth_pinion, teeth_gear, 1.0, helix_deg, pressure_deg
    )
    return length / base_pitch_t


def face_contact_ratio(face_factor, helix_deg):
    """m_F = b sin(psi) / (pi m_n) = alpha * sin(psi) / pi. Zero for spur."""
    if helix_deg == 0.0:
        return 0.0
    return face_factor * math.sin(math.radians(helix_deg)) / math.pi


def _rack_to_gear(along_rack, into_gear, roll, pitch_radius):
    # into_gear > 0 is toward the gear center. along_rack = 0 is the tooth center.
    shift = along_rack - pitch_radius * roll
    cosine, sine = math.cos(roll), math.sin(roll)
    radial = pitch_radius - into_gear
    return radial * cosine - shift * sine, radial * sine + shift * cosine


def _cutter_edge(pressure, tip_radius):
    depth = RACK_ADDENDUM - tip_radius
    center_u = math.pi / 4.0 + depth * math.tan(pressure) + tip_radius / math.cos(pressure)
    flank_u = center_u - tip_radius * math.cos(pressure)
    flank_v = depth + tip_radius * math.sin(pressure)
    edge = []
    flank_count, arc_count = 36, 24
    for index in range(flank_count):
        depth_i = -1.05 + (flank_v + 1.05) * index / (flank_count - 1)
        edge.append((math.pi / 4.0 + depth_i * math.tan(pressure), depth_i))
    start = math.atan2(flank_v - depth, flank_u - center_u)
    for index in range(1, arc_count):
        angle = start + (math.pi / 2.0 - start) * index / (arc_count - 1)
        edge.append((
            center_u + tip_radius * math.cos(angle),
            depth + tip_radius * math.sin(angle),
        ))
    return edge


def _line_angle(dx, dy):
    absolute = abs(math.degrees(math.atan2(dy, dx))) % 180.0
    return min(absolute, 180.0 - absolute)


def _profile(teeth, pressure):
    pitch_radius = teeth / 2.0
    edge = _cutter_edge(pressure, RACK_TIP_RADIUS)
    bins = {}
    samples = 600
    span = 1.25
    for index in range(samples):
        roll = -span + 2.0 * span * index / (samples - 1)
        for along, into in edge:
            x_coord, y_coord = _rack_to_gear(along, into, roll, pitch_radius)
            radius = math.hypot(x_coord, y_coord)
            theta = math.atan2(y_coord, x_coord)
            if theta < 0.0 or theta > math.pi / teeth * 0.92:
                continue
            if radius > pitch_radius + 1.15 or radius < pitch_radius - 1.45:
                continue
            key = int(round(theta * 5000.0))
            if key not in bins or radius < bins[key][0]:
                bins[key] = (radius, x_coord, y_coord, theta)
    return [bins[key] for key in sorted(bins, key=lambda item: bins[item][3])]


def _critical_section(points, teeth, pitch_radius):
    best = None
    limit = 0.80 * math.pi / teeth
    for index in range(2, len(points) - 2):
        radius, x_coord, y_coord, theta = points[index]
        if radius > pitch_radius - 0.85 or theta > limit:
            continue
        dx = points[index + 1][1] - points[index - 1][1]
        dy = points[index + 1][2] - points[index - 1][2]
        error = abs(_line_angle(dx, dy) - 30.0)
        if best is None or error < best[0]:
            best = (error, x_coord, y_coord)
    if best is None or best[0] > 8.0:
        raise ValueError("no 30-degree fillet point for %s teeth" % teeth)
    return best[1], best[2]


def _load_intersection(teeth, mate, pressure, x_section, y_section):
    pitch_p = teeth / 2.0
    pitch_g = mate / 2.0
    base_p = pitch_p * math.cos(pressure)
    base_g = pitch_g * math.cos(pressure)
    approach = math.sqrt((pitch_g + 1.0) ** 2 - base_g ** 2) - pitch_g * math.sin(pressure)
    recess = math.sqrt((pitch_p + 1.0) ** 2 - base_p ** 2) - pitch_p * math.sin(pressure)
    base_pitch = math.pi * math.cos(pressure)
    station = min(recess, max(-approach, base_pitch - approach))
    radius = math.sqrt(base_p ** 2 + (pitch_p * math.sin(pressure) + station) ** 2)
    radius = min(max(radius, base_p * 1.001), pitch_p + 1.0)

    def half_angle(radius_i):
        local = math.acos(max(-1.0, min(1.0, base_p / radius_i)))
        return (
            math.pi / (2.0 * teeth)
            + (math.tan(pressure) - pressure)
            - (math.tan(local) - local)
        )

    theta = half_angle(radius)
    load_x = radius * math.cos(theta)
    load_y = radius * math.sin(theta)
    step = 1.0e-4
    theta_2 = half_angle(radius + step)
    tangent_x = (radius + step) * math.cos(theta_2) - load_x
    tangent_y = (radius + step) * math.sin(theta_2) - load_y
    scale = math.hypot(tangent_x, tangent_y)
    tangent_x /= scale
    tangent_y /= scale
    normal_a = (-tangent_y, tangent_x)
    normal_b = (tangent_y, -tangent_x)
    normal = normal_a if normal_a[1] < normal_b[1] else normal_b
    if abs(normal[1]) < 1.0e-9:
        raise ValueError("load line is parallel to the tooth centerline")
    parameter = -load_y / normal[1]
    intersect_x = load_x + parameter * normal[0]
    load_angle = math.acos(min(1.0, abs(normal[1])))
    thickness = 2.0 * y_section
    moment_arm = abs(intersect_x - x_section)
    return thickness, moment_arm, load_angle


@lru_cache(maxsize=None)
def _spur_j(teeth_key, mate_key):
    teeth = float(teeth_key)
    mate = float(mate_key)
    pressure = math.radians(20.0)
    points = _profile(teeth, pressure)
    section_x, section_y = _critical_section(points, teeth, teeth / 2.0)
    thickness, moment_arm, load_angle = _load_intersection(
        teeth, mate, pressure, section_x, section_y
    )
    form = (6.0 * moment_arm * math.cos(load_angle)) / (
        thickness ** 2 * math.cos(pressure)
    )
    slenderness = thickness / moment_arm
    notch = thickness / (2.0 * RACK_TIP_RADIUS)
    correction = (1.2 + 0.13 * slenderness) * notch ** (
        1.0 / (1.21 + 2.3 / slenderness)
    )
    return 1.0 / (form * correction)


def bending_geometry_factor(teeth, mate, helix_deg, pressure_deg=20.0):
    """AGMA J for this member. `mate` is the tooth count of the meshing gear."""
    if abs(pressure_deg - 20.0) > 1.0e-9:
        raise ValueError("bending geometry factor is generated for 20 degrees")
    cosine = math.cos(math.radians(helix_deg))
    virtual = cosine ** 3
    return _spur_j(round(teeth / virtual, 5), round(mate / virtual, 5))
