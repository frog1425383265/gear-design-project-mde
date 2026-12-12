function ratio = face_contact_ratio(face_factor, helix_deg)
% m_F = alpha * sin(psi) / pi. Zero for a spur mesh.
    if helix_deg == 0.0
        ratio = 0.0;
        return
    end
    ratio = face_factor * sin(helix_deg * pi / 180.0) / pi;
end
