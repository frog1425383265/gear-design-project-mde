"""AGMA factors used by the course notes (Shigley SI forms).

Kv, Km, YN, ZN, KR, and the Grade 1 strength fits are the equations on the
slides. The size factor is 1, which is what the notes use when no size
penalty has been established.
"""

import math

from gearbox.basis import ELASTIC_COEFFICIENT

INCH_MM = 25.4

# Shigley Table 14-9. Face width F is in inches.
# Commercial row is the one that reproduces C_ma = 0.1455 in the course example.
MESH_ALIGNMENT = {
    "open": (0.247, 0.0167, -0.765e-4),
    "commercial": (0.127, 0.0158, -0.930e-4),
    "precision": (0.0675, 0.0128, -0.926e-4),
    "extra_precision": (0.00360, 0.0102, -0.822e-4),
}


def grade1_strengths(brinell):
    """Allowable bending St and contact Sc, MPa, Grade 1 through-hardened."""
    bending = 0.533 * brinell + 88.3
    contact = 2.22 * brinell + 200.0
    return bending, contact


def pitch_line_velocity(diameter_mm, rpm):
    """Pitch-line speed in m/s."""
    return math.pi * diameter_mm * rpm / 60000.0


def dynamic_factor(quality, velocity_mps):
    """Kv from the SI branch of the course equation. velocity in m/s."""
    if quality >= 12:
        return 1.0
    if quality <= 0:
        raise ValueError("AGMA quality number must be positive")
    exponent = 0.25 * (12.0 - quality) ** (2.0 / 3.0)
    coefficient = 50.0 + 56.0 * (1.0 - exponent)
    return ((coefficient + math.sqrt(200.0 * velocity_mps)) / coefficient) ** exponent


def pinion_proportion_factor(face_mm, pinion_diameter_mm):
    """C_pf. Shigley Eq. (14-32), with F/(10d) held at 0.05 when it is smaller."""
    face_in = face_mm / INCH_MM
    diameter_in = pinion_diameter_mm / INCH_MM
    proportion = face_in / (10.0 * diameter_in)
    if proportion < 0.05:
        proportion = 0.05
    if face_in <= 1.0:
        return proportion - 0.025
    if face_in <= 17.0:
        return proportion - 0.0375 + 0.0125 * face_in
    return proportion - 0.1109 + 0.0207 * face_in - 0.000228 * face_in ** 2


def mesh_alignment_factor(face_mm, condition):
    face_in = face_mm / INCH_MM
    intercept, linear, quadratic = MESH_ALIGNMENT[condition]
    return max(0.0, intercept + linear * face_in + quadratic * face_in ** 2)


def load_distribution_factor(face_mm, pinion_diameter_mm, condition,
                             crowned=False, straddle=True, adjusted=False):
    """Km (KH). Uncrowned C_mc = 1, straddle-mounted C_pm = 1, C_e = 1."""
    crown = 0.8 if crowned else 1.0
    proportion_modifier = 1.0 if straddle else 1.1
    alignment = mesh_alignment_factor(face_mm, condition)
    mesh = 0.8 if adjusted else 1.0
    pinion_factor = pinion_proportion_factor(face_mm, pinion_diameter_mm)
    return 1.0 + crown * (pinion_factor * proportion_modifier + alignment * mesh)


def bending_cycle_factor(cycles):
    """YN, nominal curve on Shigley Fig. 14-14. Strengths are quoted at 1e7 cycles."""
    cycles = max(cycles, 1.0e3)
    if cycles < 3.0e6:
        return 6.1514 * cycles ** (-0.1192)
    return 1.3558 * cycles ** (-0.0178)


def contact_cycle_factor(cycles):
    """ZN, nominal curve on Shigley Fig. 14-15."""
    cycles = max(cycles, 1.0e4)
    if cycles <= 1.0e7:
        return 2.466 * cycles ** (-0.056)
    return 1.4488 * cycles ** (-0.023)


def reliability_factor(reliability):
    """KR (YZ). Shigley Eq. (14-38)."""
    if reliability < 0.5 or reliability >= 1.0:
        raise ValueError("reliability must lie in [0.5, 1)")
    if reliability < 0.99:
        return 0.658 - 0.0759 * math.log(1.0 - reliability)
    return 0.50 - 0.109 * math.log(1.0 - reliability)


def hardness_ratio_factor(pinion_hb, gear_hb, ratio):
    """ZW. Applied to the gear only. Equal hardness gives 1."""
    hardness_ratio = pinion_hb / gear_hb
    if hardness_ratio < 1.2:
        return 1.0
    if hardness_ratio <= 1.7:
        slope = 8.98e-3 * hardness_ratio - 8.29e-3
    else:
        slope = 0.00698
    return 1.0 + slope * (ratio - 1.0)


def elastic_coefficient(elastic_p, nu_p, elastic_g, nu_g):
    """ZE in sqrt(MPa) when moduli are in MPa."""
    compliance = (1.0 - nu_p ** 2) / elastic_p + (1.0 - nu_g ** 2) / elastic_g
    return (math.pi * compliance) ** (-0.5)


def steel_elastic_coefficient():
    return ELASTIC_COEFFICIENT
