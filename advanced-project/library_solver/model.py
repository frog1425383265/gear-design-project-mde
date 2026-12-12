"""Build a python-gearbox Transmission from one manual-solution mesh."""

import math
from dataclasses import dataclass

from loader.manual import MANUAL
from gearbox import (
    AssemblyCondition,
    Crowning,
    Gear,
    GearingType,
    Lubricant,
    Material,
    MaterialType,
    ShaftArrangement,
    Tool,
    Transmission,
)

# Inputs python-gearbox requires and the manual solver does not compute.
# AGMA safety uses s_ac and s_at. The ISO limits below are stored only because
# Material() rejects a material that omits them; calculate_pitting / calculate_bending
# do not read them. Viscosity is likewise required by Transmission and unused by AGMA.
SURFACE_ROUGHNESS_UM = 6.0
VISCOSITY_CST = 150.0
BORE_FRACTION = 0.25
BEARING_SPAN_OVER_FACE = 3.0
AGMA_QUALITY = 6
ISO_QUALITY_GRADE = 6.0
LIFE_HOURS = 10.0 * 250.0 * 8.0
RELIABILITY_FACTOR = 1.0  # AGMA table: fewer than 1 failure in 100. Manual KR(0.99) is ~1.002.


@dataclass(frozen=True)
class MeshDuty:
    """Numbers shared by every mesh of this homework."""

    power_kw: float
    pinion_rpm: float
    overload: float
    pressure_deg: float
    safety: float
    bending_allowable: float
    contact_allowable: float
    brinell: float
    alpha: float


def homework_duty():
    """Duty and Grade-1 allowables taken from the manual solver."""
    basis = MANUAL.basis
    bending, contact = MANUAL.factors.grade1_strengths(basis.BRINELL)
    return MeshDuty(
        power_kw=basis.POWER_W / 1000.0,
        pinion_rpm=basis.PINION_RPM,
        overload=basis.OVERLOAD_FACTOR,
        pressure_deg=basis.PRESSURE_ANGLE_DEG,
        safety=basis.SAFETY_FACTOR,
        bending_allowable=bending,
        contact_allowable=contact,
        brinell=basis.BRINELL,
        alpha=basis.ALPHA,
    )


def _material(duty):
    return Material(
        name="Grade 1 through-hardened steel, 350 HB",
        material_type=MaterialType.THROUGH_HARDENED_STEEL,
        brinell_hardness=duty.brinell,
        allowable_bending_stress_number=duty.bending_allowable,
        allowable_contact_stress_number=duty.contact_allowable,
        bending_stress_limit=duty.bending_allowable,
        contact_stress_limit=duty.contact_allowable,
    )


def _tool():
    return Tool(
        addendum_coefficient=1.0,
        dedendum_coefficient=1.25,
        root_fillet_radius_coefficient=0.38,
    )


def _gear(duty, material, tool, teeth, module_mm, helix_deg, shift):
    transverse = module_mm / math.cos(math.radians(helix_deg))
    reference = teeth * transverse
    face = duty.alpha * module_mm
    return Gear(
        tool=tool,
        material=material,
        number_of_teeth=int(teeth),
        module=module_mm,
        face_width=face,
        helix_angle=helix_deg,
        pressure_angle=duty.pressure_deg,
        profile_shift_coefficient=shift,
        quality_grade=ISO_QUALITY_GRADE,
        surface_roughness=SURFACE_ROUGHNESS_UM,
        shaft_diameter=BORE_FRACTION * reference,
        shaft_arrangement=ShaftArrangement.BETWEEN_BEARINGS_TOWARDS_TORQUED_END,
        bearing_span=max(BEARING_SPAN_OVER_FACE * face, 1.0),
        offset=0.0,
        crowning=Crowning.UNCROWNED,
        assembly_condition=AssemblyCondition.NOT_IMPROVED,
    )


def build_transmission(duty, teeth_pinion, teeth_gear, module_mm, helix_deg, pinion_shift=0.0, wheel_shift=0.0):
    """One operating pair. Profile shift defaults to zero, matching the manual meshes."""
    material = _material(duty)
    tool = _tool()
    return Transmission(
        pinion=_gear(duty, material, tool, teeth_pinion, module_mm, helix_deg, pinion_shift),
        wheel=_gear(duty, material, tool, teeth_gear, module_mm, helix_deg, wheel_shift),
        lubricant=Lubricant(name="ISO VG 150", kinematic_viscosity_40c=VISCOSITY_CST),
        pinion_speed_rpm=duty.pinion_rpm,
        power_kw=duty.power_kw,
        design_life_hours=LIFE_HOURS,
        application_factor=duty.overload,
        min_safety_factor_bending=duty.safety,
        min_safety_factor_pitting=duty.safety,
        gearing_type=GearingType.COMMERCIAL_ENCLOSED,
        agma_quality_number=AGMA_QUALITY,
        temperature_factor=1.0,
        reliability_factor=RELIABILITY_FACTOR,
    )
