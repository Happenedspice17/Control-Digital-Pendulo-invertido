"""Swing-up por energía + captura con el LQR, igual que el firmware (comando 'e').

    python swingup.py            # simula, grafica y anima
    python swingup.py --sin-anim # guarda swingup.png
    python swingup.py --buscar   # barre ganancias y muestra las que suben sin salirse del riel

Ley (estado SUBIR del firmware), con θ = 0 arriba y E normalizada por J:
    E = ½·ω² + α·(cos θ − 1)          (0 arriba en reposo, −2α colgando)
    a = sat(k_e·E·sign(ω·cos θ), ±a_su) − k_x·x − k_v·v
Cuando |θ| < ang_cap entra el LQR (BALANCE).
"""
import sys
from pathlib import Path
import numpy as np
from scipy.signal import cont2discrete
from scipy.linalg import solve_discrete_are
import parametros as p

AQUI = Path(__file__).resolve().parent

# LQR (mismo diseño que diseno_lqr.py)
A = np.array([[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, p.alpha, -p.gam]])
B = np.array([[0], [1], [0], [-p.beta]])
Ad, Bd, *_ = cont2discrete((A, B, np.eye(4), np.zeros((4, 1))), p.Ts, method="zoh")
P = solve_discrete_are(Ad, Bd, np.diag(p.Q), np.array([[p.R]]))
K = np.linalg.solve(p.R + Bd.T @ P @ Bd, Bd.T @ P @ Ad).ravel()


def f(s, u):
    return np.array([s[1], u, s[3], p.alpha * np.sin(s[2]) - p.beta * np.cos(s[2]) * u
                     - (p.b_su * s[3] + p.T_c * np.tanh(s[3] / 0.05)) / p.J])


def simular(k_e, a_su, k_x, k_v, ang_cap, T_fin=15.0, th0=np.pi - 0.002, log=False, w_min=0.5, ruido=0.0):
    n = round(T_fin / p.Ts); sub = 5; h = p.Ts / sub
    q = 2 * np.pi / p.enc_cpr
    s = np.array([0.0, 0.0, th0, 0.0])
    hist = np.zeros(p.N_vel + 1) + np.round(th0 / q) * q
    w_f = 0.0; lp = p.Ts / (p.Ts + p.tau_w)
    v = 0.0; bal = False; t_cap = None; x_max = 0.0; sg = 1.0
    rng = np.random.default_rng(0)
    L = np.zeros((n, 6)) if log else None
    for k in range(n):
        th_q = np.round((s[2] + ruido * rng.standard_normal()) / q) * q
        hist = np.append(hist[1:], th_q)
        w_f += lp * ((hist[-1] - hist[0]) / (p.N_vel * p.Ts) - w_f)
        th = (th_q + np.pi) % (2 * np.pi) - np.pi
        if not bal and abs(th) < ang_cap and abs(s[0] + 0.3 * v) < 0.08:
            bal = True; t_cap = k * p.Ts
        if bal:
            if abs(th) > 0.52:
                break                                   # se cayó
            e = np.array([np.clip(s[0], -0.10, 0.10), v, th, w_f])
            u = -K @ e
        else:
            E = 0.5 * w_f**2 + p.alpha * (np.cos(th) - 1)
            if abs(w_f) > w_min:                        # histéresis: con ω≈0 el ruido no cambia el signo
                sg = np.sign(w_f * np.cos(th))
            u = np.clip(k_e * E * sg, -a_su, a_su) - k_x * s[0] - k_v * v
        u = float(np.clip(u, -p.a_max, p.a_max))
        v = float(np.clip(v + u * p.Ts, -p.v_max, p.v_max))
        ua = (v - s[1]) / p.Ts                          # el carro sigue la velocidad comandada (pasos)
        for _ in range(sub):
            k1 = f(s, ua); k2 = f(s + h / 2 * k1, ua); k3 = f(s + h / 2 * k2, ua); k4 = f(s + h * k3, ua)
            s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        s[1] = v
        x_max = max(x_max, abs(s[0]))
        if log:
            L[k] = [k * p.Ts, s[0], v, (s[2] + np.pi) % (2 * np.pi) - np.pi, u, bal]
    estable = bal and abs((s[2] + np.pi) % (2 * np.pi) - np.pi) < 0.1
    return estable, t_cap, x_max, (L[:k + 1] if log else None)


