"""Parámetros físicos y de implementación del péndulo invertido.
Modelo con entrada = aceleración del carro (motor a pasos)."""
import math

g = 9.81

# Péndulo: varilla uniforme + masa opcional en la punta
m_var = 0.008    # kg  plumón (pesado)
L_var = 0.15     # m   largo total de la varilla
a_var = -0.0265  # m   debajo del eje (+) o, si es negativo, hueco entre eje y extremo inferior.
                 #     Plumón metido 4.5 mm por arriba del cubo (tope a 31 mm del eje): -(31 - 4.5) mm
m_tip = 0.017    # kg  cubo nuevo + 3 tornillos M3 (pesado)
L_tip = 0.0095   # m   eje -> centro de masa del cubo (CAD: z −12..31)
b_p   = 0.0005   # N·m·s/rad  fricción viscosa del pivote

ml = m_var * (L_var / 2 - a_var) + m_tip * L_tip                  # m·l
J = m_var * (L_var**2 / 3 - L_var * a_var + a_var**2) + m_tip * L_tip**2
alpha = g * ml / J
beta = ml / J
gam = b_p / J
# Identificado con los logs del swing-up (3 corridas, R² = 0.998): reemplaza al modelo de masas
alpha, beta, gam = 84.46, 8.61, 0.349

# Fricción del pivote para el swing-up (estimada: medir con oscilación libre)
T_c = 1.41 * J    # N·m  Coulomb identificado (1.41 rad/s²)
b_su = 2e-5       # N·m·s/rad  viscosa
# T_c ≈ 0.35 mN·m reproduce el ciclo límite medido (±55 mm, 1.75 s); se compensa con FC_A
fc_a = 1.0         # m/s^2  compensación de fricción en BALANCE (FC_A en config.h); 1.5 sobrecompensa: ciclo de 2.6 Hz
fc_wd = 0.1        # rad/s  (versión anterior: signo de ω arriba de este umbral)
fc_ws = 0.1        # rad/s  ahora: fc_a·tanh(ω/fc_ws), sin saltos

# Observador de [θ, ω, d] (Kalman estacionario). Ruido de medición = cuantización del encoder (q²/12);
# ruido de proceso en ω y en d (aceleración angular no modelada: fricción, golpes)
obs_sw = 0.006     # rad/s por paso (barrido en sil.py: mismo θ que la derivada con fricción, margen de fase 39° -> 69°)
obs_sd = 1.0       # rad/s² por paso

# Región de captura del swing-up: V = eᵀPe < c_cap con e = [0, v, θ, ω] y P del LQR.
# Guarda además de |θ| < SU_ANG: solo rechaza estados con ω o v excesivas. Capturas reales: V = 1700–4100;
# la más exigente que se recupera en sil.py (α −5 %): V ≈ 9100.
c_cap = 15000

# Envolvente del motor: a máx a v = 0 y a v = v_max (el par baja con la velocidad). Medir con el comando A.
a_v0 = 10.0
a_v1 = 7.0

# Implementación digital
Ts = 1 / 500       # s   periodo de muestreo
a_max = 10         # m/s^2 (A_MAX: con 15 el motor perdió pasos ante un golpe)
v_max = 0.6        # m/s
x_lim = 0.15       # m   X_SUAVE: recorrido 388 mm, ± desde el centro
enc_ppr = 600
enc_cpr = 4 * enc_ppr
N_vel = 5          # ventana de derivada (muestras)
tau_w = 0.004      # s   filtro pasa-bajas de la velocidad angular

# Mecánica del carro
pasos_rev = 200
micropasos = 16
dientes = 20
paso_correa = 2e-3
pasos_m = pasos_rev * micropasos / (dientes * paso_correa)

# Referencia (onda cuadrada)
ref_amp = 0.04     # m
ref_T = 8          # s

# Pesos del LQR
Q = [2000, 50, 300, 3]  # ajustado con el modelo identificado: ciclo ±3 mm, captura más tolerante
R = 1.0

# Control usado en el firmware: "pid" (cascada) o "lqr"
#   θ_ref = −(Kp_x·e_x + Ki_x·∫e_x + Kd_x·v)      PID externo sobre la posición del carro
#   a     =   Kp·(θ − θ_ref) + Kd·ω               PD interno sobre el ángulo
# Kp, Kd, Kp_x y Kd_x salen del LQR (con Ki_x = 0 es el mismo controlador); Ki_x quita el
# offset de x que deja un cero de θ mal puesto (1° ≈ 40 mm sin integral).
control = "pid"
Ki_x = 0.3         # 1/s·rad/m
I_max = 0.05       # m·s  anti-windup
