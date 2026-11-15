%% Diseño de controladores (LQR, colocación de polos, PID, observador),
%% simulación no lineal con swing-up y exportación a firmware/include/gains.h
% Réplica verificable sin MATLAB: python sim/pendulo.py
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
run(fullfile(aqui, 'parametros.m'));

modo   = 0;       % controlador a simular: 0 LQR, 1 polos, 2 PID
usaObs = false;   % usar el observador en lugar de la derivada filtrada

%% Modelo lineal  s = [x; x_dot; theta; theta_dot],  u = aceleración del carro
A = [0 1 0     0;
     0 0 0     0;
     0 0 0     1;
     0 0 alpha -gam];
B = [0; 1; 0; -beta];
fprintf('Polos lazo abierto: %s\n', mat2str(eig(A).', 4));
fprintf('Rango controlabilidad: %d / 4\n', rank(ctrb(A, B)));

sysd = c2d(ss(A, B, eye(4), zeros(4,1)), Ts, 'zoh');
Ad = sysd.A;  Bd = sysd.B;

%% 1) LQR discreto
Q = diag([400 10 100 1]);  R = 1;
K_lqr = dlqr(Ad, Bd, Q, R);

%% 2) Colocación de polos (polos en s mapeados a z = exp(s*Ts))
p_s   = [-3+3j, -3-3j, -8, -9];
K_pol = place(Ad, Bd, exp(p_s*Ts));

%% 3) PID en cascada: theta_ref = -(kpx*ex + kdx*v);  a = Kp*e + Ki*int(e) + Kd*omega
G_pid = [60 40 9 0.30 0.25];     % Kp Ki Kd kpx kdx

%% 4) Observador de Luenberger para [theta; omega] midiendo theta
Ao = Ad(3:4,3:4);  Bo = Bd(3:4);  Co = [1 0];
Lo = place(Ao.', Co.', exp([-60 -70]*Ts)).';

