function ratio = contact_ratio(teeth_pinion, teeth_gear, pressure_deg, helix_deg)
    [action_length, base_pitch_t, ~, ~] = gearbox.line_of_action(teeth_pinion, teeth_gear, 1.0, helix_deg, pressure_deg);
    ratio = action_length / base_pitch_t;
end
