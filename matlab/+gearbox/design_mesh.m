function row = design_mesh(teeth_pinion, teeth_gear, helix_deg, spec)
% One mesh. Iterate the normal module, raise it to ISO, and recheck safety.
    if nargin < 4 || isempty(spec)
        spec = gearbox.default_spec();
    end
    torque = spec.torque_nmm;
    pinion_rpm = spec.pinion_rpm;
    gear_rpm = pinion_rpm * teeth_pinion / teeth_gear;
    pressure = spec.pressure_deg;
    geometry_i = gearbox.contact_geometry_factor(teeth_pinion, teeth_gear, pressure, helix_deg);
    [strength_p, contact_p] = gearbox.grade1_strengths(spec.pinion_hb);
    [strength_g, contact_g] = gearbox.grade1_strengths(spec.gear_hb);
    cycles_p = gearbox.life_cycles(pinion_rpm, spec.years, spec.days, spec.hours);
    cycles_g = gearbox.life_cycles(gear_rpm, spec.years, spec.days, spec.hours);
    ratio = teeth_gear / teeth_pinion;
    hardness = gearbox.hardness_ratio_factor(spec.pinion_hb, spec.gear_hb, ratio);
    member = member_factors(teeth_pinion, teeth_gear, helix_deg, strength_p, contact_p, cycles_p, 1.0, geometry_i);
    member(2) = member_factors(teeth_gear, teeth_pinion, helix_deg, strength_g, contact_g, cycles_g, hardness, geometry_i);
    [required, sized_by, iterations] = iterate_module(torque, teeth_pinion, helix_deg, pinion_rpm, spec, member);
    module_n = gearbox.next_standard_module(required);
    while true
        state = state_at(module_n, teeth_pinion, helix_deg, pinion_rpm, spec);
        [bending, contact, safety] = stresses_at(state, torque, teeth_pinion, spec, member);
        if min(safety) + 1.0e-6 >= spec.safety
            break
        end
        module_n = larger_standard_module(module_n);
    end
    row = pack_row(teeth_pinion, teeth_gear, helix_deg, spec, required, module_n, sized_by, iterations, state, bending, contact, safety, member, gear_rpm);
end

function factor = member_factors(teeth, mate, helix_deg, bending_strength, contact_strength, cycles, hardness, geometry_i)
    factor.J = gearbox.bending_geometry_factor(teeth, mate, helix_deg);
    factor.I = geometry_i;
    factor.St = bending_strength;
    factor.Sc = contact_strength;
    factor.YN = gearbox.bending_cycle_factor(cycles);
    factor.ZN = gearbox.contact_cycle_factor(cycles);
    factor.ZW = hardness;
end

function state = state_at(module_n, teeth_pinion, helix_deg, pinion_rpm, spec)
    state.module_t = gearbox.transverse_module(module_n, helix_deg);
    state.face = spec.alpha * module_n;
    state.diameter = teeth_pinion * state.module_t;
    state.velocity = gearbox.pitch_line_velocity(state.diameter, pinion_rpm);
    state.dynamic = gearbox.dynamic_factor(spec.quality, state.velocity);
    state.distribution = gearbox.load_distribution_factor(state.face, state.diameter, spec.mesh_condition, spec.crowned, spec.straddle, spec.adjusted);
end

function [ordered, sized_by] = required_modules(state, torque, teeth_pinion, helix_deg, spec, member)
    ordered = zeros(1, 4);
    for index = 1:2
        ordered(index) = gearbox.module_from_bending(torque, teeth_pinion, spec.alpha, helix_deg, spec.overload, state.dynamic, spec.size, state.distribution, spec.rim, member(index).J, spec.safety, member(index).St, member(index).YN, spec.temperature, spec.reliability);
        ordered(index + 2) = gearbox.module_from_contact(torque, teeth_pinion, spec.alpha, helix_deg, spec.overload, state.dynamic, spec.size, state.distribution, spec.surface, member(index).I, spec.elastic, spec.safety, member(index).Sc, member(index).ZN, member(index).ZW, spec.temperature, spec.reliability);
    end
    [~, which] = max(ordered);
    sized_by = governing_name(which);
end

