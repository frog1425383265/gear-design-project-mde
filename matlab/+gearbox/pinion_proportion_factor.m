function proportion_factor = pinion_proportion_factor(face_mm, pinion_diameter_mm)
% C_pf. Shigley Eq. (14-32). F/(10d) is held at 0.05 when it is smaller.
    inch_mm = 25.4;
    face_in = face_mm / inch_mm;
    diameter_in = pinion_diameter_mm / inch_mm;
    proportion = face_in / (10.0 * diameter_in);
    if proportion < 0.05
        proportion = 0.05;
    end
    if face_in <= 1.0
        proportion_factor = proportion - 0.025;
        return
    end
    if face_in <= 17.0
        proportion_factor = proportion - 0.0375 + 0.0125 * face_in;
        return
    end
    proportion_factor = proportion - 0.1109 + 0.0207 * face_in - 0.000228 * face_in ^ 2;
end
