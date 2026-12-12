function rows = sweep(teeth_values, ratio, helix_deg, spec)
% Cell array of meshes, one per pinion tooth count. Gear teeth are ratio * N1.
    if nargin < 4
        spec = [];
    end
    teeth_values = teeth_values(:).';
    count = numel(teeth_values);
    rows = cell(count, 1);
    for index = 1:count
        teeth = teeth_values(index);
        rows{index} = gearbox.design_mesh(teeth, round(ratio * teeth), helix_deg, spec);
    end
end
