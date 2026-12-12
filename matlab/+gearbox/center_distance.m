function distance = center_distance(normal_module, teeth_pinion, teeth_gear, helix_deg)
% Millimetres when normal_module is in millimetres.
    module_t = gearbox.transverse_module(normal_module, helix_deg);
    distance = module_t * (teeth_pinion + teeth_gear) / 2.0;
end
