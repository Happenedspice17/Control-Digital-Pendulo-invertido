#pragma once
// Generado por python/diseno_lqr.py (2026-11-29)
// m_var = 0.009 kg, L_var = 0.15 m, a_var = -0.0265 m, m_tip = 0.015 kg
// Q = diag([2000, 50, 300, 3]), R = 1, Ts = 0.002 s
#define CTL_HZ 500
static const float K_LQR[4] = {-43.170734f, -22.574451f, -62.413882f, -6.633865f};
#define ALPHA_P 84.4600f   // g·m·l/J [1/s²], para la energía del swing-up
#define BETA_P 8.6100f   // m·l/J [1/m], para el feedforward
// PID en cascada: theta_ref = -(PID_KPX*ex + PID_KIX*int(ex) + PID_KDX*v);  a = PID_KP*(th - theta_ref) + PID_KD*w
#define CONTROL_PID 1
#define PID_KP 62.413882f
#define PID_KD 6.633865f
#define PID_KPX 0.691685f
#define PID_KIX 0.300000f
#define PID_KDX 0.361690f
#define PID_IMAX 0.050000f
