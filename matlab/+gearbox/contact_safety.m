function safety = contact_safety(stress, strength, cycle, hardness_ratio, temperature, reliability)
% Contact factor of safety. Do not divide by the design factor again.
    if nargin < 5
        temperature = 1.0;
    end
    if nargin < 6
        reliability = 1.0;
    end
    safety = strength * cycle * hardness_ratio / (temperature * reliability * stress);
end
