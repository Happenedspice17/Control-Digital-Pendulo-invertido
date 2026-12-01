#pragma once
// Generado por python/diseno_lqr.py (2026-12-01)
// m_var = 0.008 kg, L_var = 0.15 m, a_var = -0.0265 m, m_tip = 0.017 kg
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
#define GAMMA_P 0.3490f   // 1/s, fricción viscosa (observador)
// Observador de [θ, ω, d] (Kalman estacionario, ver obs_paso en ley.c)
static const float L_OBS[3] = {0.300011f, 27.789420f, 1107.050706f};
// P del LQR (triángulo superior por renglones): V = eᵀPe para la captura del swing-up
static const float P_LYAP[10] = {522910.991f, 123695.041f, 158198.395f, 16964.312f, 48455.781f, 64946.995f, 6980.753f, 120374.074f, 11264.869f, 1207.824f};
#define C_CAP 15000.0f   // entra el LQR si V(0, v, θ, ω) < C_CAP (ver python/sil.py)
#define FC_WS 0.1000f   // rad/s, compensación de fricción FC_A·tanh(ω/FC_WS)
#define A_V0 10.00f   // m/s², aceleración máx. a v = 0
#define A_V1 7.00f   // m/s², aceleración máx. a v = V_MAX
