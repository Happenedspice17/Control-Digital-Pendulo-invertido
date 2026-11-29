%% Estimación de parámetros del péndulo
%  Método 1: masas y geometría, con propagación de incertidumbre (Monte Carlo)
%  Método 2: mínimos cuadrados con los 3 logs del swing-up (data/swingup_*.csv)
%     theta'' = alpha*sin(theta) - beta*cos(theta)*a - gam*theta' - c*sign(theta'),  alpha = g*beta
%  Validación: simulación con la aceleración medida y ciclo límite del balanceo (data/balance_*.csv)
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
run(fullfile(aqui, 'parametros.m'));
if exist('OCTAVE_VERSION', 'builtin'), pkg load control; end
datos  = fullfile(aqui, '..', 'data');
figdir = fullfile(aqui, '..', 'docs', 'reporte', 'fig');
t975 = @(df) sqrt(df*(1/betaincinv(0.05, df/2, 0.5) - 1));    % cuantil t de Student 97.5 %

%% Método 1: masas y geometría
% Incertidumbres (1 sigma): báscula 0.5 g, flexómetro/calibrador 1 mm,
% masa del cubo estimada (no pesada por separado) +-30 %
rng(1);  M = 1e5;
mv = m_var + 0.0005*randn(M,1);   Lv = L_var + 0.001*randn(M,1);
av = a_var + 0.001*randn(M,1);    mt = m_tip*(1 + 0.3*randn(M,1));
lt = L_tip + 0.001*randn(M,1);
mlM = mv.*(Lv/2 - av) + mt.*lt;
JM  = mv.*(Lv.^2/3 - Lv.*av + av.^2) + mt.*lt.^2;
bM  = mlM./JM;
fprintf('Método 1 (masas): beta = %.2f +- %.2f 1/m, alpha = %.1f +- %.1f 1/s^2 (IC 95 %%)\n', ...
        beta_m, 1.96*std(bM), alpha_m, 1.96*g*std(bM));

%% Método 2: mínimos cuadrados con los logs del swing-up
arch = dir(fullfile(datos, 'swingup_*.csv'));
nr = numel(arch);  est = zeros(nr, 3);  Xa = [];  ya = [];
fprintf('\nMétodo 2 (swing-up), IC 95 %% de la regresión:\n');
fig = figure('visible', 'off', 'Position', [0 0 900 620]);
for i = 1:nr
    d  = csvread(fullfile(datos, arch(i).name), 1, 0);
    t  = d(:,1)/1000;  v = d(:,3);  th = unwrap(d(:,4)*pi/180);
    w   = cdif(th, t);  acc = cdif(w, t);  a = cdif(v, t);
    k   = 3:numel(t)-2;                                         % donde acc está definida
    X   = [g*sin(th(k)) - cos(th(k)).*a(k), -w(k), -sign(w(k))];
    y   = acc(k);
    [c, se, r2] = mco(X, y);
    h = t975(numel(y) - 3)*se;
    est(i,:) = c.';
    fprintf('  %s (n=%d): beta = %.3f +- %.3f, alpha = %.2f +- %.2f, gam = %.3f +- %.3f, c = %.2f +- %.2f, R^2 = %.4f\n', ...
            arch(i).name, numel(y), c(1), h(1), g*c(1), g*h(1), c(2), h(2), c(3), h(3), r2);
    Xa = [Xa; X];  ya = [ya; y];

    % Validación: simular el péndulo con la aceleración medida del carro
    ai = @(tt) interp1(t, a, tt, 'linear', 'extrap');
    f  = @(tt, s) [s(2); g*c(1)*sin(s(1)) - c(1)*cos(s(1))*ai(tt) - c(2)*s(2) - c(3)*tanh(s(2)/0.05)];
    [ts, sol] = ode45(f, t(k), [th(k(1)); w(k(1))]);
    subplot(nr, 2, 2*i-1);
    plot(t, th*180/pi, 'k.', ts, sol(:,1)*180/pi, 'b-'); grid on; ylabel('\theta [°]');
    title(sprintf('%s: medido (.) vs modelo (-)', strrep(arch(i).name, '_', '\_')));
    subplot(nr, 2, 2*i);
    plot(y, X*c, '.'); hold on; lim = [min(y) max(y)]; plot(lim, lim, 'k-'); grid on;
    ylabel('\theta'''' modelo'); title(sprintf('R^2 = %.4f', r2));
end
subplot(nr,2,2*nr-1); xlabel('t [s]');  subplot(nr,2,2*nr); xlabel('\theta'''' medido [rad/s^2]');
print('-dpng', '-r200', fullfile(figdir, 'identificacion.png'));

