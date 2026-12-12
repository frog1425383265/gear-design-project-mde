function kv = dynamic_factor(quality, velocity_mps)
% Kv from the SI branch of the course equation. Velocity is in m/s.
    if quality >= 12
        kv = 1.0;
        return
    end
    if quality <= 0
        error('AGMA quality number must be positive');
    end
    exponent = 0.25 * (12.0 - quality) ^ (2.0 / 3.0);
    coefficient = 50.0 + 56.0 * (1.0 - exponent);
    kv = ((coefficient + sqrt(200.0 * velocity_mps)) / coefficient) ^ exponent;
end
