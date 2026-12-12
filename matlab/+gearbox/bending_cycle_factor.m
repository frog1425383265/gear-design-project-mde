function yn = bending_cycle_factor(cycles)
% YN, nominal curve on Shigley Fig. 14-14.
    cycles = max(cycles, 1.0e3);
    if cycles < 3.0e6
        yn = 6.1514 * cycles ^ (-0.1192);
    else
        yn = 1.3558 * cycles ^ (-0.0178);
    end
end
