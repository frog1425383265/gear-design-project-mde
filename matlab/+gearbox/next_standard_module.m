function module = next_standard_module(required_mm, series)
% Smallest ISO 54 first-choice module that is at least required_mm.
    if nargin < 2 || isempty(series)
        c = gearbox.constants();
        series = c.iso_modules_mm;
    end
    for index = 1:numel(series)
        if series(index) >= required_mm - 1.0e-9
            module = series(index);
            return
        end
    end
    error('required module %.3f mm is above the ISO series', required_mm);
end
