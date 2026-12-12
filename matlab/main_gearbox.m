% Single-stage gearbox sweep (AGMA + Dourali), MATLAB and GNU Octave.
% From the repository root:
%   octave-cli --no-gui matlab/main_gearbox.m
%   matlab -batch "run('matlab/main_gearbox.m')"

root = fileparts(mfilename('fullpath'));
addpath(root);
out_dir = fullfile(root, 'outputs');
c = gearbox.constants();
spec = gearbox.default_spec();

spur = gearbox.sweep(16:40, c.ratio, 0.0, spec);
helical = gearbox.sweep(12:40, c.ratio, c.helix_angle_deg, spec);
gearbox.write_csv(fullfile(out_dir, 'sweep.csv'), {'spur', 'helical'}, {spur, helical});
gearbox.write_plots(out_dir, spur, helical);

fprintf('Spur (psi = 0)\n');
fprintf('%4s %6s %8s %8s %8s %8s %s\n', 'N1', 'mn', 'C', 'n_b1', 'n_c1', 'n_min', 'governs');
for index = 1:numel(spur)
    row = spur{index};
    fprintf('%4d %6.2f %8.1f %8.2f %8.2f %8.2f %s\n', row.N1, row.mn_mm, row.C_mm, row.n_b1, row.n_c1, row.n_min, row.governing);
end
fprintf('\n');
fprintf('Helical (psi = %.0f deg)\n', c.helix_angle_deg);
fprintf('%4s %6s %8s %8s %8s %8s %s\n', 'N1', 'mn', 'C', 'n_b1', 'n_c1', 'n_min', 'governs');
for index = 1:numel(helical)
    row = helical{index};
    fprintf('%4d %6.2f %8.1f %8.2f %8.2f %8.2f %s\n', row.N1, row.mn_mm, row.C_mm, row.n_b1, row.n_c1, row.n_min, row.governing);
end
fprintf('\n');

spur_choice = gearbox.minimum_center_row(spur);
helical_choice = gearbox.minimum_center_row(helical);
fprintf('Spur minimum center distance: N1=%d, N2=%d, mn=%.2f mm, b=%.1f mm, C=%.1f mm, n_min=%.2f (%s)\n', spur_choice.N1, spur_choice.N2, spur_choice.mn_mm, spur_choice.b_mm, spur_choice.C_mm, spur_choice.n_min, spur_choice.governing);
fprintf('  d1=%.1f mm, d2=%.1f mm, v=%.2f m/s, Wt=%.0f N, Wr=%.0f N, Wa=%.0f N\n', spur_choice.d1_mm, spur_choice.d2_mm, spur_choice.v_mps, spur_choice.Wt_N, spur_choice.Wr_N, spur_choice.Wa_N);
fprintf('Helical minimum center distance: N1=%d, N2=%d, mn=%.2f mm, b=%.1f mm, C=%.1f mm, n_min=%.2f (%s)\n', helical_choice.N1, helical_choice.N2, helical_choice.mn_mm, helical_choice.b_mm, helical_choice.C_mm, helical_choice.n_min, helical_choice.governing);
fprintf('  d1=%.1f mm, d2=%.1f mm, v=%.2f m/s, Wt=%.0f N, Wr=%.0f N, Wa=%.0f N\n', helical_choice.d1_mm, helical_choice.d2_mm, helical_choice.v_mps, helical_choice.Wt_N, helical_choice.Wr_N, helical_choice.Wa_N);
fprintf('Wrote %s\n', out_dir);
