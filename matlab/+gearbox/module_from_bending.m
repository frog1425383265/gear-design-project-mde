function module = module_from_bending(torque_nmm, pinion_teeth, face_factor, helix_deg, overload, dynamic, size, distribution, rim, geometry_j, safety, strength, cycle, temperature, reliability)
% Normal module, mm, from the Dourali bending rearrangement. Torque is N*mm.
    if nargin < 14
        temperature = 1.0;
    end
    if nargin < 15
        reliability = 1.0;
    end
    cos_psi = cos(helix_deg * pi / 180.0);
    shared = 2.0 * torque_nmm / pinion_teeth;
    inside = (shared / face_factor) * cos_psi ^ 2 ...
        * overload * dynamic * size ...
        * (distribution * rim / geometry_j) ...
        * (safety / strength) ...
        * (temperature * reliability / cycle);
    module = cube_root(inside);
end

function root = cube_root(value)
    if value <= 0.0
        error('module expression must be positive, got %g', value);
    end
    root = value ^ (1.0 / 3.0);
end
