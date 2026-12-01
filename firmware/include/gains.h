#pragma once
// Generado por python/diseno_lqr.py (2026-12-01)
// α = 57.693, β = 5.8522, γ = 0.067 (varilla Ø6 mm, calibración del 1-dic-2026; ver parametros.py)
// Q = diag([2000, 50, 300, 3]), R = 1, Ts = 0.002 s
#define CTL_HZ 500
static const float K_LQR[4] = {-43.396453f, -24.172502f, -70.879276f, -9.180349f};
#define ALPHA_P 57.6930f   // g·m·l/J [1/s²], para la energía del swing-up
#define BETA_P 5.8522f   // m·l/J [1/m], para el feedforward
// PID en cascada: theta_ref = -(PID_KPX*ex + PID_KIX*int(ex) + PID_KDX*v);  a = PID_KP*(th - theta_ref) + PID_KD*w
#define CONTROL_PID 1
#define PID_KP 70.879276f
#define PID_KD 9.180349f
#define PID_KPX 0.612259f
#define PID_KIX 0.300000f
#define PID_KDX 0.341038f
#define PID_IMAX 0.050000f
#define GAMMA_P 0.0670f   // 1/s, fricción viscosa (observador)
// Observador de [θ, ω, d] (Kalman estacionario, ver obs_paso en ley.c)
static const float L_OBS[3] = {0.300177f, 27.821887f, 1106.919607f};
// P del LQR (triángulo superior por renglones): V = eᵀPe para la captura del swing-up
static const float P_LYAP[10] = {557015.630f, 142076.190f, 211813.618f, 28099.127f, 57535.862f, 89426.031f, 11952.092f, 177795.659f, 21475.583f, 2846.050f};
#define C_CAP 15000.0f   // entra el LQR si V(0, v, θ, ω) < C_CAP (ver python/sil.py)
#define FC_WS 0.1000f   // rad/s, compensación de fricción FC_A·tanh(ω/FC_WS)
#define A_V0 7.20f   // m/s², aceleración máx. a v = 0
#define A_V1 6.40f   // m/s², aceleración máx. a v = V_MAX
