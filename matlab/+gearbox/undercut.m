function flag = undercut(teeth_pinion, teeth_gear, pressure_deg, helix_deg)
% True when the virtual pinion is below the course interference limit.
    cosine = cos(helix_deg * pi / 180.0);
    virtual = teeth_pinion / cosine ^ 3;
    limit = gearbox.minimum_pinion_teeth(teeth_gear / teeth_pinion, pressure_deg);
    flag = virtual < limit;
end
