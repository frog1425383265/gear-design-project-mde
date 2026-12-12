function teeth = minimum_pinion_teeth(ratio, pressure_deg, addendum_factor)
% Course interference limit. ratio is N_gear / N_pinion, not the module.
    if nargin < 2
        pressure_deg = 20.0;
    end
    if nargin < 3
        addendum_factor = 1.0;
    end
    s2 = sin(pressure_deg * pi / 180.0) ^ 2;
    bracket = 1.0 + 2.0 * ratio;
    teeth = (2.0 * addendum_factor / (bracket * s2)) * (ratio + sqrt(ratio ^ 2 + bracket * s2));
end
