function safety = bending_safety(stress, strength, cycle, temperature, reliability)
% Factor of safety from the adjusted strength over the computed stress.
    if nargin < 4
        temperature = 1.0;
    end
    if nargin < 5
        reliability = 1.0;
    end
    safety = strength * cycle / (temperature * reliability * stress);
end
