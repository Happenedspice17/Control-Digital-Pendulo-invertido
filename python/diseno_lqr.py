"""Diseño LQR discreto, simulación no lineal y exportación a firmware/include/gains.h.

    python diseno_lqr.py            # diseña, escribe gains.h, grafica y anima
    python diseno_lqr.py --sin-anim # sin animación (guarda respuesta.png)
"""
import sys, datetime
from pathlib import Path
import numpy as np
from scipy.signal import cont2discrete
from scipy.linalg import solve_discrete_are
import parametros as p

AQUI = Path(__file__).resolve().parent

# Modelo lineal  s = [x, x_dot, theta, theta_dot],  u = aceleración del carro
A = np.array([[0, 1, 0, 0],
              [0, 0, 0, 0],
              [0, 0, 0, 1],
              [0, 0, p.alpha, -p.gam]])
B = np.array([[0], [1], [0], [-p.beta]])

print("Polos lazo abierto:", np.round(np.linalg.eigvals(A), 4))
ctrb = np.hstack([np.linalg.matrix_power(A, i) @ B for i in range(4)])
print("Rango controlabilidad:", np.linalg.matrix_rank(ctrb), "/ 4")

Ad, Bd, *_ = cont2discrete((A, B, np.eye(4), np.zeros((4, 1))), p.Ts, method="zoh")
Q = np.diag(p.Q); R = np.array([[p.R]])
P = solve_discrete_are(Ad, Bd, Q, R)
K = np.linalg.solve(R + Bd.T @ P @ Bd, Bd.T @ P @ Ad).ravel()

# Observador de [θ, ω, d]: modelo de Euler a Ts (el mismo que obs_paso en firmware/src/ley.c), Kalman estacionario
Ao = np.array([[1, p.Ts, 0], [p.alpha * p.Ts, 1 - p.gam * p.Ts, p.Ts], [0, 0, 1]]); Co = np.array([[1.0, 0, 0]])
Po = solve_discrete_are(Ao.T, Co.T, np.diag([0, p.obs_sw ** 2, p.obs_sd ** 2]), np.array([[(2 * np.pi / p.enc_cpr) ** 2 / 12]]))
L_obs = (Po @ Co.T / (Co @ Po @ Co.T + (2 * np.pi / p.enc_cpr) ** 2 / 12)).ravel()
for nom, al in (("arriba", p.alpha), ("colgando", -p.alpha)):
    Ae = Ao.copy(); Ae[1, 0] = al * p.Ts
    pe = np.log(np.linalg.eigvals((np.eye(3) - np.outer(L_obs, Co)) @ Ae).astype(complex)) / p.Ts
    print(f"Observador ({nom}): L = {np.round(L_obs, 4)}, polos s = {np.round(pe, 1)}")
P_lyap = [P[i, j] for i in range(4) for j in range(i, 4)]
pz = np.linalg.eigvals(Ad - Bd @ K[None, :])
print("K =", np.round(K, 4))
print("|polos z| =", np.round(np.abs(pz), 4))
print("Polos equivalentes s =", np.round(np.log(pz.astype(complex)) / p.Ts, 3))

# PID en cascada equivalente (ver parametros.py)
Kp, Kd, Kp_x, Kd_x = -K[2], -K[3], K[0] / K[2], K[1] / K[2]
print(f"PID: Kp={Kp:.3f} Kd={Kd:.3f} | Kp_x={Kp_x:.4f} Ki_x={p.Ki_x} Kd_x={Kd_x:.4f}  (control = {p.control})")

# Exportar ganancias
gh = AQUI.parent / "firmware" / "include" / "gains.h"
gh.write_text(
    "#pragma once\n"
    f"// Generado por python/diseno_lqr.py ({datetime.date.today()})\n"
    f"// α = {p.alpha}, β = {p.beta}, γ = {p.gam} (varilla Ø6 mm, calibración del 1-dic-2026; ver parametros.py)\n"
    f"// Q = diag({p.Q}), R = {p.R:g}, Ts = {p.Ts:g} s\n"
    f"#define CTL_HZ {round(1 / p.Ts)}\n"
    "static const float K_LQR[4] = {" + ", ".join(f"{k:.6f}f" for k in K) + "};\n"
    f"#define ALPHA_P {p.alpha:.4f}f   // g·m·l/J [1/s²], para la energía del swing-up\n"
    f"#define BETA_P {p.beta:.4f}f   // m·l/J [1/m], para el feedforward\n"
    f"// PID en cascada: theta_ref = -(PID_KPX*ex + PID_KIX*int(ex) + PID_KDX*v);  a = PID_KP*(th - theta_ref) + PID_KD*w\n"
    f"#define CONTROL_PID {int(p.control == 'pid')}\n"
    f"#define PID_KP {Kp:.6f}f\n#define PID_KD {Kd:.6f}f\n"
    f"#define PID_KPX {Kp_x:.6f}f\n#define PID_KIX {p.Ki_x:.6f}f\n#define PID_KDX {Kd_x:.6f}f\n"
    f"#define PID_IMAX {p.I_max:.6f}f\n"
    f"#define GAMMA_P {p.gam:.4f}f   // 1/s, fricción viscosa (observador)\n"
    "// Observador de [θ, ω, d] (Kalman estacionario, ver obs_paso en ley.c)\n"
    "static const float L_OBS[3] = {" + ", ".join(f"{v:.6f}f" for v in L_obs) + "};\n"
    "// P del LQR (triángulo superior por renglones): V = eᵀPe para la captura del swing-up\n"
    "static const float P_LYAP[10] = {" + ", ".join(f"{v:.3f}f" for v in P_lyap) + "};\n"
    f"#define C_CAP {p.c_cap:.1f}f   // entra el LQR si V(0, v, θ, ω) < C_CAP (ver python/sil.py)\n"
    f"#define FC_WS {p.fc_ws:.4f}f   // rad/s, compensación de fricción FC_A·tanh(ω/FC_WS)\n"
    f"#define A_V0 {p.a_v0:.2f}f   // m/s², aceleración máx. a v = 0\n"
    f"#define A_V1 {p.a_v1:.2f}f   // m/s², aceleración máx. a v = V_MAX\n")