# Ganancias elegidas (se copian a SU_* en firmware/include/config.h)
SU = dict(k_e=3.0, a_su=3.0, k_x=40.0, k_v=2.0, ang_cap=0.35)

def _prueba(g):
    ok, tc, xm, _ = simular(*g, 0.35)
    return (tc, xm, *g) if ok and xm < 0.115 else None


if __name__ == "__main__" and "--buscar" in sys.argv:
    import itertools
    from multiprocessing import Pool
    rejilla = list(itertools.product([0.3, 0.6, 1.2], [6, 8, 12], [10, 20, 40], [3, 5, 10]))
    with Pool() as pool:
        res = [r for r in pool.map(_prueba, rejilla) if r]
    for r in sorted(res)[:15]:
        print(f"t_cap={r[0]:.2f}s  |x|max={r[1]:.3f}  k_e={r[2]}  a_su={r[3]}  k_x={r[4]}  k_v={r[5]}")
    print(len(res), "combinaciones estables")
    sys.exit()

if __name__ != "__main__":
    raise SystemExit   # importado por multiprocessing: solo hacen falta las funciones
ok, t_cap, x_max, L = simular(**SU, log=True)
print("K =", np.round(K, 4))
print(f"Swing-up: {'estable arriba' if ok else 'NO llega/estabiliza'}, captura en t = {t_cap} s, |x| máx = {x_max:.3f} m "
      f"(riel ±{0.1297:.3f} m)")

import matplotlib
if "--sin-anim" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(3, 1, sharex=True, figsize=(8, 7), num="Swing-up")
ax[0].plot(L[:, 0], L[:, 1]); ax[0].axhline(0.1297, ls="--", c="r"); ax[0].axhline(-0.1297, ls="--", c="r"); ax[0].set_ylabel("x [m]")
ax[1].plot(L[:, 0], np.rad2deg(L[:, 3])); ax[1].set_ylabel("θ [°] (0 = arriba)")
ax[2].step(L[:, 0], L[:, 4], where="post"); ax[2].set_ylabel("a [m/s²]"); ax[2].set_xlabel("t [s]")
for a in ax: a.grid(True)
if t_cap:
    for a in ax: a.axvline(t_cap, c="g", ls=":")
fig.tight_layout(); fig.savefig(AQUI / "swingup.png", dpi=120)

if "--sin-anim" not in sys.argv:
    from matplotlib.animation import FuncAnimation
    fa, axa = plt.subplots(num="Animación swing-up")
    axa.set_aspect("equal"); axa.grid(True)
    Lv = p.L_var - p.a_var
    axa.set_xlim(-0.25, 0.25); axa.set_ylim(-Lv - 0.05, Lv + 0.05)
    axa.plot([-0.1297, 0.1297], [0, 0], "k", lw=2)
    carro = plt.Rectangle((-0.04, -0.02), 0.08, 0.04, fc=(0.3, 0.5, 0.8)); axa.add_patch(carro)
    (varil,) = axa.plot([0, 0], [0, Lv], "r", lw=3)

    def cuadro(i):
        k = min(i * 10, len(L) - 1)
        x, th = L[k, 1], L[k, 3]
        carro.set_x(x - 0.04)
        varil.set_data([x, x + Lv * np.sin(th)], [0, Lv * np.cos(th)])
        axa.set_title(f"t = {L[k, 0]:.2f} s  {'BALANCE' if L[k, 5] else 'SUBIR'}")
        return carro, varil

    anim = FuncAnimation(fa, cuadro, frames=len(L) // 10, interval=p.Ts * 10 * 1000, blit=False)
    plt.show()
