#pragma once
// Generado por matlab/diseno_control.m (varilla uniforme L = 0.30 m directa al eje del encoder)
// Verificado contra sim/pendulo.py. Ts = 0.002 s
#define CTL_HZ 500
#define ALPHA 49.0500f   // g*m*l/J  [1/s^2]
static const float K_LQR[4]   = {-19.558998f, -12.968978f, -49.591321f, -7.000505f};   // Q = diag([400 10 100 1]), R = 1
static const float K_POLOS[4] = {-25.821966f, -14.740723f, -52.706719f, -7.487278f};   // polos s = -3±3j, -8, -9
static const float G_PID[5]   = {60.000000f, 40.000000f, 9.000000f, 0.300000f, 0.250000f};   // Kp, Ki, Kd, kpx, kdx
// Observador de Luenberger [theta, omega], polos s = -60, -70
static const float OBS_A[4] = {1.000098f, 0.002000f, 0.098101f, 1.000058f};
static const float OBS_B[2] = {-0.000010f, -0.010000f};
static const float OBS_L[2] = {0.243878f, 7.491546f};