print("Ganancias escritas en", gh)

# Simulación no lineal con efectos digitales (cuantización, derivada, filtro, saturación)
def f(s, u):
    return np.array([s[1], u, s[3], p.alpha * np.sin(s[2]) - p.beta * np.cos(s[2]) * u - p.gam * s[3]
                     - p.T_c * np.tanh(s[3] / 0.01) / p.J])

T_fin = 2 * p.ref_T
n = round(T_fin / p.Ts); sub = 10; h = p.Ts / sub
q = 2 * np.pi / p.enc_cpr
s = np.array([0, 0, np.deg2rad(3), 0.0])
hist = np.zeros(p.N_vel + 1); w_f = 0.0; lp = p.Ts / (p.Ts + p.tau_w); I = 0.0
log_t, log_s, log_u, log_r = np.zeros(n), np.zeros((n, 4)), np.zeros(n), np.zeros(n)

for k in range(n):
    t = k * p.Ts
    xr = p.ref_amp * (1 - 2 * ((t % p.ref_T) >= p.ref_T / 2))
    th_q = np.round(s[2] / q) * q
    hist = np.append(hist[1:], th_q)
    w_f += lp * ((hist[-1] - hist[0]) / (p.N_vel * p.Ts) - w_f)
    if p.control == "pid":
        ex = np.clip(s[0] - xr, -0.10, 0.10)
        I = np.clip(I + ex * p.Ts, -p.I_max, p.I_max)
        th_r = -(Kp_x * ex + p.Ki_x * I + Kd_x * s[1])
        u = Kp * (th_q - th_r) + Kd * w_f
    else:
        u = -K @ np.array([s[0] - xr, s[1], th_q, w_f])
    u -= p.fc_a * np.tanh(w_f / p.fc_ws)   # como ley_balance (firmware/src/ley.c); la simulación fiel es python/sil.py
    u = float(np.clip(u, -p.a_max, p.a_max))
    for _ in range(sub):
        k1 = f(s, u); k2 = f(s + h / 2 * k1, u); k3 = f(s + h / 2 * k2, u); k4 = f(s + h * k3, u)
        s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    s[1] = np.clip(s[1], -p.v_max, p.v_max)
    log_t[k], log_s[k], log_u[k], log_r[k] = t, s, u, xr

print(f"max |x| = {np.abs(log_s[:, 0]).max():.3f} m (límite {p.x_lim}),  "
      f"max |theta| = {np.rad2deg(np.abs(log_s[:, 2])).max():.2f}°,  "
      f"saturación de a: {100 * np.mean(np.abs(log_u) >= p.a_max):.1f} % del tiempo")

import matplotlib
if "--sin-anim" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(4, 1, sharex=True, figsize=(8, 8), num="Respuesta")
ax[0].plot(log_t, log_s[:, 0], label="x"); ax[0].plot(log_t, log_r, "--", label="x_ref"); ax[0].set_ylabel("x [m]"); ax[0].legend()
ax[1].plot(log_t, log_s[:, 1]); ax[1].set_ylabel("v [m/s]")
ax[2].plot(log_t, np.rad2deg(log_s[:, 2])); ax[2].set_ylabel("θ [°]")
ax[3].step(log_t, log_u, where="post"); ax[3].set_ylabel("a [m/s²]"); ax[3].set_xlabel("t [s]")
for a in ax: a.grid(True)
fig.tight_layout()
fig.savefig(AQUI / "respuesta.png", dpi=120)

if "--sin-anim" not in sys.argv:
    from matplotlib.animation import FuncAnimation
    fa, axa = plt.subplots(num="Animación")
    axa.set_aspect("equal"); axa.grid(True)
    axa.set_xlim(-p.x_lim - 0.1, p.x_lim + 0.1); axa.set_ylim(-0.1, p.L_var + 0.1)
    axa.plot([-p.x_lim, p.x_lim], [0, 0], "k", lw=2)
    carro = plt.Rectangle((-0.04, -0.02), 0.08, 0.04, fc=(0.3, 0.5, 0.8)); axa.add_patch(carro)
    (varil,) = axa.plot([0, 0], [0, p.L_var], "r", lw=3)
    (refm,) = axa.plot(0, -0.05, "k^")
    Lv = p.L_var - p.a_var

    def cuadro(i):
        k = i * 10
        x, th = log_s[k, 0], log_s[k, 2]
        carro.set_x(x - 0.04)
        varil.set_data([x, x + Lv * np.sin(th)], [0, Lv * np.cos(th)])
        refm.set_data([log_r[k]], [-0.05])
        axa.set_title(f"t = {log_t[k]:.2f} s")
        return carro, varil, refm

    anim = FuncAnimation(fa, cuadro, frames=n // 10, interval=p.Ts * 10 * 1000, blit=False)
    plt.show()
