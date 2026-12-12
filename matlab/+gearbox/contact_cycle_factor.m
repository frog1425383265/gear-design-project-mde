function zn = contact_cycle_factor(cycles)
% ZN, nominal curve on Shigley Fig. 14-15.
    cycles = max(cycles, 1.0e4);
    if cycles <= 1.0e7
        zn = 2.466 * cycles ^ (-0.056);
    else
        zn = 1.4488 * cycles ^ (-0.023);
    end
end
