%% Diseño de controladores del péndulo invertido
%  1) LQR discreto  ->  2) PID en cascada equivalente (PD de ángulo + PID de posición)
%  3) Lugar de raíces en s y en z   4) Respuestas escalón   5) Robustez ante alpha, beta
%  Funciona en MATLAB (Control System Toolbox) y en Octave (pkg control).
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
run(fullfile(aqui, 'parametros.m'));
if exist('OCTAVE_VERSION', 'builtin'), pkg load control; end
figdir = fullfile(aqui, '..', 'docs', 'reporte', 'fig');
if ~exist(figdir, 'dir'), mkdir(figdir); end
guardar = @(n) print('-dpng', '-r200', fullfile(figdir, [n '.png']));
nueva   = @() figure('visible', 'off', 'Position', [0 0 900 520]);

%% 1. Planta linealizada alrededor de theta = 0
%   x'' = a,   theta'' = alpha*theta - gam*theta' - beta*a
s  = tf('s');
N  = s^2 + gam*s - alpha;            % polos de la planta: raíces de N
Gth = -beta/N;                       % Theta(s)/A(s)
A  = [0 1 0 0; 0 0 0 0; 0 0 0 1; 0 0 alpha -gam];
B  = [0; 1; 0; -beta];
p_ol = eig(A);
fprintf('Polos de lazo abierto: %s\n', mat2str(p_ol.', 4));
fprintf('Rango de controlabilidad: %d de 4\n', rank(ctrb(A, B)));

sysd = c2d(ss(A, B, eye(4), zeros(4,1)), Ts, 'zoh');
Ad = sysd.A;  Bd = sysd.B;

%% 2. LQR discreto
[K, ~, pz] = dlqr(Ad, Bd, diag(Q), R);
K = K(:).';
fprintf('\nLQR  Q = diag(%s), R = %g, Ts = %g s\n', mat2str(Q), R, Ts);
fprintf('K = [%.4f  %.4f  %.4f  %.4f]\n', K);
fprintf('Polos z: %s\n|z| = %s\n', mat2str(pz.', 4), mat2str(abs(pz).', 4));
fprintf('Polos s equivalentes (ln z / Ts): %s\n', mat2str((log(pz)/Ts).', 4));

%% 3. PID en cascada equivalente
%   theta_ref = -(Kpx*ex + Kix*int(ex) + Kdx*v)      (lazo externo, posición)
%   a = Kp*(theta - theta_ref) + Kd*omega            (lazo interno, ángulo)
% Con Kix = 0 es exactamente u = -K*s.
Kp  = -K(3);   Kd  = -K(4);
Kpx = K(1)/K(3);  Kdx = K(2)/K(3);  Kix = Ki_x;
fprintf('\nPID: Kp = %.3f, Kd = %.3f | Kpx = %.4f, Kix = %.2f, Kdx = %.4f\n', Kp, Kd, Kpx, Kix, Kdx);

% Lazo interno: 1 + Kp*L1 = 0,  L1 = beta*(1 + Td*s)/N,  Td = Kd/Kp
Td = Kd/Kp;
L1 = beta*(1 + Td*s)/N;
D  = s^2 + (gam + beta*Kd)*s + (beta*Kp - alpha);      % polinomio característico interno
Tin = beta*Kp/D;                                         % Theta/Theta_ref
p_in = roots([1, gam + beta*Kd, beta*Kp - alpha]);
fprintf('Lazo interno: polos %s, Kp mínimo para estabilidad = alpha/beta = %.2f\n', ...
        mat2str(p_in.', 4), alpha/beta);

% Lazo externo: planta vista por el PID de posición (cero de fase no mínima en +sqrt(alpha))
Gp  = Kp*(alpha - gam*s - s^2)/(s^2*D);                  % X / (-Theta_ref)
Cx0 = (Kdx*s^2 + Kpx*s + Kix)/s;
% polinomio característico completo: s^3*D + Kp*(-N)*(Kdx*s^2 + Kpx*s + Kix) = 0
cD = [1, gam + beta*Kd, beta*Kp - alpha];
cN = [1, gam, -alpha];
pc = conv([1 0 0 0], cD) + [0 conv(-Kp*cN, [Kdx Kpx Kix])];
p_cl = roots(pc);
fprintf('Lazo completo (continuo): polos %s\n', mat2str(p_cl.', 4));

%% 4. Lugar de raíces en s
nueva(); subplot(1,2,1);
rlocus(L1); hold on;
plot(real(p_in), imag(p_in), 'rs', 'MarkerSize', 10, 'LineWidth', 2);
legend('off');
title(sprintf('Lazo interno  L_1 = \\beta(1+T_d s)/N(s),  K_p = %.1f', Kp));
axis([-80 20 -40 40]); grid on;
subplot(1,2,2);
rlocus(Gp*Cx0); hold on;
plot(real(p_cl), imag(p_cl), 'rs', 'MarkerSize', 10, 'LineWidth', 2);
legend('off');
title('Lazo externo  G_p(s) C_x(s),  k = 1');
axis([-60 15 -30 30]); grid on;
guardar('rlocus_s');

%% 5. Lugar de raíces en z (implementación digital, Ts = 2 ms)
z   = tf('z', Ts);
L1d = c2d(beta/N, Ts, 'zoh') * (1 + Td*(1 - 1/z)/Ts);    % PD con derivada hacia atrás
p_in_d = pole(feedback(Kp*L1d, 1));
% Barrido de ganancia del controlador digital completo: polos de Ad - k*Bd*K
ks = [linspace(0, 1, 200) linspace(1, 6, 200)];
P  = zeros(4, numel(ks));
for i = 1:numel(ks), P(:,i) = eig(Ad - ks(i)*Bd*K); end
kmin = ks(find(max(abs(P)) < 1, 1));
kmax = ks(find(max(abs(P)) < 1, 1, 'last'));
fprintf('\nDigital: estable para k en [%.2f, %.2f] veces la ganancia nominal\n', kmin, kmax);

th = linspace(0, 2*pi, 400);
nueva(); subplot(1,2,1);
rlocus(L1d); hold on;
plot(cos(th), sin(th), 'k:');
plot(real(p_in_d), imag(p_in_d), 'rs', 'MarkerSize', 10, 'LineWidth', 2);
legend('off');
title('Lazo interno en z'); axis([0.8 1.05 -0.12 0.12]); axis square; grid on;
subplot(1,2,2);
plot(real(P(:)), imag(P(:)), 'b.', 'MarkerSize', 4); hold on;
plot(cos(th), sin(th), 'k:');
plot(real(pz), imag(pz), 'rs', 'MarkerSize', 10, 'LineWidth', 2);
plot(real(eig(Ad)), imag(eig(Ad)), 'kx', 'MarkerSize', 10, 'LineWidth', 2);
title('Lazo completo en z: eig(A_d - k B_d K)'); xlabel('Re z'); ylabel('Im z');
axis([0.9 1.03 -0.06 0.06]); axis square; grid on;
guardar('rlocus_z');

%% 6. Respuestas escalón (lazo cerrado digital)
% 6a. Lazo interno: escalón de 1° en theta_ref
Tf = 0.5;
[yi, ti] = step(Tin*pi/180, Tf);
mi = metricas(ti, yi(:), pi/180*beta*Kp/(beta*Kp - alpha));
% 6b. Lazo completo, escalón de x_ref = 40 mm.  Estados [x v th w I]
KI  = Kp*Kix;
Fx  = [Kp*Kpx, Kp*Kdx, Kp, Kd];
Acl = [Ad + Bd*(Fx + [KI*Ts 0 0 0]), Bd*KI;  [Ts 0 0 0], 1];
Bcl = [-Bd*(Kp*Kpx + KI*Ts); -Ts];
Ccl = [1 0 0 0 0; 0 0 1 0 0; Fx + [KI*Ts 0 0 0], KI];
Dcl = [0; 0; -(Kp*Kpx + KI*Ts)];
pid_d = ss(Acl, Bcl, Ccl, Dcl, Ts);
lqr_d = ss(Ad - Bd*K, Bd*K(1), [1 0 0 0; 0 0 1 0; -K], [0; 0; K(1)], Ts);
Tf = 10;  r = ref_amp;
[yp, tp] = step(pid_d, Tf);  yp = r*yp;
[yl, tl] = step(lqr_d, Tf);  yl = r*yl;
mp = metricas(tp, yp(:,1), r);
ml = metricas(tl, yl(:,1), yl(end,1));
p_pid = eig(Acl);

fprintf('\nEscalón interno (1°):  ts = %.3f s, Mp = %.1f %%\n', mi(1), mi(2));
fprintf('Escalón x_ref = %g mm:\n', 1000*r);
fprintf('  PID : ts = %.2f s, Mp = %.1f %%, subimpulso = %.1f %%, e_ss = %.2f mm, |theta|max = %.2f°, |a|max = %.2f m/s^2\n', ...
        mp(1), mp(2), mp(3), 1000*(r - yp(end,1)), max(abs(yp(:,2)))*180/pi, max(abs(yp(:,3))));
fprintf('  LQR : ts = %.2f s, Mp = %.1f %%, subimpulso = %.1f %%, e_ss = %.2f mm, |theta|max = %.2f°, |a|max = %.2f m/s^2\n', ...
        ml(1), ml(2), ml(3), 1000*(r - yl(end,1)), max(abs(yl(:,2)))*180/pi, max(abs(yl(:,3))));
fprintf('Polos z PID digital: %s\n|z| máx = %.4f\n', mat2str(p_pid.', 4), max(abs(p_pid)));

nueva();
plot(ti, yi*180/pi, 'LineWidth', 1.5); grid on;
xlabel('t [s]'); ylabel('\theta [°]');
title(sprintf('Lazo interno: escalón de 1° en \\theta_{ref}  (t_s = %.3f s)', mi(1)));
guardar('escalon_interno');

nueva();
subplot(3,1,1);
stairs(tp, 1000*yp(:,1), 'LineWidth', 1.5); hold on; stairs(tl, 1000*yl(:,1), '--', 'LineWidth', 1.2);
plot([0 Tf], 1000*r*[1 1], 'k:'); plot([0 Tf], 1000*x_lim*[1 1], 'r:');
ylabel('x [mm]'); legend('PID cascada', 'LQR', 'x_{ref}', 'límite', 'Location', 'southeast'); grid on;
title(sprintf('Escalón de %g mm en x_{ref} (lazo cerrado digital, T_s = %g ms)', 1000*r, 1000*Ts));
subplot(3,1,2);
stairs(tp, yp(:,2)*180/pi, 'LineWidth', 1.5); hold on; stairs(tl, yl(:,2)*180/pi, '--', 'LineWidth', 1.2);
ylabel('\theta [°]'); grid on;
subplot(3,1,3);
stairs(tp, yp(:,3), 'LineWidth', 1.5); hold on; stairs(tl, yl(:,3), '--', 'LineWidth', 1.2);
ylim([-3 3]);
ylabel('a [m/s^2]'); xlabel('t [s]'); grid on;
guardar('escalon_x');

%% 6c. Elección de Kix: lugar de raíces respecto a la ganancia integral
kis = linspace(0, 3, 301);  Pk = zeros(5, numel(kis));
fprintf('\nBarrido de Kix (escalón de x_ref):\n');
for i = 1:numel(kis)
    KIi = Kp*kis(i);
    Ai  = [Ad + Bd*(Fx + [KIi*Ts 0 0 0]), Bd*KIi;  [Ts 0 0 0], 1];
    Pk(:,i) = eig(Ai);
    if any(abs(kis(i) - [0.1 0.3 0.6 1 2]) < 1e-9)
        Bi = [-Bd*(Kp*Kpx + KIi*Ts); -Ts];
        [yk, tk] = step(ss(Ai, Bi, [1 0 0 0 0], 0, Ts), 15);  mk = metricas(tk, yk(:), 1);
        fprintf('  Kix = %.1f: ts = %5.2f s, Mp = %5.1f %%, polo más lento s = %s\n', ...
                kis(i), mk(1), mk(2), mat2str((log(Pk(abs(Pk(:,i)) == max(abs(Pk(:,i))), i))/Ts).', 3));
    end
end
fprintf('  Inestable a partir de Kix = %.2f\n', kis(find(max(abs(Pk)) > 1, 1)));
Sk = log(Pk)/Ts;
nueva();
plot(real(Sk(:)), imag(Sk(:)), 'b.', 'MarkerSize', 4); hold on;
sk = log(eig(Acl))/Ts;
plot(real(sk), imag(sk), 'rs', 'MarkerSize', 10, 'LineWidth', 2);
plot([0 0], [-4 4], 'k:');
xlim([-6 1]); ylim([-4 4]); grid on;
xlabel('Re s = Re(ln z)/T_s'); ylabel('Im s');
title(sprintf('Lugar de raíces respecto a K_{ix} (0 a 3), polos del lazo digital;  K_{ix} = %.1f', Kix));
guardar('rlocus_ki');

%% 7. Robustez: el lazo digital PID con otra longitud equivalente del péndulo
% En un péndulo rígido alpha = g*beta, así que la incertidumbre es una sola: l = 1/beta
fb = linspace(0.2, 3, 561);  rho = zeros(size(fb));
for i = 1:numel(fb)
    Ar = [0 1 0 0; 0 0 0 0; 0 0 0 1; 0 0 fb(i)*alpha -gam];
    sr = c2d(ss(Ar, [0; 1; 0; -fb(i)*beta], eye(4), zeros(4,1)), Ts, 'zoh');
    rho(i) = max(abs(eig([sr.A + sr.B*(Fx + [KI*Ts 0 0 0]), sr.B*KI; [Ts 0 0 0], 1])));
end
ok = fb(rho < 1);
fprintf('\nRobustez: estable para beta entre %.2f y %.2f veces la nominal (l = %.0f a %.0f mm)\n', ...
        min(ok), max(ok), 1000/(max(ok)*beta), 1000/(min(ok)*beta));
fprintf('Con el modelo de masas (alpha = %.1f, beta = %.2f): factor %.2f, estable = %d\n', ...
        alpha_m, beta_m, beta_m/beta, interp1(fb, double(rho < 1), beta_m/beta, 'nearest'));
