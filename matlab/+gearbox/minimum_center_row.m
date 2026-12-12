function row = minimum_center_row(rows)
% Smallest center distance among meshes that clear the undercut limit.
    count = numel(rows);
    best = inf;
    row = rows{1};
    found = false;
    for index = 1:count
        if ~rows{index}.undercut && rows{index}.C_mm < best
            best = rows{index}.C_mm;
            row = rows{index};
            found = true;
        end
    end
    if found
        return
    end
    best = inf;
    for index = 1:count
        if rows{index}.C_mm < best
            best = rows{index}.C_mm;
            row = rows{index};
        end
    end
end
