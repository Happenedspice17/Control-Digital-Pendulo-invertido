#pragma once
// Generado por python/diseno_lqr.py (2026-11-29)
// m_var = 0.009 kg, L_var = 0.15 m, a_var = -0.0265 m, m_tip = 0.015 kg
// Q = diag([500, 20, 100, 1]), R = 1, Ts = 0.002 s
#define CTL_HZ 500
static const float K_LQR[4] = {-21.791412f, -14.180448f, -50.796504f, -4.234723f};
#define ALPHA_P 91.7065f   // g·m·l/J [1/s²], para la energía del swing-up
