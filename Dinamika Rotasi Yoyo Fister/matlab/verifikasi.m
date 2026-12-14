% verifikasi.m
% Skrip MATLAB untuk verifikasi silang hasil simulasi Python (output/ringkasan_hasil.csv)
% menggunakan solver ode45 pada persamaan gerak Konfigurasi A, B, dan C.
% Jalankan dari root proyek: run('matlab/verifikasi.m')

clear; clc;

% --- Parameter Fisika (harus identik dengan python/physics_model.py) ---
p.m     = 0.120;      % kg
p.R     = 0.045;      % m
p.L_a   = 0.015;      % m
p.rho_a = 2700.0;     % kg/m^3
p.d_s   = 0.0007;     % m
p.L_s   = 1.05;       % m
p.phi   = 0.78;
p.g     = 9.80665;    % m/s^2
p.rho_u = 1.225;      % kg/m^3
p.C_d   = 1.15;
p.A_f   = 0.0015;     % m^2
p.b     = 1.8e-6;     % N.m.s/rad
p.h     = 1.00;       % m

diameters_mm = [6, 8, 10, 12];
dists = {'M1', 'M2', 'M3'};

% Tentukan folder output relatif terhadap lokasi skrip agar bekerja dari Current Folder mana pun
script_dir = fileparts(mfilename('fullpath'));
if isempty(script_dir)
    root_dir = pwd;
else
    root_dir = fileparts(script_dir);
end
out_dir = fullfile(root_dir, 'output');
if ~isfolder(out_dir)
    mkdir(out_dir);
end

% Baca hasil Python untuk validasi silang sebelum plotting
py_csv = fullfile(out_dir, 'ringkasan_hasil.csv');
has_py = isfile(py_csv);
if has_py
    T_py = readtable(py_csv);
end

results = {};
row_idx = 0;

fprintf('=== VALIDASI SILANG MATLAB (ode45) vs PYTHON (RK4) ===\n');
fprintf('%-8s | %-10s | %-10s | %-10s | %-10s\n', 'Kombinasi', 't_C_Matlab', 't_C_Python', 'Diff (ms)', 'MaxErrRel');
fprintf('%s\n', repmat('-', 1, 60));

for d_mm = diameters_mm
    for k = 1:numel(dists)
        dist = dists{k};
        row_idx = row_idx + 1;

        d_a = d_mm / 1000.0;
        r_a = d_a / 2.0;
        if strcmp(dist, 'M1')
            m_r = 0.040; R_r = 0.4 * p.R;
        elseif strcmp(dist, 'M2')
            m_r = 0.0;   R_r = 0.0;
        else
            m_r = 0.040; R_r = 0.9 * p.R;
        end

        m_a = p.rho_a * pi * r_a^2 * p.L_a;
        m_f = (p.m - m_a - m_r) / 2.0;
        I_a = 0.5 * m_a * r_a^2;
        I_f = 0.5 * m_f * (r_a^2 + p.R^2);
        I_r = m_r * R_r^2;
        I_tot = I_a + 2 * I_f + I_r;

        t_A = solve_case(p, r_a, I_tot, 'A');
        t_B = solve_case(p, r_a, I_tot, 'B');
        t_C = solve_case(p, r_a, I_tot, 'C');

        combo = sprintf('d%d_%s', d_mm, dist);
        t_py_C = NaN;
        diff_ms = NaN;
        if has_py
            idx = strcmp(T_py.combo, combo);
            if any(idx)
                t_py_C = T_py.t_simC_s(idx);
                diff_ms = abs(t_C - t_py_C) * 1000.0;
            end
        end

        fprintf('%-8s | %10.5f | %10.5f | %10.4f | %9.4f%%\n', ...
            combo, t_C, t_py_C, diff_ms, abs(t_C - t_py_C)/t_py_C * 100.0);

        results(row_idx, :) = {combo, d_mm, dist, I_tot, t_A, t_B, t_C, t_py_C, diff_ms}; %#ok<SAGROW>
    end
end

out_tbl = cell2table(results, 'VariableNames', ...
    {'combo', 'd_a_mm', 'dist_label', 'I_teori_kgm2', 't_matA_s', 't_matB_s', 't_matC_s', 't_pyC_s', 'diff_ms'});
out_csv = fullfile(out_dir, 'verifikasi_matlab.csv');
writetable(out_tbl, out_csv);
fprintf('\nHasil validasi MATLAB disimpan ke %s\n', out_csv);

% --- Fungsi bantu ODE ---
function t_end = solve_case(p, r_a, I_tot, cfg)
    opts = odeset('RelTol', 1e-9, 'AbsTol', 1e-11, 'Events', @(t, y) event_stop(t, y, p.h));
    [t_sol, ~, te] = ode45(@(t, y) yoyo_ode(t, y, p, r_a, I_tot, cfg), [0 15], [0; 0], opts);
    if ~isempty(te)
        t_end = te(1);
    else
        t_end = t_sol(end);
    end
end

function dydt = yoyo_ode(~, state, p, r_a, I_tot, cfg)
    y = state(1);
    v = state(2);
    if strcmp(cfg, 'A')
        r_e = r_a + p.d_s / 2.0;
        dr_dy = 0.0;
    else
        rem_len = max(0.0, p.L_s - y);
        coeff = (p.d_s^2) / (4.0 * p.phi * p.L_a);
        r_w = sqrt(r_a^2 + coeff * rem_len);
        r_e = r_w + p.d_s / 2.0;
        if y < p.L_s && r_w > 0
            dr_dy = -0.5 * coeff / r_w;
        else
            dr_dy = 0.0;
        end
    end

    if strcmp(cfg, 'C')
        F_d = 0.5 * p.rho_u * p.C_d * p.A_f * v * abs(v);
        b_eff = p.b;
    else
        F_d = 0.0;
        b_eff = 0.0;
    end

    m_eff = p.m + I_tot / (r_e^2);
    var_r_term = (I_tot * v^2 / (r_e^3)) * dr_dy;
    dv_dt = (p.m * p.g - F_d - b_eff * v / (r_e^2) + var_r_term) / m_eff;
    dydt = [v; dv_dt];
end

function [value, isterminal, direction] = event_stop(~, state, h)
    value = state(1) - h;
    isterminal = 1;
    direction = 1;
end
