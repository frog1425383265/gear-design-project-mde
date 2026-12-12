function kh = load_distribution_factor(face_mm, pinion_diameter_mm, condition, crowned, straddle, adjusted)
% Km (KH). Uncrowned C_mc = 1, straddle-mounted C_pm = 1, not-lapped C_e = 1.
    if nargin < 4
        crowned = false;
    end
    if nargin < 5
        straddle = true;
    end
    if nargin < 6
        adjusted = false;
    end
    if crowned
        crown = 0.8;
    else
        crown = 1.0;
    end
    if straddle
        proportion_modifier = 1.0;
    else
        proportion_modifier = 1.1;
    end
    if adjusted
        mesh = 0.8;
    else
        mesh = 1.0;
    end
    alignment = gearbox.mesh_alignment_factor(face_mm, condition);
    pinion_factor = gearbox.pinion_proportion_factor(face_mm, pinion_diameter_mm);
    kh = 1.0 + crown * (pinion_factor * proportion_modifier + alignment * mesh);
end
