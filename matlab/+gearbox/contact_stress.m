function stress = contact_stress(torque_nmm, pinion_teeth, module_t, face_mm, overload, dynamic, size, distribution, surface, geometry_i, elastic)
% Contact stress in MPa.
    diameter = pinion_teeth * module_t;
    tangential = 2.0 * torque_nmm / diameter;
    inside = tangential * overload * dynamic * size * distribution * surface / (diameter * face_mm * geometry_i);
    stress = elastic * sqrt(inside);
end
