"""Closed-form module from the AGMA stress equations, and the forward check.

Hand derivation on the course slides, extended to a helix. Face width is
b = alpha * m_n and the transverse module is m_n / cos(psi). Spur is psi = 0.

Bending, solved for the normal module in millimetres (torque in N·mm):

    m_n^3 = (2T / (alpha * N1)) * cos(psi)^2 * Ko * Kv * Ks
            * (KH * KB / YJ) * (SF / St) * (Ytheta * YZ / YN)

Contact:

    m_n^3 = (2T / (alpha * N1^2)) * cos(psi)^2 * Ko * Kv * Ks * KH
            * (ZR / ZI) * ZE^2 * (SH / Sc * Ytheta * YZ / (ZN * ZW))^2

`2T / N1` is the same number for the pinion and the gear, so both members
use the pinion torque and the pinion tooth count in that product. J, YN,
ZN, and ZW stay with the member being checked.
"""

import math


def _cube_root(value):
    if value <= 0.0:
        raise ValueError("module expression must be positive, got %s" % value)
    return value ** (1.0 / 3.0)


def module_from_bending(torque_nmm, pinion_teeth, face_factor, helix_deg,
                        overload, dynamic, size, distribution, rim,
                        geometry_j, safety, strength, cycle,
                        temperature=1.0, reliability=1.0):
    cos_psi = math.cos(math.radians(helix_deg))
    shared = 2.0 * torque_nmm / pinion_teeth
    inside = (
        (shared / face_factor) * cos_psi ** 2
        * overload * dynamic * size
        * (distribution * rim / geometry_j)
        * (safety / strength)
        * (temperature * reliability / cycle)
    )
    return _cube_root(inside)


def module_from_contact(torque_nmm, pinion_teeth, face_factor, helix_deg,
                        overload, dynamic, size, distribution,
                        surface, geometry_i, elastic,
                        safety, strength, cycle, hardness_ratio,
                        temperature=1.0, reliability=1.0):
    cos_psi = math.cos(math.radians(helix_deg))
    allowable_ratio = (safety / strength) * (temperature * reliability) / (
        cycle * hardness_ratio
    )
    inside = (
        (2.0 * torque_nmm) / (face_factor * pinion_teeth ** 2)
        * cos_psi ** 2
        * overload * dynamic * size * distribution
        * (surface / geometry_i)
        * elastic ** 2
        * allowable_ratio ** 2
    )
    return _cube_root(inside)


def bending_stress(torque_nmm, pinion_teeth, module_t, face_mm,
                   overload, dynamic, size, distribution, rim, geometry_j):
    """Bending stress in MPa. module_t and face_mm in mm, torque in N·mm."""
    tangential = 2.0 * torque_nmm / (pinion_teeth * module_t)
    return (
        tangential * overload * dynamic * size
        * (distribution * rim)
        / (face_mm * module_t * geometry_j)
    )


def contact_stress(torque_nmm, pinion_teeth, module_t, face_mm,
                   overload, dynamic, size, distribution,
                   surface, geometry_i, elastic):
    """Contact stress in MPa."""
    diameter = pinion_teeth * module_t
    tangential = 2.0 * torque_nmm / diameter
    inside = (
        tangential * overload * dynamic * size * distribution
        * surface / (diameter * face_mm * geometry_i)
    )
    return elastic * math.sqrt(inside)


def bending_safety(stress, strength, cycle, temperature=1.0, reliability=1.0):
    """Factor of safety from the adjusted strength over the computed stress."""
    return strength * cycle / (temperature * reliability * stress)


def contact_safety(stress, strength, cycle, hardness_ratio, temperature=1.0, reliability=1.0):
    return strength * cycle * hardness_ratio / (temperature * reliability * stress)
