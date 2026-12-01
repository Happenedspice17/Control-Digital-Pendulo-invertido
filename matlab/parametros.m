%% Parámetros del péndulo invertido (espejo de python/parametros.py)
% Modelo: u = aceleración del carro a,  theta = 0 arriba (positivo hacia +x)
%   theta'' = alpha*sin(theta) - beta*cos(theta)*a - gam*theta' - c_s*sign(theta')

g = 9.81;

%% Modelo por masas y geometría (método 1, varilla anterior: plumón + cubo)
m_var = 0.008;    % kg   varilla (plumón, pesado)
L_var = 0.150;    % m    largo de la varilla
a_var = -0.0265;  % m    hueco entre el eje y el extremo inferior (negativo)
m_tip = 0.017;    % kg   cubo + 3 tornillos M3 (pesado)
L_tip = 0.0095;   % m    eje -> centro de masa del cubo (CAD)

ml = m_var*(L_var/2 - a_var) + m_tip*L_tip;
J  = m_var*(L_var^2/3 - L_var*a_var + a_var^2) + m_tip*L_tip^2;
alpha_m = g*ml/J;
beta_m  = ml/J;

%% Modelo identificado (varilla Ø6 mm, calibración en la placa del 1-dic-2026; botón Calibrar del dashboard)
% (varilla anterior, identificacion.m: alpha 84.46, beta 8.61, gam 0.349, c_s 1.41)
alpha = 57.693;   % 1/s^2
beta  = 5.8522;   % 1/m
gam   = 0.067;    % 1/s     fricción viscosa
c_s   = 0.0088;   % rad/s^2 fricción seca (Coulomb)

%% Implementación digital
Ts    = 1/500;    % s
a_max = 10;       % m/s^2 (con 15 el motor perdió pasos ante un golpe)
v_max = 0.6;      % m/s
x_lim = 0.15;     % m   límite por software (recorrido útil 388.1 mm)
enc_cpr = 4*600;  % cuentas/vuelta (cuadratura x4)
N_vel = 5;        % ventana de la derivada de theta (muestras)
tau_w = 0.004;    % s   filtro de omega
fc_a  = 0.009;    % m/s^2 compensación de fricción seca (varilla Ø6 mm: casi no tiene)
fc_ws = 0.1;      % rad/s  la compensación es fc_a*tanh(omega/fc_ws)

%% Control
Q = [2000 50 300 3];  R = 1;     % pesos LQR sobre [x v theta omega]
Ki_x  = 0.3;                     % integral del lazo de posición
I_max = 0.05;                    % m·s anti-windup
ref_amp = 0.04;  ref_T = 8;      % onda cuadrada de referencia
ff_T  = 1;                       % s, cambio de referencia con feedforward (0 = escalón)

%% Swing-up por energía (config.h SU_*)
su_e0   = 0.1845;  % 1/s^2, energía extra abajo (escala con c_s)
su_ke   = 3;
su_amax = 4;       % m/s^2
su_kx   = 30;      % 1/s^2
su_kv   = 6;       % 1/s
su_cap  = 0.08;    % m
a_v0    = 7.2;     % m/s^2, envolvente del motor a v = 0
a_v1    = 6.4;     % m/s^2, ídem a v = v_max
