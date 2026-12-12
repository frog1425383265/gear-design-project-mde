"""Fixed-point module, then the next ISO module that keeps both safety factors."""

import math

from gearbox import basis
from gearbox import dourali
from gearbox import factors
from gearbox import geometry

GOVERNING_NAMES = (
    "bending_pinion",
    "bending_gear",
    "contact_pinion",
    "contact_gear",
)


def default_spec():
    torque = basis.pinion_torque_nmm()
    return {
        "torque_nmm": torque,
        "pinion_rpm": basis.PINION_RPM,
        "alpha": basis.ALPHA,
        "pressure_deg": basis.PRESSURE_ANGLE_DEG,
        "safety": basis.SAFETY_FACTOR,
        "pinion_hb": basis.BRINELL,
        "gear_hb": basis.BRINELL,
        "years": basis.LIFE_YEARS,
        "days": basis.LIFE_DAYS_PER_YEAR,
        "hours": basis.LIFE_HOURS_PER_DAY,
        "overload": basis.OVERLOAD_FACTOR,
        "quality": basis.QUALITY_NUMBER,
        "size": basis.SIZE_FACTOR,
        "rim": basis.RIM_FACTOR,
        "reliability": factors.reliability_factor(basis.RELIABILITY),
        "temperature": basis.TEMPERATURE_FACTOR,
        "surface": basis.SURFACE_CONDITION_FACTOR,
        "elastic": basis.ELASTIC_COEFFICIENT,
        "crowned": basis.CROWNED,
        "straddle": basis.STRADDLE_MOUNTED,
        "mesh_condition": basis.MESH_CONDITION,
        "adjusted": basis.ADJUSTED_AT_ASSEMBLY,
    }


def next_standard_module(required_mm, series=basis.ISO_MODULES_MM):
    for module in series:
        if module >= required_mm - 1.0e-9:
            return module
    raise ValueError("required module %.3f mm is above the ISO series" % required_mm)


def _larger_standard_module(module_mm, series=basis.ISO_MODULES_MM):
    for module in series:
        if module > module_mm + 1.0e-9:
            return module
    raise ValueError("no larger ISO module above %.3f mm" % module_mm)


def _state_at(module_n, teeth_pinion, helix_deg, pinion_rpm, spec):
    module_t = geometry.transverse_module(module_n, helix_deg)
    face = spec["alpha"] * module_n
    diameter = teeth_pinion * module_t
    velocity = factors.pitch_line_velocity(diameter, pinion_rpm)
    return {
        "module_t": module_t,
        "face": face,
        "diameter": diameter,
        "velocity": velocity,
        "dynamic": factors.dynamic_factor(spec["quality"], velocity),
        "distribution": factors.load_distribution_factor(
            face, diameter, spec["mesh_condition"],
            crowned=spec["crowned"], straddle=spec["straddle"], adjusted=spec["adjusted"],
        ),
    }


def _member(teeth, mate, helix_deg, bending_strength, contact_strength, cycles, hardness, geometry_i):
    return {
        "J": geometry.bending_geometry_factor(teeth, mate, helix_deg),
        "I": geometry_i,
        "St": bending_strength,
        "Sc": contact_strength,
        "YN": factors.bending_cycle_factor(cycles),
        "ZN": factors.contact_cycle_factor(cycles),
        "ZW": hardness,
    }


def _required_modules(state, torque, teeth_pinion, helix_deg, spec, member):
    common = dict(
        torque_nmm=torque,
        pinion_teeth=teeth_pinion,
        face_factor=spec["alpha"],
        helix_deg=helix_deg,
        overload=spec["overload"],
        dynamic=state["dynamic"],
        size=spec["size"],
        distribution=state["distribution"],
        temperature=spec["temperature"],
        reliability=spec["reliability"],
    )
    bending = [
        dourali.module_from_bending(
            rim=spec["rim"], geometry_j=item["J"], safety=spec["safety"],
            strength=item["St"], cycle=item["YN"], **common
        )
        for item in member
    ]
    contact = [
        dourali.module_from_contact(
            surface=spec["surface"], geometry_i=item["I"], elastic=spec["elastic"],
            safety=spec["safety"], strength=item["Sc"], cycle=item["ZN"],
            hardness_ratio=item["ZW"], **common
        )
        for item in member
    ]
    ordered = (bending[0], bending[1], contact[0], contact[1])
    governing = GOVERNING_NAMES[max(range(4), key=lambda index: ordered[index])]
    return ordered, governing


def _stresses(state, torque, teeth_pinion, spec, member):
    bending = []
    for item in member:
        bending.append(dourali.bending_stress(
            torque, teeth_pinion, state["module_t"], state["face"],
            spec["overload"], state["dynamic"], spec["size"], state["distribution"],
            spec["rim"], item["J"],
        ))
    contact = dourali.contact_stress(
        torque, teeth_pinion, state["module_t"], state["face"],
        spec["overload"], state["dynamic"], spec["size"], state["distribution"],
        spec["surface"], member[0]["I"], spec["elastic"],
    )
    safety = [
        dourali.bending_safety(
            bending[0], member[0]["St"], member[0]["YN"], spec["temperature"], spec["reliability"]
        ),
        dourali.bending_safety(
            bending[1], member[1]["St"], member[1]["YN"], spec["temperature"], spec["reliability"]
        ),
        dourali.contact_safety(
            contact, member[0]["Sc"], member[0]["ZN"], member[0]["ZW"],
            spec["temperature"], spec["reliability"],
        ),
        dourali.contact_safety(
            contact, member[1]["Sc"], member[1]["ZN"], member[1]["ZW"],
            spec["temperature"], spec["reliability"],
        ),
    ]
    return bending, contact, safety