[c, se, r2] = mco(Xa, ya);  h = t975(numel(ya) - 3)*se;
fprintf('  Juntas (n=%d): beta = %.3f +- %.3f, alpha = %.2f +- %.2f, gam = %.3f +- %.3f, c = %.2f +- %.2f, R^2 = %.4f\n', ...
        numel(ya), c(1), h(1), g*c(1), g*h(1), c(2), h(2), c(3), h(3), r2);
m = mean(est);  hc = t975(nr - 1)*std(est)/sqrt(nr);
fprintf('\nEntre corridas (media +- IC 95 %%, n = %d):\n', nr);
fprintf('  beta = %.3f +- %.3f   alpha = %.2f +- %.2f   gam = %.3f +- %.3f   c = %.2f +- %.2f\n', ...
        m(1), hc(1), g*m(1), g*hc(1), m(2), hc(2), m(3), hc(3));
fprintf('  Longitud equivalente l = 1/beta = %.1f mm\n', 1000/m(1));

%% Validación 2: ciclo límite del balanceo sin compensación de fricción
d  = csvread(fullfile(datos, 'balance_lqr_sin_fc.csv'), 1, 0);
tb = (d(:,1) - d(1,1))/1000;  xb = d(:,2);
[pp, Tc] = ciclo(tb, xb);
fprintf('\nBalanceo LQR Q=[500 20 100 1] sin FC, medido : x p-p = %.0f mm, periodo = %.2f s\n', 1000*pp, Tc);

sd = c2d(ss([0 1 0 0; 0 0 0 0; 0 0 0 1; 0 0 alpha -gam], [0; 1; 0; -beta], eye(4), zeros(4,1)), Ts, 'zoh');
K  = dlqr(sd.A, sd.B, diag([500 20 100 1]), 1);  K = K(:).';
cs = [c_s 3.2];  xs = zeros(round(20/Ts), numel(cs));   % c identificada y c que ajusta la amplitud
for ic = 1:numel(cs)
fs = @(s, u) [s(2); u; s(4); alpha*sin(s(3)) - beta*cos(s(3))*u - gam*s(4) - cs(ic)*tanh(s(4)/0.01)];
n = round(20/Ts);  q = 2*pi/enc_cpr;  lp = Ts/(Ts + tau_w);  hst = zeros(1, N_vel+1);
s = [0; 0; 1*pi/180; 0];  wf = 0;  vc = 0;
for j = 1:n
    thq = round(s(3)/q)*q;  hst = [hst(2:end) thq];
    wf  = wf + lp*((hst(end) - hst(1))/(N_vel*Ts) - wf);
    u   = min(max(-K*[s(1); vc; thq; wf], -a_max), a_max);
    vc  = min(max(vc + u*Ts, -v_max), v_max);  ua = (vc - s(2))/Ts;
    for r = 1:5
        hh = Ts/5;
        k1 = fs(s,ua); k2 = fs(s+hh/2*k1,ua); k3 = fs(s+hh/2*k2,ua); k4 = fs(s+hh*k3,ua);
        s  = s + hh/6*(k1 + 2*k2 + 2*k3 + k4);
    end
    s(2) = vc;  xs(j,ic) = s(1);
end
tsim = (0:n-1).'*Ts;
[pps, Tcs] = ciclo(tsim(tsim > 5), xs(tsim > 5, ic));
fprintf('  simulado con c = %.2f rad/s^2: x p-p = %.0f mm, periodo = %.2f s\n', cs(ic), 1000*pps, Tcs);
end

figure('visible', 'off', 'Position', [0 0 900 330]);
plot(tb, 1000*xb, 'k', tsim, 1000*xs(:,1), 'b--', tsim, 1000*xs(:,2), 'r:', 'LineWidth', 1.2); grid on; xlim([0 20]);
xlabel('t [s]'); ylabel('x [mm]'); legend('medido', sprintf('modelo, c = %.2f', cs(1)), sprintf('modelo, c = %.1f', cs(2)), 'Location', 'eastoutside');
title('Validación: ciclo límite por fricción seca (LQR anterior, sin compensación)');
print('-dpng', '-r200', fullfile(figdir, 'validacion_ciclo.png'));
