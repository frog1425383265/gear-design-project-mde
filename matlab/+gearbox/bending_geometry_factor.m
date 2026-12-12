function geometry_j = bending_geometry_factor(teeth, mate, helix_deg, pressure_deg)
% AGMA J for this member. mate is the tooth count of the meshing gear.
%
% J comes from a rack-generated tooth. The critical section is the fillet
% point whose tangent makes 30 degrees with the tooth centerline, and
% J = 1 / (Y_F * Y_S) with the ISO 6336-3 form factor and stress correction.
% The fillet radius in Y_S is the basic-rack tip radius, 0.38 module.
% Helical bending uses the virtual spur gear N / cos(psi)^3 at 20 degrees.
    if nargin < 4
        pressure_deg = 20.0;
    end
    if abs(pressure_deg - 20.0) > 1.0e-9
        error('bending geometry factor is generated for 20 degrees');
    end
    cosine = cos(helix_deg * pi / 180.0);
    virtual = cosine ^ 3;
    geometry_j = spur_j_cached(py_round(teeth / virtual, 5), py_round(mate / virtual, 5));
end

function geometry_j = spur_j_cached(teeth_key, mate_key)
    persistent keys values
    if isempty(keys)
        keys = zeros(0, 2);
        values = zeros(0, 1);
    end
    if ~isempty(keys)
        hit = find(abs(keys(:, 1) - teeth_key) < 1.0e-9 & abs(keys(:, 2) - mate_key) < 1.0e-9, 1);
        if ~isempty(hit)
            geometry_j = values(hit);
            return
        end
    end
    geometry_j = spur_j_compute(teeth_key, mate_key);
    keys(end + 1, :) = [teeth_key, mate_key];
    values(end + 1, 1) = geometry_j;
end

function geometry_j = spur_j_compute(teeth, mate)
    pressure = 20.0 * pi / 180.0;
    points = tooth_profile(teeth, pressure);
    [section_x, section_y] = critical_section(points, teeth, teeth / 2.0);
    [thickness, moment_arm, load_angle] = load_intersection(teeth, mate, pressure, section_x, section_y);
    form = (6.0 * moment_arm * cos(load_angle)) / (thickness ^ 2 * cos(pressure));
    slenderness = thickness / moment_arm;
    notch = thickness / (2.0 * 0.38);
    correction = (1.2 + 0.13 * slenderness) * notch ^ (1.0 / (1.21 + 2.3 / slenderness));
    geometry_j = 1.0 / (form * correction);
end

function points = tooth_profile(teeth, pressure)
    pitch_radius = teeth / 2.0;
    edge = cutter_edge(pressure, 0.38);
    samples = 600;
    span = 1.25;
    rolls = -span + 2.0 * span * (0:(samples - 1)) / (samples - 1);
    along = edge(:, 1);
    into = edge(:, 2);
    count = numel(along);
    along_grid = repmat(along, 1, samples);
    into_grid = repmat(into, 1, samples);
    roll_grid = repmat(rolls, count, 1);
    shift = along_grid - pitch_radius * roll_grid;
    cosine = cos(roll_grid);
    sine = sin(roll_grid);
    radial = pitch_radius - into_grid;
    x_coord = radial .* cosine - shift .* sine;
    y_coord = radial .* sine + shift .* cosine;
    radius = sqrt(x_coord .^ 2 + y_coord .^ 2);
    theta = atan2(y_coord, x_coord);
    theta_max = pi / teeth * 0.92;
    keep = theta >= 0.0 & theta <= theta_max & radius <= pitch_radius + 1.15 & radius >= pitch_radius - 1.45;
    radius = radius(keep);
    x_coord = x_coord(keep);
    y_coord = y_coord(keep);
    theta = theta(keep);
    keys = py_round(theta * 5000.0, 0);
    finite = keys >= 0.0 & keys <= 100000.0;
    radius = radius(finite);
    x_coord = x_coord(finite);
    y_coord = y_coord(finite);
    theta = theta(finite);
    keys = keys(finite);
    if isempty(keys)
        error('no profile points for %g teeth', teeth);
    end
    limit = max(keys) + 1;
    best_r = inf(limit, 1);
    best_x = zeros(limit, 1);
    best_y = zeros(limit, 1);
    best_theta = zeros(limit, 1);
    for index = 1:numel(keys)
        slot = keys(index) + 1;
        if radius(index) < best_r(slot)
            best_r(slot) = radius(index);
            best_x(slot) = x_coord(index);
            best_y(slot) = y_coord(index);
            best_theta(slot) = theta(index);
        end
    end
    mask = isfinite(best_r);
    points = [best_r(mask), best_x(mask), best_y(mask), best_theta(mask)];
    points = sortrows(points, 4);
end