fprintf('K_lqr = %s\nK_pol = %s\nLo = %s\n', mat2str(K_lqr,5), mat2str(K_pol,5), mat2str(Lo.',5));

%% Exportar al firmware
gh = fullfile(aqui, '..', 'firmware', 'include', 'gains.h');
v2s = @(v) strjoin(compose('%.6ff', v(:).'), ', ');
fid = fopen(gh, 'w');
fprintf(fid, '#pragma once\n// Generado por matlab/diseno_control.m (varilla uniforme L = %.2f m directa al eje del encoder)\n', L_var);
fprintf(fid, '// Verificado contra sim/pendulo.py. Ts = %g s\n', Ts);
fprintf(fid, '#define CTL_HZ %d\n', round(1/Ts));
fprintf(fid, '#define ALPHA %.4ff   // g*m*l/J  [1/s^2]\n', alpha);
fprintf(fid, 'static const float K_LQR[4]   = {%s};   // Q = diag(%s), R = %g\n', v2s(K_lqr), mat2str(diag(Q).'), R);
fprintf(fid, 'static const float K_POLOS[4] = {%s};   // polos s = %s\n', v2s(K_pol), mat2str(p_s));
fprintf(fid, 'static const float G_PID[5]   = {%s};   // Kp, Ki, Kd, kpx, kdx\n', v2s(G_pid));
fprintf(fid, '// Observador de Luenberger [theta, omega], polos s = -60, -70\n');
fprintf(fid, 'static const float OBS_A[4] = {%s};\n', v2s(Ao.'));   % por filas
fprintf(fid, 'static const float OBS_B[2] = {%s};\n', v2s(Bo));
fprintf(fid, 'static const float OBS_L[2] = {%s};\n', v2s(Lo));
fclose(fid);
fprintf('Ganancias escritas en %s\n', gh);

%% Simulación no lineal: swing-up desde abajo + balance, con efectos digitales
T_fin = 24;  n = round(T_fin/Ts);  sub = 10;  h = Ts/sub;
q   = 2*pi/enc_cpr;
w0  = sqrt(alpha);
env = @(a) mod(a + pi, 2*pi) - pi;
f   = @(s,u) [s(2); u; s(4); alpha*sin(s(3)) - beta*cos(s(3))*u - gam*s(4)];

s    = [0; 0; pi + 0.01; 0];           % colgando
hist = round((s(3)-pi)/q) * ones(1, N_vel+1);
w = 0; v = 0; a = 0; integ = 0; xh = [0; 0]; Eref = e_ini; E = -2; wAnt = 0; thAnt = 0;
est = 1;                                % 1 SWING, 2 BALANCE, 3 CAÍDA (frena y reintenta)
lp = Ts/(Ts+tau_w);
K  = K_lqr;  if modo == 1, K = K_pol; end

log_t = zeros(n,1); log_s = zeros(n,4); log_u = zeros(n,1); log_r = zeros(n,1); log_e = zeros(n,1);

for k = 1:n
    t  = (k-1)*Ts;
    xr = 0;  if t > 8, xr = ref_amp * (1 - 2*(mod(t, ref_T) >= ref_T/2)); end

    c    = round((s(3)-pi)/q);
    th   = env(c*q + pi);
    hist = [hist(2:end) c];
    w    = w + lp*((hist(end) - hist(1))*q/(N_vel*Ts) - w);
    x    = s(1);
    thU = th; wU = w;
    if usaObs && est == 2, thU = xh(1); wU = xh(2); end

    if est == 1
        if abs(th) < ang_capt && abs(w + w0*th) < w_capt && abs(x) < x_capt
            est = 2; integ = 0; xh = [th; w]; thU = th; wU = w;
        else
            % energía normalizada (0 arriba, -2 abajo) medida donde no depende del modelo
            if w*wAnt < 0, E = cos(th) - 1;
            elseif th*thAnt < 0 && abs(th) < 1, E = 0.5*w^2/alpha; end
            wAnt = w; thAnt = th;
            if E < -0.3 || Eref > e_tope, Eref = e_ini; else, Eref = Eref + e_rampa*Ts; end
            vt = -v_sw * min(max(k_sw*(Eref - E), -1), 1) * sin(th) - kx_sw*x;
            if t < t_kick, vt = v_kick; end
            vt = min(max(vt, -v_sw), v_sw);
            a  = min(max((vt - v)/tau_sw, -a_max), a_max);
        end
    end
    if est == 2
        if abs(th) > ang_caida || abs(x) > x_lim
            est = 3;
        else
            ex = min(max(x - xr, -ex_max), ex_max);
            if modo == 2
                e     = thU + G_pid(4)*ex + G_pid(5)*v;
                integ = min(max(integ + e*Ts, -i_max), i_max);
                a     = G_pid(1)*e + G_pid(2)*integ + G_pid(3)*wU;
            else
                a = -(K(1)*ex + K(2)*v + K(3)*thU + K(4)*wU);
            end
            a = min(max(a, -a_max), a_max);
        end
    end
    if est == 3
        a = 0;  v = v - sign(v)*min(abs(v), 3*Ts);
        if v == 0, est = 1; end
    end

    vn = min(max(v + a*Ts, -v_max), v_max);
    aR = (vn - v)/Ts;  v = vn;
    if est == 2, xh = Ao*xh + Bo*aR + Lo*(th - xh(1)); else, xh = [th; w]; end

    for j = 1:sub
        k1 = f(s,aR); k2 = f(s+h/2*k1,aR); k3 = f(s+h/2*k2,aR); k4 = f(s+h*k3,aR);
        s  = s + h/6*(k1 + 2*k2 + 2*k3 + k4);
    end
    log_t(k) = t; log_s(k,:) = [s(1) v env(s(3)) s(4)]; log_u(k) = a; log_r(k) = xr; log_e(k) = est;
end
fprintf('Captura en t = %.2f s, |x|max = %.0f mm\n', log_t(find(log_e == 2, 1)), 1000*max(abs(log_s(:,1))));

figure('Name', 'Respuesta');
subplot(4,1,1); plot(log_t, log_s(:,1), log_t, log_r, '--'); ylabel('x [m]'); grid on; legend('x','x_{ref}');
subplot(4,1,2); plot(log_t, log_s(:,2)); ylabel('v [m/s]'); grid on;
subplot(4,1,3); plot(log_t, rad2deg(log_s(:,3))); ylabel('\theta [°]'); grid on;
subplot(4,1,4); stairs(log_t, log_u); ylabel('a [m/s^2]'); xlabel('t [s]'); grid on;

%% Animación
figure('Name', 'Animación'); axis equal; grid on; hold on;
axis([-x_lim-0.1 x_lim+0.1 -L_var-0.05 L_var+0.05]);
plot([-x_lim x_lim], [0 0], 'k', 'LineWidth', 2);
carro = rectangle('Position', [-0.03 -0.015 0.06 0.03], 'FaceColor', [0.3 0.5 0.8]);
varil = plot([0 0], [0 -L_var], 'r', 'LineWidth', 3);
refm  = plot(0, -L_var-0.03, 'k^', 'MarkerFaceColor', 'k');
for k = 1:10:n
    x = log_s(k,1); th = log_s(k,3);
    set(carro, 'Position', [x-0.03 -0.015 0.06 0.03]);
    set(varil, 'XData', [x x+L_var*sin(th)], 'YData', [0 L_var*cos(th)]);
    set(refm,  'XData', log_r(k));
    title(sprintf('t = %.2f s', log_t(k)));
    drawnow limitrate;
end
