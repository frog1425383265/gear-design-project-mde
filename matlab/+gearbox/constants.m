function c = constants()
% Design constants for the 3 kW, 3000/500 rpm single-stage reducer.
    c.power_w = 3000.0;
    c.pinion_rpm = 3000.0;
    c.gear_rpm = 500.0;
    c.ratio = c.pinion_rpm / c.gear_rpm;
    c.safety_factor = 2.0;
    c.pressure_angle_deg = 20.0;
    c.helix_angle_deg = 30.0;
    c.alpha = 12.0;
    c.brinell = 350.0;
    c.life_years = 10.0;
    c.life_days_per_year = 250.0;
    c.life_hours_per_day = 8.0;
    c.overload_factor = 1.25;
    c.quality_number = 6;
    c.size_factor = 1.0;
    c.rim_factor = 1.0;
    c.reliability = 0.99;
    c.temperature_factor = 1.0;
    c.surface_condition_factor = 1.0;
    c.elastic_coefficient = 191.0;
    c.crowned = false;
    c.straddle_mounted = true;
    c.mesh_condition = 'commercial';
    c.adjusted_at_assembly = false;
    c.iso_modules_mm = [ ...
        1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, ...
        8.0, 10.0, 12.0, 16.0, 20.0, 25.0, 32.0, 40.0, 50.0];
    c.rack_addendum = 1.25;
    c.rack_tip_radius = 0.38;
    c.inch_mm = 25.4;
end
