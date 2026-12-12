function zw = hardness_ratio_factor(pinion_hb, gear_hb, ratio)
% ZW. Applied to the gear only. Equal hardness gives 1.
    hardness_ratio = pinion_hb / gear_hb;
    if hardness_ratio < 1.2
        zw = 1.0;
        return
    end
    if hardness_ratio <= 1.7
        slope = 8.98e-3 * hardness_ratio - 8.29e-3;
    else
        slope = 0.00698;
    end
    zw = 1.0 + slope * (ratio - 1.0);
end
