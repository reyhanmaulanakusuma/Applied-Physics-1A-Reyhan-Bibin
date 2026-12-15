% Verification of Python calculation, NOT experimental validation.
clear; clc;
root = fileparts(mfilename('fullpath'));
cd(root);
S = readtable('parameter.csv');
d0 = S.d_mm(1); n0 = S.N(1); p0 = S.P_kPa(1);
t = S.t_min(1); Cd = S.Cd(1); rho = S.rho(1);
names = {'diameter','jumlah','tekanan','desain'};
metrics = zeros(numel(names),3);
derived = zeros(numel(names),3);
for k = 1:numel(names)
    name = names{k};
    T = readtable([name '.csv']);
    x = T{:,1};
    d = d0*ones(size(x)); n = n0*ones(size(x)); p = p0*ones(size(x));
    switch name
        case 'diameter', d = x;
        case 'jumlah', n = x;
        case 'tekanan', p = x;
        case 'desain', n = x; d = T.d_mm;
    end
    A = n.*pi.*(d./1000).^2./4;
    vi = sqrt(2.*p.*1000./rho);
    q = Cd.*A.*vi;       % m^3/s
    v = q./A;            % nominal velocity
    Q = q.*60000;        % L/min
    V = Q.*t;            % L
    F = rho.*q.*v;       % simplified force proxy
    E = Q-T.Q_Lmin;
    err = 100.*abs(E)./abs(T.Q_Lmin);
    metrics(k,:) = [sqrt(mean(E.^2)),max(abs(E)),max(err)];
    derived(k,:) = [sqrt(mean((V-T.V_L).^2)),sqrt(mean((v-T.v_nominal_ms).^2)),sqrt(mean((F-T.F_proxy_N).^2))];
    R = table(x,T.Q_Lmin,Q,abs(E),err,T.V_L,V,T.v_nominal_ms,v,T.F_proxy_N,F, ...
        'VariableNames',{'x','Q_Python','Q_MATLAB','abs_error','error_pct','V_Python','V_MATLAB','v_Python','v_MATLAB','F_Python','F_MATLAB'});
    writetable(R,['verifikasi_' name '.csv']);
    fprintf('%s: RMSE = %.12g L/min, max error = %.12g %%\n',name,metrics(k,1),metrics(k,3));
end
M = table(names',metrics(:,1),metrics(:,2),metrics(:,3), ...
    'VariableNames',{'scenario','RMSE_Lmin','max_abs_error_Lmin','max_error_pct'});
writetable(M,'ringkasan_verifikasi.csv');
disp(M);
D = table(names',derived(:,1),derived(:,2),derived(:,3), ...
    'VariableNames', {'scenario','RMSE_V_L','RMSE_v_ms','RMSE_F_N'});
writetable(D,'ringkasan_besaran_turunan_matlab.csv');
disp(D);
% Optional quick preview in MATLAB; final graphics use Gnuplot.
R = readtable('verifikasi_diameter.csv');
figure('Color','w'); plot(R.x,R.Q_Python,'b-','LineWidth',1.5); hold on;
plot(R.x,R.Q_MATLAB,'ro'); grid on;
xlabel('Diameter (mm)'); ylabel('Debit (L/min)');
legend('Python','MATLAB','Location','northwest');
title('Numerical verification: shower flow rate');
set(gca,'Color','w','XColor','k','YColor','k');
set(get(gca,'Title'),'Color','k');
set(get(gca,'XLabel'),'Color','k'); set(get(gca,'YLabel'),'Color','k');
set(legend,'Color','w','TextColor','k');
exportgraphics(gcf,'grafik_verifikasi_matlab.png','Resolution',300,'BackgroundColor','white');
