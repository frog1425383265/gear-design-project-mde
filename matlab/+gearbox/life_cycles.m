function cycles = life_cycles(rpm, years, days, hours)
% Tooth cycles over the design life.
    if nargin < 2
        c = gearbox.constants();
        years = c.life_years;
        days = c.life_days_per_year;
        hours = c.life_hours_per_day;
    end
    cycles = years * days * hours * 60.0 * rpm;
end
