function module_t = transverse_module(normal_module, helix_deg)
    module_t = normal_module / cos(helix_deg * pi / 180.0);
end
