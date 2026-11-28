"""Parámetros físicos y de implementación del péndulo invertido.
Modelo con entrada = aceleración del carro (motor a pasos)."""
import math

g = 9.81

# Péndulo: varilla uniforme + masa opcional en la punta
m_var = 0.054    # kg  (Al Ø8 x 400; husillo Z ≈ 0.13)
L_var = 0.40     # m   largo total de la varilla
a_var = 0.012    # m   parte de la varilla que queda debajo del eje (cubo)
m_tip = 0.00     # kg
L_tip = 0.388    # m   eje -> masa de la punta
b_p   = 0.0005   # N·m·s/rad  fricción viscosa del pivote

ml = m_var * (L_var / 2 - a_var) + m_tip * L_tip                  # m·l
J = m_var * (L_var**2 / 3 - L_var * a_var + a_var**2) + m_tip * L_tip**2
alpha = g * ml / J
beta = ml / J
gam = b_p / J

# Implementación digital
Ts = 1 / 500       # s   periodo de muestreo
a_max = 10         # m/s^2
v_max = 0.45       # m/s
x_lim = 0.20       # m   recorrido útil ± desde el centro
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
ref_amp = 0.10     # m
ref_T = 8          # s

# Pesos del LQR
Q = [200, 10, 100, 1]
R = 1.0
