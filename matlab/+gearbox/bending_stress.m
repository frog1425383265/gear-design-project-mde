function stress = bending_stress(torque_nmm, pinion_teeth, module_t, face_mm, overload, dynamic, size, distribution, rim, geometry_j)
% Bending stress in MPa. module_t and face_mm are mm, torque is N*mm.
    tangential = 2.0 * torque_nmm / (pinion_teeth * module_t);
    stress = tangential * overload * dynamic * size * (distribution * rim) / (face_mm * module_t * geometry_j);
end
