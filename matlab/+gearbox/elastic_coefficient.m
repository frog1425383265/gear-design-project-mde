function ze = elastic_coefficient(elastic_p, nu_p, elastic_g, nu_g)
% ZE in sqrt(MPa) when the moduli are in MPa.
    if nargin < 1
        c = gearbox.constants();
        ze = c.elastic_coefficient;
        return
    end
    compliance = (1.0 - nu_p ^ 2) / elastic_p + (1.0 - nu_g ^ 2) / elastic_g;
    ze = (pi * compliance) ^ (-0.5);
end
