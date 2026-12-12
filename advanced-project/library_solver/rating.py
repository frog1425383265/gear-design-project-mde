"""Rate a manual-solution mesh with AGMA 2001-D04 and, if needed, step up the ISO module."""

import math
from dataclasses import dataclass

from loader.manual import MANUAL
from gearbox.optimization import minimum_contact_stress_profile_shifts
from gearbox.standards.agma2101 import calculate_bending, calculate_pitting
from library_solver.model import build_transmission, homework_duty

DUTY = homework_duty()


@dataclass(frozen=True)
class LibraryMesh:
    """AGMA 2001 result at one normal module. Stresses are MPa, lengths are mm."""

    module_mm: float
    face_mm: float
    center_mm: float
    sigma_b1: float
    sigma_b2: float
    sigma_c: float
    n_b1: float
    n_b2: float
    n_c1: float
    n_c2: float
    n_min: float
    j1: float
    j2: float
    geometry_i: float
    kv: float
    kh: float
    pinion_shift: float
    wheel_shift: float
    transmission: object


def _iso_modules():
    return list(MANUAL.basis.ISO_MODULES_MM)


def rate_mesh(teeth_pinion, teeth_gear, module_mm, helix_deg, pinion_shift=0.0, wheel_shift=0.0):
    """AGMA bending and pitting at a given module and profile shift."""
    transmission = build_transmission(
        DUTY, teeth_pinion, teeth_gear, module_mm, helix_deg, pinion_shift, wheel_shift
    )
    bending = calculate_bending(transmission)
    pitting = calculate_pitting(transmission)
    safeties = (
        bending.safety_factor_pinion,
        bending.safety_factor_wheel,
        pitting.safety_factor_pinion,
        pitting.safety_factor_wheel,
    )
    if any(value is None for value in safeties):
        raise RuntimeError("AGMA safety factors need s_at and s_ac on both materials")
    stresses = (
        bending.bending_stress_pinion,
        bending.bending_stress_wheel,
        pitting.contact_stress,
    )
    if any(isinstance(value, complex) or not math.isfinite(value) for value in stresses + safeties):
        raise ValueError("AGMA stress is not real for this profile shift")
    return LibraryMesh(
        module_mm=module_mm,
        face_mm=transmission.net_face_width,
        center_mm=abs(transmission.working_center_distance),
        sigma_b1=bending.bending_stress_pinion,
        sigma_b2=bending.bending_stress_wheel,
        sigma_c=pitting.contact_stress,
        n_b1=safeties[0],
        n_b2=safeties[1],
        n_c1=safeties[2],
        n_c2=safeties[3],
        n_min=min(safeties),
        j1=bending.bending_geometry_factor_pinion,
        j2=bending.bending_geometry_factor_wheel,
        geometry_i=pitting.pitting_geometry_factor,
        kv=bending.dynamic_factor,
        kh=bending.load_distribution_factor,
        pinion_shift=pinion_shift,
        wheel_shift=wheel_shift,
        transmission=transmission,
    )


def recommend_mesh(row):
    """Smallest ISO module at or above the manual module that keeps AGMA n >= 2 at zero shift."""
    candidates = [module for module in _iso_modules() if module >= row["mn_mm"] - 1.0e-9]
    if not candidates:
        raise RuntimeError("manual module %.3f mm is above the ISO series" % row["mn_mm"])
    rated = None
    for module in candidates:
        rated = rate_mesh(row["N1"], row["N2"], module, row["psi_deg"])
        if rated.n_min + 1.0e-6 >= DUTY.safety:
            return rated
    raise RuntimeError(
        "AGMA n_min stayed below %.1f up to module %.1f mm for N1=%s"
        % (DUTY.safety, candidates[-1], row["N1"])
    )


def _rerate(mesh, pinion_shift, wheel_shift):
    pinion = mesh.transmission.pinion
    return rate_mesh(
        pinion.number_of_teeth,
        mesh.transmission.wheel.number_of_teeth,
        mesh.module_mm,
        pinion.helix_angle,
        pinion_shift,
        wheel_shift,
    )


def _feasible_pinion_shifts(mesh):
    """Widest pinion-shift interval that meets the library tip-land and contact-ratio limits.

    A shift whose tip lies inside the base circle makes the library raise. That shift is treated
    as infeasible, which is the constraint the library meant to apply.
    """
    from numpy import linspace
    from gearbox.optimization import (
        DEFAULT_MINIMUM_CONTACT_RATIO,
        DEFAULT_MINIMUM_TIP_LAND,
        _geometry_margin,
    )

    transmission = mesh.transmission
    low = transmission.pinion.minimum_profile_shift_coefficient
    high = transmission.profile_shift_sum - transmission.wheel.minimum_profile_shift_coefficient
    if high < low:
        raise RuntimeError("no profile-shift sum avoids undercut on both gears")

    def margin(shift):
        try:
            return _geometry_margin(
                transmission, shift, DEFAULT_MINIMUM_TIP_LAND, DEFAULT_MINIMUM_CONTACT_RATIO
            )
        except (ValueError, ArithmeticError):
            return -1.0

    grid = [float(shift) for shift in linspace(low, high, 400)]
    feasible = [margin(shift) >= 0.0 for shift in grid]
    if not any(feasible):
        raise RuntimeError("no profile shift met the tip-land and contact-ratio limits")
    runs = []
    start = None
    for index, ok in enumerate(feasible + [False]):
        if ok and start is None:
            start = index
        elif not ok and start is not None:
            runs.append((start, index - 1))
            start = None
    first, last = max(runs, key=lambda run: run[1] - run[0])
    return grid[first], grid[last]


def shift_for_contact(mesh):
    """Profile shifts that minimise AGMA contact stress. The shift sum, and so the center distance, stays put."""
    from gearbox.enums import Standard

    try:
        shifts = minimum_contact_stress_profile_shifts(mesh.transmission, Standard.AGMA)
        return _rerate(mesh, shifts.pinion, shifts.wheel)
    except (ValueError, RuntimeError, ArithmeticError):
        return _lowest_contact(mesh)


def shift_for_bending(mesh):
    """Largest pinion shift the library allows. That thickens the pinion root and lowers its bending stress."""
    from gearbox.optimization import maximum_profile_shifts

    try:
        shifts = maximum_profile_shifts(mesh.transmission)
        return _rerate(mesh, shifts.pinion, shifts.wheel)
    except (ValueError, RuntimeError, ArithmeticError):
        _, high = _feasible_pinion_shifts(mesh)
        total = mesh.transmission.profile_shift_sum
        return _rerate(mesh, high, total - high)


def optimize_selected(mesh):
    """Both library profile-shift results for one final design."""
    return shift_for_contact(mesh), shift_for_bending(mesh)


def _lowest_contact(mesh, samples=41):
    from numpy import linspace

    low, high = _feasible_pinion_shifts(mesh)
    total = mesh.transmission.profile_shift_sum
    best = None
    for shift in linspace(low, high, samples):
        try:
            rated = _rerate(mesh, float(shift), total - float(shift))
        except (ValueError, ArithmeticError, TypeError):
            continue
        if best is None or rated.sigma_c < best.sigma_c:
            best = rated
    if best is None:
        raise RuntimeError("no profile shift met the tip-land and contact-ratio limits")
    return best
