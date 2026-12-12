"""Worked-example numbers for the AGMA factors and the rearranged module."""

import math

from gearbox.dourali import bending_safety, bending_stress, module_from_bending
from gearbox.factors import (
    bending_cycle_factor,
    contact_cycle_factor,
    dynamic_factor,
    grade1_strengths,
    load_distribution_factor,
    mesh_alignment_factor,
    pinion_proportion_factor,
    reliability_factor,
)
from gearbox.geometry import contact_geometry_factor, minimum_pinion_teeth


def test_grade1_hardness_350():
    bending, contact = grade1_strengths(350)
    assert bending == 0.533 * 350 + 88.3
    assert abs(bending - 274.85) < 1e-9
    assert abs(contact - 977.0) < 1e-9


def test_dynamic_factor_matches_the_si_equation():
    # V = 4.75 m/s is the pitch-line speed in the worked example at m = 3 mm.
    velocity = 4.75
    quality = 6
    exponent = 0.25 * (12 - quality) ** (2.0 / 3.0)
    coefficient = 50 + 56 * (1 - exponent)
    expected = ((coefficient + math.sqrt(200 * velocity)) / coefficient) ** exponent
    assert dynamic_factor(quality, velocity) == expected
    assert abs(expected - 1.40955) < 1e-4


def test_mesh_alignment_reproduces_the_example():
    face = 30.0
    assert abs(mesh_alignment_factor(face, "commercial") - 0.1455) < 2e-4


def test_full_load_distribution_includes_the_face_term():
    # The worked example listed C_pf = 0.0249. Eq. (14-32) also adds 0.0125*F.
    face, diameter = 30.0, 48.0
    proportion = pinion_proportion_factor(face, diameter)
    assert abs(proportion - 0.03976) < 2e-4
    distribution = load_distribution_factor(face, diameter, "commercial")
    assert abs(distribution - 1.1853) < 2e-3


def test_reliability_at_99_percent_is_one():
    assert abs(reliability_factor(0.99) - 1.0) < 0.01


def test_cycle_factors_pass_through_unity_near_1e7():
    assert abs(bending_cycle_factor(1e7) - 1.0) < 0.03
    assert abs(contact_cycle_factor(1e7) - 1.0) < 1e-3


def test_worked_example_bending_module_and_forward_stress():
    # Factors as written on the worked example. Torque 49.7 N·m, Np = 16.
    torque = 49.7e3
    module = module_from_bending(
        torque_nmm=torque, pinion_teeth=16, face_factor=10, helix_deg=0,
        overload=1.25, dynamic=1.45, size=1.0, distribution=1.1704, rim=1.0,
        geometry_j=0.27, safety=2.5, strength=274.85, cycle=0.9,
    )
    assert abs(module - 3.6675) < 1e-3
    stress = bending_stress(
        torque, 16, module, 10 * module, 1.25, 1.45, 1.0, 1.1704, 1.0, 0.27
    )
    assert abs(bending_safety(stress, 274.85, 0.9) - 2.5) < 1e-3
    stress_at_assumed = bending_stress(
        torque, 16, 3.0, 30.0, 1.25, 1.45, 1.0, 1.1704, 1.0, 0.27
    )
    assert abs(stress_at_assumed - 180.78) < 0.05


def test_interference_limit_for_ratio_6():
    assert abs(minimum_pinion_teeth(6) - 15.947) < 1e-3


def test_spur_contact_geometry_for_ratio_6():
    geometry_i = contact_geometry_factor(20, 120, 20.0, 0.0)
    cos20, sin20 = math.cos(math.radians(20)), math.sin(math.radians(20))
    expected = (cos20 * sin20 / 2.0) * (6.0 / 7.0)
    assert abs(geometry_i - expected) < 1e-12
