function velocity = pitch_line_velocity(diameter_mm, rpm)
% Pitch-line speed in m/s.
    velocity = pi * diameter_mm * rpm / 60000.0;
end