function [bending, contact, safety] = stresses_at(state, torque, teeth_pinion, spec, member)
    bending = zeros(1, 2);
    for index = 1:2
        bending(index) = gearbox.bending_stress(torque, teeth_pinion, state.module_t, state.face, spec.overload, state.dynamic, spec.size, state.distribution, spec.rim, member(index).J);
    end
    contact = gearbox.contact_stress(torque, teeth_pinion, state.module_t, state.face, spec.overload, state.dynamic, spec.size, state.distribution, spec.surface, member(1).I, spec.elastic);
    safety = zeros(1, 4);
    safety(1) = gearbox.bending_safety(bending(1), member(1).St, member(1).YN, spec.temperature, spec.reliability);
    safety(2) = gearbox.bending_safety(bending(2), member(2).St, member(2).YN, spec.temperature, spec.reliability);
    safety(3) = gearbox.contact_safety(contact, member(1).Sc, member(1).ZN, member(1).ZW, spec.temperature, spec.reliability);
    safety(4) = gearbox.contact_safety(contact, member(2).Sc, member(2).ZN, member(2).ZW, spec.temperature, spec.reliability);
end

function [module, sized_by, iterations] = iterate_module(torque, teeth_pinion, helix_deg, pinion_rpm, spec, member)
    module = 2.0;
    sized_by = governing_name(1);
    for iteration = 1:40
        state = state_at(module, teeth_pinion, helix_deg, pinion_rpm, spec);
        [candidates, sized_by] = required_modules(state, torque, teeth_pinion, helix_deg, spec, member);
        updated = max(candidates);
        if abs(updated - module) <= 1.0e-5 * updated
            module = updated;
            iterations = iteration;
            return
        end
        module = updated;
    end
    error('module iteration did not converge for N1=%g', teeth_pinion);
end

function module = larger_standard_module(module_mm)
    c = gearbox.constants();
    series = c.iso_modules_mm;
    for index = 1:numel(series)
        if series(index) > module_mm + 1.0e-9
            module = series(index);
            return
        end
    end
    error('no larger ISO module above %.3f mm', module_mm);
end

function name = governing_name(index)
    names = {'bending_pinion', 'bending_gear', 'contact_pinion', 'contact_gear'};
    name = names{index};
end

function row = pack_row(teeth_pinion, teeth_gear, helix_deg, spec, required, module_n, sized_by, iterations, state, bending, contact, safety, member, gear_rpm)
    module_t = state.module_t;
    phi_t = gearbox.transverse_pressure_angle(spec.pressure_deg, helix_deg);
    tangential = 2.0 * spec.torque_nmm / state.diameter;
    [~, binding] = min(safety);
    row.N1 = teeth_pinion;
    row.N2 = teeth_gear;
    row.psi_deg = helix_deg;
    row.undercut = gearbox.undercut(teeth_pinion, teeth_gear, spec.pressure_deg, helix_deg);
    row.mn_req_mm = required;
    row.mn_mm = module_n;
    row.mt_mm = module_t;
    row.d1_mm = state.diameter;
    row.d2_mm = teeth_gear * module_t;
    row.b_mm = state.face;
    row.C_req_mm = gearbox.center_distance(required, teeth_pinion, teeth_gear, helix_deg);
    row.C_mm = gearbox.center_distance(module_n, teeth_pinion, teeth_gear, helix_deg);
    row.v_mps = state.velocity;
    row.contact_ratio = gearbox.contact_ratio(teeth_pinion, teeth_gear, spec.pressure_deg, helix_deg);
    row.face_contact_ratio = gearbox.face_contact_ratio(spec.alpha, helix_deg);
    row.governing = governing_name(binding);
    row.sized_by = sized_by;
    row.Wt_N = tangential;
    row.Wr_N = tangential * tan(phi_t);
    row.Wa_N = tangential * tan(helix_deg * pi / 180.0);
    row.sigma_b1 = bending(1);
    row.sigma_b2 = bending(2);
    row.sigma_c = contact;
    row.n_b1 = safety(1);
    row.n_b2 = safety(2);
    row.n_c1 = safety(3);
    row.n_c2 = safety(4);
    row.n_min = min(safety);
    row.iterations = iterations;
    row.J1 = member(1).J;
    row.J2 = member(2).J;
    row.I = member(1).I;
    row.gear_rpm = gear_rpm;
end
