"""AGMA spur profiles from ``mechanism.SpurGear``, with lengths in millimetres.

``SpurGear`` takes a diametral pitch. Passing ``pd = 1 / module`` makes its
inch formulas return millimetres: pitch diameter ``N / pd`` is ``N * module``.
"""

import math
from pathlib import Path

import numpy as np
from mechanism import SpurGear

PROFILE_POINTS = 24


def metric_spur(teeth, module_mm, points=PROFILE_POINTS):
    """Full-depth 20° spur. ``agma=True`` sets addendum ``m`` and dedendum ``1.25 m``."""
    return SpurGear(
        N=int(teeth),
        pd=1.0 / module_mm,
        agma=True,
        pressure_angle=20,
        size=points,
        ignore_undercut=True,
    )


def tooth_xy(gear):
    """One tooth, as ``(x, y)`` in millimetres. The library stores complex points."""
    return [(float(point.real), float(point.imag)) for point in gear.tooth_profile]


def gear_polygon(gear):
    """Every tooth, closed, with tooth 0 along +y. Root gaps match ``SpurGear.plot``."""
    step = 2.0 * math.pi / gear.N
    flank_span = float(np.angle(gear.involute_reflection[0]) - np.angle(gear.involute_points[0]))
    cushion = (step - flank_span) / 2.0
    root_radius = abs(gear.tooth_profile[0])
    lead_end = float(np.angle(gear.involute_points[0]))
    trail_start = float(np.angle(gear.involute_reflection[0]))
    lead = _arc(root_radius, lead_end - cushion, lead_end, 6)
    trail = _arc(root_radius, trail_start, trail_start + cushion, 6)
    tooth = np.concatenate((lead[:-1], gear.tooth_profile, trail[1:]))
    turned = [tooth * np.exp(1j * step * index) for index in range(gear.N)]
    polygon = np.concatenate(turned)
    return [(float(point.real), float(point.imag)) for point in polygon]


def save_tooth_coordinates(gear, path):
    """One tooth in the SolidWorks curve layout the library writes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    gear.save_coordinates(file=str(path), solidworks=True)
    return path


def _arc(radius, start, end, count):
    angles = np.linspace(start, end, count)
    return radius * np.exp(1j * angles)
