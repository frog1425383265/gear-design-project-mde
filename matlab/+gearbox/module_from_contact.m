function module = module_from_contact(torque_nmm, pinion_teeth, face_factor, helix_deg, overload, dynamic, size, distribution, surface, geometry_i, elastic, safety, strength, cycle, hardness_ratio, temperature, reliability)
% Normal module, mm, from the Dourali contact rearrangement. Torque is N*mm.
    if nargin < 16
        temperature = 1.0;
    end
    if nargin < 17
        reliability = 1.0;
    end
    cos_psi = cos(helix_deg * pi / 180.0);
    allowable_ratio = (safety / strength) * (temperature * reliability) / (cycle * hardness_ratio);
    inside = (2.0 * torque_nmm) / (face_factor * pinion_teeth ^ 2) ...
        * cos_psi ^ 2 ...
        * overload * dynamic * size * distribution ...
        * (surface / geometry_i) ...
        * elastic ^ 2 ...
        * allowable_ratio ^ 2;
    module = cube_root(inside);
end

function root = cube_root(value)
    if value <= 0.0
        error('module expression must be positive, got %g', value);
    end
    root = value ^ (1.0 / 3.0);
end
