function geometry_i = contact_geometry_factor(teeth_pinion, teeth_gear, pressure_deg, helix_deg)
% AGMA I (ZI). Spur load sharing is 1. Helical uses p_N / (0.95 Z).
    [action_length, ~, normal_base_pitch, phi_t] = gearbox.line_of_action(teeth_pinion, teeth_gear, 1.0, helix_deg, pressure_deg);
    if helix_deg == 0.0
        sharing = 1.0;
    else
        sharing = normal_base_pitch / (0.95 * action_length);
    end
    ratio = teeth_gear / teeth_pinion;
    geometry_i = (cos(phi_t) * sin(phi_t) / (2.0 * sharing)) * (ratio / (ratio + 1.0));
end