def iterate_module(torque, teeth_pinion, helix_deg, pinion_rpm, spec, member):
    module = 2.0
    governing = GOVERNING_NAMES[0]
    for iteration in range(1, 41):
        state = _state_at(module, teeth_pinion, helix_deg, pinion_rpm, spec)
        candidates, governing = _required_modules(
            state, torque, teeth_pinion, helix_deg, spec, member
        )
        updated = max(candidates)
        if abs(updated - module) <= 1.0e-5 * updated:
            return updated, governing, iteration
        module = updated
    raise RuntimeError("module iteration did not converge for N1=%s" % teeth_pinion)


def design_mesh(teeth_pinion, teeth_gear, helix_deg, spec=None):
    """One mesh. Iterate the normal module, raise it to ISO, recheck safety."""
    spec = default_spec() if spec is None else spec
    torque = spec["torque_nmm"]
    pinion_rpm = spec["pinion_rpm"]
    gear_rpm = pinion_rpm * teeth_pinion / teeth_gear
    pressure = spec["pressure_deg"]
    geometry_i = geometry.contact_geometry_factor(
        teeth_pinion, teeth_gear, pressure, helix_deg
    )
    strength_p, contact_p = factors.grade1_strengths(spec["pinion_hb"])
    strength_g, contact_g = factors.grade1_strengths(spec["gear_hb"])
    cycles_p = basis.life_cycles(pinion_rpm, spec["years"], spec["days"], spec["hours"])
    cycles_g = basis.life_cycles(gear_rpm, spec["years"], spec["days"], spec["hours"])
    ratio = teeth_gear / teeth_pinion
    hardness = factors.hardness_ratio_factor(spec["pinion_hb"], spec["gear_hb"], ratio)
    member = (
        _member(teeth_pinion, teeth_gear, helix_deg, strength_p, contact_p, cycles_p, 1.0, geometry_i),
        _member(teeth_gear, teeth_pinion, helix_deg, strength_g, contact_g, cycles_g, hardness, geometry_i),
    )
    required, governing, iterations = iterate_module(
        torque, teeth_pinion, helix_deg, pinion_rpm, spec, member
    )
    module_n = next_standard_module(required)
    while True:
        state = _state_at(module_n, teeth_pinion, helix_deg, pinion_rpm, spec)
        bending, contact, safety = _stresses(state, torque, teeth_pinion, spec, member)
        if min(safety) + 1.0e-6 >= spec["safety"]:
            break
        module_n = _larger_standard_module(module_n)
    return _pack(
        teeth_pinion, teeth_gear, helix_deg, spec, required, module_n, governing,
        iterations, state, bending, contact, safety, member, gear_rpm,
    )


def _pack(teeth_pinion, teeth_gear, helix_deg, spec, required, module_n, governing,
          iterations, state, bending, contact, safety, member, gear_rpm):
    module_t = state["module_t"]
    diameter_g = teeth_gear * module_t
    phi_t = geometry.transverse_pressure_angle(spec["pressure_deg"], helix_deg)
    tangential = 2.0 * spec["torque_nmm"] / state["diameter"]
    binding = GOVERNING_NAMES[min(range(4), key=lambda index: safety[index])]
    return {
        "N1": teeth_pinion,
        "N2": teeth_gear,
        "psi_deg": helix_deg,
        "undercut": geometry.undercut(
            teeth_pinion, teeth_gear, spec["pressure_deg"], helix_deg
        ),
        "mn_req_mm": required,
        "mn_mm": module_n,
        "mt_mm": module_t,
        "d1_mm": state["diameter"],
        "d2_mm": diameter_g,
        "b_mm": state["face"],
        "C_req_mm": geometry.center_distance(required, teeth_pinion, teeth_gear, helix_deg),
        "C_mm": geometry.center_distance(module_n, teeth_pinion, teeth_gear, helix_deg),
        "v_mps": state["velocity"],
        "contact_ratio": geometry.contact_ratio(
            teeth_pinion, teeth_gear, spec["pressure_deg"], helix_deg
        ),
        "face_contact_ratio": geometry.face_contact_ratio(spec["alpha"], helix_deg),
        "governing": binding,
        "sized_by": governing,
        "Wt_N": tangential,
        "Wr_N": tangential * math.tan(phi_t),
        "Wa_N": tangential * math.tan(math.radians(helix_deg)),
        "sigma_b1": bending[0],
        "sigma_b2": bending[1],
        "sigma_c": contact,
        "n_b1": safety[0],
        "n_b2": safety[1],
        "n_c1": safety[2],
        "n_c2": safety[3],
        "n_min": min(safety),
        "iterations": iterations,
        "J1": member[0]["J"],
        "J2": member[1]["J"],
        "I": member[0]["I"],
        "gear_rpm": gear_rpm,
    }


def sweep(teeth_values, ratio, helix_deg, spec=None):
    rows = []
    for teeth in teeth_values:
        gear_teeth = int(round(ratio * teeth))
        rows.append(design_mesh(teeth, gear_teeth, helix_deg, spec))
    return rows


def minimum_center_row(rows):
    usable = [row for row in rows if not row["undercut"]]
    pool = usable or rows
    return min(pool, key=lambda row: row["C_mm"])
