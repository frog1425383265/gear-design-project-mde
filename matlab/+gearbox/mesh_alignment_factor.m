function alignment = mesh_alignment_factor(face_mm, condition)
% C_ma from Shigley Table 14-9. Face width is converted to inches.
    face_in = face_mm / 25.4;
    coef = alignment_coefficients(condition);
    alignment = coef(1) + coef(2) * face_in + coef(3) * face_in ^ 2;
    if alignment < 0.0
        alignment = 0.0;
    end
end

function coef = alignment_coefficients(condition)
    if strcmp(condition, 'open')
        coef = [0.247, 0.0167, -0.765e-4];
    elseif strcmp(condition, 'commercial')
        coef = [0.127, 0.0158, -0.930e-4];
    elseif strcmp(condition, 'precision')
        coef = [0.0675, 0.0128, -0.926e-4];
    elseif strcmp(condition, 'extra_precision')
        coef = [0.00360, 0.0102, -0.822e-4];
    else
        error('unknown mesh condition: %s', condition);
    end
end