function edge = cutter_edge(pressure, tip_radius)
    depth = 1.25 - tip_radius;
    center_u = pi / 4.0 + depth * tan(pressure) + tip_radius / cos(pressure);
    flank_u = center_u - tip_radius * cos(pressure);
    flank_v = depth + tip_radius * sin(pressure);
    flank_count = 36;
    arc_count = 24;
    flank_index = (0:(flank_count - 1)).';
    depth_i = -1.05 + (flank_v + 1.05) * flank_index / (flank_count - 1);
    flank = [pi / 4.0 + depth_i * tan(pressure), depth_i];
    start = atan2(flank_v - depth, flank_u - center_u);
    arc_index = (1:(arc_count - 1)).';
    angle = start + (pi / 2.0 - start) * arc_index / (arc_count - 1);
    arc = [center_u + tip_radius * cos(angle), depth + tip_radius * sin(angle)];
    edge = [flank; arc];
end

function [section_x, section_y] = critical_section(points, teeth, pitch_radius)
    count = size(points, 1);
    best = inf;
    section_x = nan;
    section_y = nan;
    limit = 0.80 * pi / teeth;
    for index = 3:(count - 2)
        radius = points(index, 1);
        theta = points(index, 4);
        if radius > pitch_radius - 0.85 || theta > limit
            continue
        end
        dx = points(index + 1, 2) - points(index - 1, 2);
        dy = points(index + 1, 3) - points(index - 1, 3);
        error_deg = abs(line_angle(dx, dy) - 30.0);
        if error_deg < best
            best = error_deg;
            section_x = points(index, 2);
            section_y = points(index, 3);
        end
    end
    if ~isfinite(section_x) || best > 8.0
        error('no 30-degree fillet point for %g teeth', teeth);
    end
end

function angle = line_angle(dx, dy)
    absolute = mod(abs(atan2(dy, dx) * 180.0 / pi), 180.0);
    angle = min(absolute, 180.0 - absolute);
end

function [thickness, moment_arm, load_angle] = load_intersection(teeth, mate, pressure, x_section, y_section)
    pitch_p = teeth / 2.0;
    pitch_g = mate / 2.0;
    base_p = pitch_p * cos(pressure);
    base_g = pitch_g * cos(pressure);
    approach = sqrt((pitch_g + 1.0) ^ 2 - base_g ^ 2) - pitch_g * sin(pressure);
    recess = sqrt((pitch_p + 1.0) ^ 2 - base_p ^ 2) - pitch_p * sin(pressure);
    base_pitch = pi * cos(pressure);
    station = min(recess, max(-approach, base_pitch - approach));
    radius = sqrt(base_p ^ 2 + (pitch_p * sin(pressure) + station) ^ 2);
    radius = min(max(radius, base_p * 1.001), pitch_p + 1.0);
    theta = half_tooth_angle(radius, teeth, pressure, base_p);
    load_x = radius * cos(theta);
    load_y = radius * sin(theta);
    step = 1.0e-4;
    theta_2 = half_tooth_angle(radius + step, teeth, pressure, base_p);
    tangent_x = (radius + step) * cos(theta_2) - load_x;
    tangent_y = (radius + step) * sin(theta_2) - load_y;
    scale = sqrt(tangent_x ^ 2 + tangent_y ^ 2);
    tangent_x = tangent_x / scale;
    tangent_y = tangent_y / scale;
    normal_a = [-tangent_y, tangent_x];
    normal_b = [tangent_y, -tangent_x];
    if normal_a(2) < normal_b(2)
        normal = normal_a;
    else
        normal = normal_b;
    end
    if abs(normal(2)) < 1.0e-9
        error('load line is parallel to the tooth centerline');
    end
    parameter = -load_y / normal(2);
    intersect_x = load_x + parameter * normal(1);
    load_angle = acos(min(1.0, abs(normal(2))));
    thickness = 2.0 * y_section;
    moment_arm = abs(intersect_x - x_section);
end

function theta = half_tooth_angle(radius_i, teeth, pressure, base_p)
    local = acos(max(-1.0, min(1.0, base_p / radius_i)));
    theta = pi / (2.0 * teeth) + (tan(pressure) - pressure) - (tan(local) - local);
end

function rounded = py_round(value, digits)
% Python 3 round: half ties go to the even digit. Works on arrays.
    factor = 10 ^ digits;
    scaled = value * factor;
    signbit = ones(size(scaled));
    signbit(scaled < 0) = -1;
    magnitude = abs(scaled);
    whole = floor(magnitude);
    fraction = magnitude - whole;
    raise = fraction > 0.5 | (abs(fraction - 0.5) <= 1.0e-9 & mod(whole, 2) ~= 0);
    whole(raise) = whole(raise) + 1;
    rounded = signbit .* whole / factor;
end
