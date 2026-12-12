function phi_t = transverse_pressure_angle(pressure_deg, helix_deg)
    pressure = pressure_deg * pi / 180.0;
    helix = helix_deg * pi / 180.0;
    phi_t = atan(tan(pressure) / cos(helix));
end
