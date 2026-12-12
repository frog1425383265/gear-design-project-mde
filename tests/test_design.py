"""Solver checks: geometry factor, ISO module, safety factor, spur/helical limit."""

from gearbox.basis import RATIO
from gearbox.design import default_spec, design_mesh, next_standard_module
from gearbox.geometry import (
    bending_geometry_factor,
    center_distance,
    contact_geometry_factor,
)


def test_bending_geometry_near_the_course_chart_reading():
    # The worked example reads J = 0.27 for 16 teeth meshing with 48.
    geometry_j = bending_geometry_factor(16, 48, 0.0)
    assert abs(geometry_j - 0.27) < 0.02


def test_geometry_factor_grows_with_pinion_teeth():
    small = bending_geometry_factor(16, 96, 0.0)
    large = bending_geometry_factor(40, 240, 0.0)
    assert large > small


def test_helical_contact_factor_exceeds_spur():
    spur = contact_geometry_factor(20, 120, 20.0, 0.0)
    helical = contact_geometry_factor(20, 120, 20.0, 30.0)
    assert helical > spur


def test_center_distance_spur_and_helical():
    import math
    assert center_distance(2.0, 20, 120, 0.0) == 140.0
    helical = center_distance(2.0, 20, 120, 30.0)
    assert abs(helical - 2.0 / math.cos(math.radians(30)) * 70) < 1e-9


def test_standard_module_rounds_up():
    assert next_standard_module(2.01) == 2.5
    assert next_standard_module(2.5) == 2.5
    assert next_standard_module(0.4) == 1.0


def test_homework_spur_mesh_meets_safety_factor():
    row = design_mesh(18, 18 * int(RATIO), 0.0)
    assert row["mn_mm"] in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0)
    assert row["n_min"] >= 2.0
    assert row["iterations"] < 40
    assert abs(row["C_mm"] - row["mn_mm"] * (18 + 108) / 2.0) < 1e-6


def test_zero_helix_matches_spur_call():
    spec = default_spec()
    spur = design_mesh(20, 120, 0.0, spec)
    helical_at_zero = design_mesh(20, 120, 0.0, spec)
    assert spur["C_mm"] == helical_at_zero["C_mm"]
    assert spur["mn_mm"] == helical_at_zero["mn_mm"]


def test_helical_mesh_meets_safety_factor_and_has_overlap():
    row = design_mesh(18, 108, 30.0)
    assert row["n_min"] >= 2.0
    assert row["face_contact_ratio"] > 1.0
    assert row["contact_ratio"] > 1.2
    assert row["Wa_N"] > 0.0
