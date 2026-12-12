function spec = default_spec()
% Scalar struct of the homework design basis. reliability is KR, not the probability.
    c = gearbox.constants();
    spec.torque_nmm = gearbox.pinion_torque_nmm(c.power_w, c.pinion_rpm);
    spec.pinion_rpm = c.pinion_rpm;
    spec.alpha = c.alpha;
    spec.pressure_deg = c.pressure_angle_deg;
    spec.safety = c.safety_factor;
    spec.pinion_hb = c.brinell;
    spec.gear_hb = c.brinell;
    spec.years = c.life_years;
    spec.days = c.life_days_per_year;
    spec.hours = c.life_hours_per_day;
    spec.overload = c.overload_factor;
    spec.quality = c.quality_number;
    spec.size = c.size_factor;
    spec.rim = c.rim_factor;
    spec.reliability = gearbox.reliability_factor(c.reliability);
    spec.temperature = c.temperature_factor;
    spec.surface = c.surface_condition_factor;
    spec.elastic = c.elastic_coefficient;
    spec.crowned = c.crowned;
    spec.straddle = c.straddle_mounted;
    spec.mesh_condition = c.mesh_condition;
    spec.adjusted = c.adjusted_at_assembly;
end
