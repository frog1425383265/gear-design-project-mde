function torque = pinion_torque_nmm(power_w, pinion_rpm)
% Pinion torque in N*mm. The stress formulas use millimetres.
    if nargin < 1
        c = gearbox.constants();
        power_w = c.power_w;
        pinion_rpm = c.pinion_rpm;
    elseif nargin < 2
        c = gearbox.constants();
        pinion_rpm = c.pinion_rpm;
    end
    omega = pinion_rpm * 2.0 * pi / 60.0;
    torque = (power_w / omega) * 1000.0;
end
