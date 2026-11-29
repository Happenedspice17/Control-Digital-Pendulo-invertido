%% Simulación no lineal del lazo digital (como corre en la placa)
%  Incluye: modelo no lineal con fricción seca, cuantización del encoder (2400 cuentas),
%  derivada por ventana + filtro, retenedor de orden cero, saturación de a y v,
%  integral con anti-windup y compensación de fricción (FC_A).
%  Compara el PID en cascada (firmware) contra el LQR sin integral, con un error de
%  calibración de theta de 0.5° (el cero del encoder nunca queda perfecto).
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
run(fullfile(aqui, 'parametros.m'));
if exist('OCTAVE_VERSION', 'builtin'), pkg load control; end
figdir = fullfile(aqui, '..', 'docs', 'reporte', 'fig');

A  = [0 1 0 0; 0 0 0 0; 0 0 0 1; 0 0 alpha -gam];
B  = [0; 1; 0; -beta];
sd = c2d(ss(A, B, eye(4), zeros(4,1)), Ts, 'zoh');
K  = dlqr(sd.A, sd.B, diag(Q), R);  K = K(:).';
Kp = -K(3); Kd = -K(4); Kpx = K(1)/K(3); Kdx = K(2)/K(3);

T_fin = 2*ref_T;  n = round(T_fin/Ts);  sub = 10;  h = Ts/sub;
q  = 2*pi/enc_cpr;  lp = Ts/(Ts + tau_w);
th_off = 0.5*pi/180;                       % error de calibración del cero de theta
casos = {'PID cascada + FC (firmware)', 'LQR sin integral ni FC', 'PID + FC, fricción c = 3.2', 'LQR, fricción c = 3.2'};
ctrl  = [1 2 1 2];  cf = [c_s c_s 3.2 3.2];
L = cell(1, 4);

for c = 1:4
    f = @(s, u) [s(2); u; s(4); alpha*sin(s(3)) - beta*cos(s(3))*u - gam*s(4) - cf(c)*tanh(s(4)/0.01)];
    s = [0; 0; 2*pi/180; 0];  hist = zeros(1, N_vel+1);  w = 0;  I = 0;  v = 0;
    lg = zeros(n, 5);
    for k = 1:n
        t  = (k-1)*Ts;
        xr = ref_amp*(1 - 2*(mod(t, ref_T) >= ref_T/2));
        thq  = round((s(3) + th_off)/q)*q;                 % lo que mide el encoder
        hist = [hist(2:end) thq];
        w    = w + lp*((hist(end) - hist(1))/(N_vel*Ts) - w);
        ex   = min(max(s(1) - xr, -0.10), 0.10);
        if ctrl(c) == 1
            I = min(max(I + ex*Ts, -I_max), I_max);
            u = Kp*(thq + (Kpx*ex + Ki_x*I + Kdx*v)) + Kd*w;
            if abs(w) > fc_wd, u = u - fc_a*sign(w); end
        else
            u = -K*[ex; v; thq; w];
        end
        u = min(max(u, -a_max), a_max);
        v = min(max(v + u*Ts, -v_max), v_max);            % el stepper sigue la velocidad comandada
        ua = (v - s(2))/Ts;
        for j = 1:sub
            k1 = f(s, ua); k2 = f(s + h/2*k1, ua); k3 = f(s + h/2*k2, ua); k4 = f(s + h*k3, ua);
            s  = s + h/6*(k1 + 2*k2 + 2*k3 + k4);
        end
        s(2) = v;
        lg(k,:) = [t s(1) s(3) u xr];
    end
    L{c} = lg;
    ult = lg(:,1) > ref_T/2 - 1.5 & lg(:,1) < ref_T/2;    % 1.5 s antes del cambio de referencia
    fprintf('%-30s |x|max = %5.1f mm  |theta|max = %4.2f°  e_x(t=4 s) = %+5.1f mm  ciclo p-p = %4.1f mm  sat = %.1f %%\n', ...
        casos{c}, 1000*max(abs(lg(:,2))), max(abs(lg(:,3)))*180/pi, ...
        1000*mean(lg(ult,2) - lg(ult,5)), 1000*(max(lg(ult,2)) - min(lg(ult,2))), ...
        100*mean(abs(lg(:,4)) >= a_max));
end

figure('visible', 'off', 'Position', [0 0 900 620]);
est = {'-', '--'};
subplot(3,1,1); hold on;
for c = 1:2, plot(L{c}(:,1), 1000*L{c}(:,2), est{c}, 'LineWidth', 1.3); end
plot(L{1}(:,1), 1000*L{1}(:,5), 'k:'); plot([0 T_fin], 1000*x_lim*[1 1], 'r:'); plot([0 T_fin], -1000*x_lim*[1 1], 'r:');
ylabel('x [mm]'); grid on; legend(casos{1}, casos{2}, 'x_{ref}', 'Location', 'southwest');
title('Simulación no lineal: onda cuadrada \pm40 mm, error de cero de \theta = 0.5°');
subplot(3,1,2); hold on;
for c = 1:2, plot(L{c}(:,1), L{c}(:,3)*180/pi, est{c}, 'LineWidth', 1.3); end
ylabel('\theta [°]'); grid on;
subplot(3,1,3); hold on;
for c = 1:2, stairs(L{c}(:,1), L{c}(:,4), est{c}); end
ylabel('a [m/s^2]'); xlabel('t [s]'); grid on;
print('-dpng', '-r200', fullfile(figdir, 'nolineal.png'));
