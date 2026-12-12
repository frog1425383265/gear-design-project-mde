function [action_length, base_pitch_t, normal_base_pitch, phi_t] = line_of_action(teeth_pinion, teeth_gear, normal_module, helix_deg, pressure_deg)
% Length of action and the pitches, in the same unit as the module.
    phi_t = gearbox.transverse_pressure_angle(pressure_deg, helix_deg);
    module_t = gearbox.transverse_module(normal_module, helix_deg);
    radius_p = teeth_pinion * module_t / 2.0;
    radius_g = teeth_gear * module_t / 2.0;
    base_p = radius_p * cos(phi_t);
    base_g = radius_g * cos(phi_t);
    outside_p = radius_p + normal_module;
    outside_g = radius_g + normal_module;
    action_length = sqrt(outside_p ^ 2 - base_p ^ 2) + sqrt(outside_g ^ 2 - base_g ^ 2) - (radius_p + radius_g) * sin(phi_t);
    base_pitch_t = pi * module_t * cos(phi_t);
    normal_base_pitch = pi * normal_module * cos(pressure_deg * pi / 180.0);
end
