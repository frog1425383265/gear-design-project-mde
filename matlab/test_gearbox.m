function test_gearbox()
% Checks the factors, the course example, geometry, and the two minimum meshes.
    root = fileparts(mfilename('fullpath'));
    addpath(root);
    names = { ...
        'grade1', 'dynamic', 'alignment', 'distribution', 'reliability', 'cycles', ...
        'bending_module', 'interference', 'spur_I', 'geometry_J', 'J_grows', ...
        'helical_I', 'center', 'iso_module', 'spur_mesh', 'repeatable', 'helical_mesh', ...
        'spur_minimum', 'helical_minimum'};
    checks = { ...
        @check_grade1, @check_dynamic, @check_alignment, @check_distribution, ...
        @check_reliability, @check_cycles, @check_bending_module, @check_interference, ...
        @check_spur_I, @check_geometry_j, @check_j_grows, @check_helical_I, ...
        @check_center, @check_iso_module, @check_spur_mesh, @check_repeatable, ...
        @check_helical_mesh, @check_spur_minimum, @check_helical_minimum};
    failed = 0;
    for index = 1:numel(checks)
        failed = failed + run_check(names{index}, checks{index});
    end
    if failed > 0
        error('%d test(s) failed', failed);
    end
    fprintf('All tests passed\n');
end

function count = run_check(name, check)
    try
        check();
        fprintf('  pass  %s\n', name);
        count = 0;
    catch err
        fprintf('  FAIL  %s: %s\n', name, err.message);
        count = 1;
    end
end

function expect_close(actual, expected, tolerance, label)
    if abs(actual - expected) > tolerance
        error('%s: got %.12g, expected %.12g', label, actual, expected);
    end
end

function check_grade1()
    [bending, contact] = gearbox.grade1_strengths(350);
    expect_close(bending, 0.533 * 350 + 88.3, 1e-9, 'St');
    expect_close(bending, 274.85, 1e-9, 'St 274.85');
    expect_close(contact, 977.0, 1e-9, 'Sc');
end

function check_dynamic()
    velocity = 4.75;
    quality = 6;
    exponent = 0.25 * (12 - quality) ^ (2.0 / 3.0);
    coefficient = 50 + 56 * (1 - exponent);
    expected = ((coefficient + sqrt(200 * velocity)) / coefficient) ^ exponent;
    expect_close(gearbox.dynamic_factor(quality, velocity), expected, 0, 'Kv identity');
    expect_close(expected, 1.40955, 1e-4, 'Kv');
end

function check_alignment()
    expect_close(gearbox.mesh_alignment_factor(30.0, 'commercial'), 0.1455, 2e-4, 'Cma');
end

function check_distribution()
    proportion = gearbox.pinion_proportion_factor(30.0, 48.0);
    expect_close(proportion, 0.03976, 2e-4, 'Cpf');
    distribution = gearbox.load_distribution_factor(30.0, 48.0, 'commercial');
    expect_close(distribution, 1.1853, 2e-3, 'KH');
end

function check_reliability()
    expect_close(gearbox.reliability_factor(0.99), 1.0, 0.01, 'KR');
end

function check_cycles()
    expect_close(gearbox.bending_cycle_factor(1e7), 1.0, 0.03, 'YN');
    expect_close(gearbox.contact_cycle_factor(1e7), 1.0, 1e-3, 'ZN');
end

function check_bending_module()
    torque = 49.7e3;
    module = gearbox.module_from_bending(torque, 16, 10, 0, 1.25, 1.45, 1.0, 1.1704, 1.0, 0.27, 2.5, 274.85, 0.9);
    expect_close(module, 3.6675, 1e-3, 'course module');
    stress = gearbox.bending_stress(torque, 16, module, 10 * module, 1.25, 1.45, 1.0, 1.1704, 1.0, 0.27);
    expect_close(gearbox.bending_safety(stress, 274.85, 0.9), 2.5, 1e-3, 'course safety');
    stress_at_assumed = gearbox.bending_stress(torque, 16, 3.0, 30.0, 1.25, 1.45, 1.0, 1.1704, 1.0, 0.27);
    expect_close(stress_at_assumed, 180.78, 0.05, 'stress at 3 mm');
