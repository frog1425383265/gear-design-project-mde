function write_csv(path, case_names, groups)
% Write the sweep table. groups is a cell of cell-arrays of row structs.
    folder = fileparts(path);
    if ~isempty(folder) && exist(folder, 'dir') ~= 7
        mkdir(folder);
    end
    columns = { ...
        'case', 'N1', 'N2', 'psi_deg', 'undercut', ...
        'mn_req_mm', 'mn_mm', 'mt_mm', 'd1_mm', 'd2_mm', 'b_mm', ...
        'C_req_mm', 'C_mm', 'v_mps', 'contact_ratio', 'face_contact_ratio', ...
        'governing', 'sized_by', 'Wt_N', 'Wr_N', 'Wa_N', ...
        'sigma_b1', 'sigma_b2', 'sigma_c', ...
        'n_b1', 'n_b2', 'n_c1', 'n_c2', 'n_min', ...
        'J1', 'J2', 'I', 'iterations'};
    fid = fopen(path, 'w');
    if fid < 0
        error('cannot open %s', path);
    end
    fprintf(fid, '%s\n', strjoin(columns, ','));
    for group = 1:numel(groups)
        rows = groups{group};
        for index = 1:numel(rows)
            cells = cell(1, numel(columns));
            for column = 1:numel(columns)
                key = columns{column};
                if strcmp(key, 'case')
                    value = case_names{group};
                else
                    value = rows{index}.(key);
                end
                cells{column} = format_field(key, value);
            end
            fprintf(fid, '%s\n', strjoin(cells, ','));
        end
    end
    fclose(fid);
end

function text = format_field(key, value)
    switch key
        case {'N1', 'N2', 'iterations'}
            text = sprintf('%d', value);
        case 'undercut'
            if value
                text = 'True';
            else
                text = 'False';
            end
        case {'governing', 'sized_by', 'case'}
            text = value;
        case 'psi_deg'
            text = sprintf('%.1f', value);
        case {'mn_req_mm', 'mn_mm', 'mt_mm', 'J1', 'J2', 'I'}
            text = sprintf('%.4f', value);
        case {'d1_mm', 'd2_mm', 'b_mm', 'C_req_mm', 'C_mm', 'v_mps', 'contact_ratio', 'face_contact_ratio'}
            text = sprintf('%.3f', value);
        case {'Wt_N', 'Wr_N', 'Wa_N', 'sigma_b1', 'sigma_b2', 'sigma_c'}
            text = sprintf('%.2f', value);
        case {'n_b1', 'n_b2', 'n_c1', 'n_c2', 'n_min'}
            text = sprintf('%.3f', value);
        otherwise
            text = sprintf('%.6f', value);
    end
end
