"""Design choices for the 3 kW, 3000/500 rpm single-stage reducer.

The assignment fixes power, speeds, and the factor of safety. Material,
quality, life, face width, and the helical angle are selections.
"""

import math

POWER_W = 3000.0
PINION_RPM = 3000.0
GEAR_RPM = 500.0
RATIO = PINION_RPM / GEAR_RPM

SAFETY_FACTOR = 2.0
PRESSURE_ANGLE_DEG = 20.0
HELIX_ANGLE_DEG = 30.0

# Face width b = ALPHA * normal module. Course range is about 8 to 16.
ALPHA = 12.0

# Grade 1 through-hardened steel, both members, Shigley Table 14-3 formulas
# as written on the course slide. Equal hardness => hardness-ratio factor = 1.
BRINELL = 350.0

# 10 years, 250 days/year, 8 h/day, same life basis as the course example.
LIFE_YEARS = 10.0
LIFE_DAYS_PER_YEAR = 250.0
LIFE_HOURS_PER_DAY = 8.0

# Uniform power source, moderate shock driven machine (course example).
OVERLOAD_FACTOR = 1.25
# Commercial enclosed gearing. Course example uses Qv = 6 and Ks = 1.
QUALITY_NUMBER = 6
SIZE_FACTOR = 1.0
RIM_FACTOR = 1.0
RELIABILITY = 0.99
TEMPERATURE_FACTOR = 1.0
SURFACE_CONDITION_FACTOR = 1.0

# AGMA steel-on-steel elastic coefficient, sqrt(MPa). Shigley Table 14-8.
ELASTIC_COEFFICIENT = 191.0

# Uncrowned, straddle-mounted pinion, commercial enclosed, not lapped.
CROWNED = False
STRADDLE_MOUNTED = True
MESH_CONDITION = "commercial"
ADJUSTED_AT_ASSEMBLY = False

# ISO 54 first-choice modules, mm. The design rounds the required module up.
ISO_MODULES_MM = (
    1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0,
    8.0, 10.0, 12.0, 16.0, 20.0, 25.0, 32.0, 40.0, 50.0,
)

# Basic rack used for the bending geometry factor (ISO 53 profile A).
RACK_ADDENDUM = 1.25
RACK_TIP_RADIUS = 0.38


def pinion_torque_nmm(power_w=POWER_W, pinion_rpm=PINION_RPM):
    """Pinion torque in N·mm. Stress formulas below use millimetres."""
    omega = pinion_rpm * 2.0 * math.pi / 60.0
    return (power_w / omega) * 1000.0


def life_cycles(rpm, years=LIFE_YEARS, days=LIFE_DAYS_PER_YEAR, hours=LIFE_HOURS_PER_DAY):
    return years * days * hours * 60.0 * rpm