end

function check_interference()
    expect_close(gearbox.minimum_pinion_teeth(6), 15.947, 1e-3, 'Nmin');
end

function check_spur_I()
    geometry_i = gearbox.contact_geometry_factor(20, 120, 20.0, 0.0);
    expected = (cos(20 * pi / 180) * sin(20 * pi / 180) / 2.0) * (6.0 / 7.0);
    expect_close(geometry_i, expected, 1e-12, 'I spur');
end

function check_geometry_j()
    geometry_j = gearbox.bending_geometry_factor(16, 48, 0.0);
    expect_close(geometry_j, 0.27, 0.02, 'J(16, 48)');
end

function check_j_grows()
    small = gearbox.bending_geometry_factor(16, 96, 0.0);
    large = gearbox.bending_geometry_factor(40, 240, 0.0);
    if ~(large > small)
        error('J should grow with tooth count');
    end
end

function check_helical_I()
    spur = gearbox.contact_geometry_factor(20, 120, 20.0, 0.0);
    helical = gearbox.contact_geometry_factor(20, 120, 20.0, 30.0);
    if ~(helical > spur)
        error('helical I should exceed spur I');
    end
end

function check_center()
    expect_close(gearbox.center_distance(2.0, 20, 120, 0.0), 140.0, 0, 'spur C');
    helical = gearbox.center_distance(2.0, 20, 120, 30.0);
    expect_close(helical, 2.0 / cos(30 * pi / 180) * 70, 1e-9, 'helical C');
end

function check_iso_module()
    expect_close(gearbox.next_standard_module(2.01), 2.5, 0, '2.01');
    expect_close(gearbox.next_standard_module(2.5), 2.5, 0, '2.5');
    expect_close(gearbox.next_standard_module(0.4), 1.0, 0, '0.4');
end

function check_spur_mesh()
    row = gearbox.design_mesh(18, 108, 0.0);
    allowed = [1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0];
    if ~any(abs(allowed - row.mn_mm) < 1e-9)
        error('ISO module %g is outside the expected set', row.mn_mm);
    end
    if row.n_min < 2.0
        error('n_min = %.4f is below 2', row.n_min);
    end
    if row.iterations >= 40
        error('iteration did not finish');
    end
    expect_close(row.C_mm, row.mn_mm * (18 + 108) / 2.0, 1e-6, 'spur C');
end

function check_repeatable()
    spec = gearbox.default_spec();
    first = gearbox.design_mesh(20, 120, 0.0, spec);
    second = gearbox.design_mesh(20, 120, 0.0, spec);
    expect_close(first.C_mm, second.C_mm, 0, 'C');
    expect_close(first.mn_mm, second.mn_mm, 0, 'mn');
end

function check_helical_mesh()
    row = gearbox.design_mesh(18, 108, 30.0);
    if row.n_min < 2.0
        error('n_min = %.4f is below 2', row.n_min);
    end
    if row.face_contact_ratio <= 1.0
        error('face contact ratio is %.4f', row.face_contact_ratio);
    end
    if row.contact_ratio <= 1.2
        error('contact ratio is %.4f', row.contact_ratio);
    end
    if row.Wa_N <= 0.0
        error('axial force is not positive');
    end
end

function check_spur_minimum()
    row = gearbox.design_mesh(19, 114, 0.0);
    expect_close(row.mn_mm, 2.5, 0, 'mn');
    expect_close(row.C_mm, 166.25, 1e-6, 'C');
    expect_close(row.n_min, 2.083, 0.01, 'n_min');
    if ~strcmp(row.governing, 'contact_pinion')
        error('governing is %s', row.governing);
    end
end

function check_helical_minimum()
    row = gearbox.design_mesh(13, 78, 30.0);
    expect_close(row.mn_mm, 2.5, 0, 'mn');
    expect_close(row.C_mm, 131.347, 0.01, 'C');
    expect_close(row.n_min, 2.106, 0.01, 'n_min');
    if ~strcmp(row.governing, 'contact_pinion')
        error('governing is %s', row.governing);
    end
end
