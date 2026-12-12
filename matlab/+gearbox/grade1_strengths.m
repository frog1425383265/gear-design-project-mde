function [bending, contact] = grade1_strengths(brinell)
% Allowable bending St and contact Sc, MPa, Grade 1 through-hardened.
    bending = 0.533 * brinell + 88.3;
    contact = 2.22 * brinell + 200.0;
end
