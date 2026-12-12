function write_plots(folder, spur_rows, helical_rows)
% Diagnostic plots: center distance, module, and minimum safety factor.
    if exist(folder, 'dir') ~= 7
        mkdir(folder);
    end
    prepare_graphics();
    save_pair(fullfile(folder, 'center_distance.png'), spur_rows, helical_rows, 'C_req_mm', 'C_mm', 'Pinion teeth N1', 'Center distance C (mm)', 'Minimum center distance vs pinion teeth');
    save_pair(fullfile(folder, 'module.png'), spur_rows, helical_rows, 'mn_req_mm', 'mn_mm', 'Pinion teeth N1', 'Normal module (mm)', 'Required module vs pinion teeth');
    save_safety(fullfile(folder, 'safety_factor.png'), spur_rows, helical_rows);
end

function prepare_graphics()
% MATLAB has no graphics_toolkit. Octave prints through qt, fltk, or gnuplot.
    if exist('graphics_toolkit', 'file') ~= 2
        return
    end
    toolkits = available_graphics_toolkits();
    order = {'qt', 'fltk', 'gnuplot'};
    for index = 1:numel(order)
        if ~any(strcmp(toolkits, order{index}))
            continue
        end
        try
            graphics_toolkit(order{index});
            return
        catch
        end
    end
end

function fig = new_figure()
    fig = figure('visible', 'off');
    set(fig, 'PaperUnits', 'inches', 'PaperSize', [8, 5], 'PaperPosition', [0, 0, 8, 5]);
end

function save_pair(path, spur_rows, helical_rows, required_key, standard_key, x_label, y_label, plot_title)
    fig = new_figure();
    hold on
    draw_pair(spur_rows, required_key, standard_key, 'Spur', [0.0000, 0.4470, 0.7410]);
    draw_pair(helical_rows, required_key, standard_key, 'Helical', [0.8500, 0.3250, 0.0980]);
    hold off
    xlabel(x_label);
    ylabel(y_label);
    title(plot_title);
    grid on
    legend('Location', 'northeast');
    publish_figure(fig, path);
end

function draw_pair(rows, required_key, standard_key, name, color)
    [teeth, required] = series_from(rows, required_key);
    [~, standard] = series_from(rows, standard_key);
    plot(teeth, required, '--', 'Color', color, 'LineWidth', 1.2, 'DisplayName', sprintf('%s, required', name));
    plot(teeth, standard, '-o', 'Color', color, 'MarkerSize', 4, 'LineWidth', 1.2, 'DisplayName', sprintf('%s, ISO module', name));
end

function save_safety(path, spur_rows, helical_rows)
    fig = new_figure();
    hold on
    draw_safety(spur_rows, 'Spur', [0.0000, 0.4470, 0.7410]);
    draw_safety(helical_rows, 'Helical', [0.8500, 0.3250, 0.0980]);
    span = xlim;
    plot(span, [2, 2], 'k:', 'LineWidth', 1.2, 'DisplayName', 'Required n = 2');
    xlim(span);
    low = ylim;
    ylim([min(low(1), 1.9), low(2)]);
    hold off
    xlabel('Pinion teeth N1');
    ylabel('Minimum safety factor');
    title('Safety factor at the selected ISO module');
    grid on
    legend('Location', 'northeast');
    publish_figure(fig, path);
end

function publish_figure(fig, path)
% FLTK and Qt refuse to print a hidden figure. MATLAB print does not.
    if exist('graphics_toolkit', 'file') == 2
        toolkit = graphics_toolkit(fig);
        if strcmp(toolkit, 'fltk') || strcmp(toolkit, 'qt')
            set(fig, 'visible', 'on');
            drawnow;
        end
    end
    print(fig, path, '-dpng', '-r140');
    close(fig);
end

function draw_safety(rows, name, color)
    [teeth, safety] = series_from(rows, 'n_min');
    plot(teeth, safety, '-o', 'Color', color, 'MarkerSize', 4, 'LineWidth', 1.2, 'DisplayName', name);
end

function [teeth, values] = series_from(rows, key)
    count = numel(rows);
    teeth = zeros(count, 1);
    values = zeros(count, 1);
    for index = 1:count
        teeth(index) = rows{index}.N1;
        values(index) = rows{index}.(key);
    end
end
