"""Réplica en Python del control del firmware (mismo orden de operaciones) + planta no lineal.
Uso: python sim/pendulo.py   -> diseña ganancias, simula swing-up + cada controlador y hace asserts.
"""
import os
import re

import numpy as np
from scipy.linalg import expm, solve_discrete_are
from scipy.signal import place_poles

g = 9.81
L = 0.30                       # m, varilla uniforme directa al eje del encoder
alpha, beta, gam = 1.5 * g / L, 1.5 / L, 0.02   # gam = b_p/J, a medir
Ts = 1 / 500
ENC_CPR = 2400

# Constantes del control: se leen del firmware para simular exactamente lo que se compila
_fw = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'firmware', 'include')
_cfg = dict(re.findall(r'#define\s+(\w+)\s+(-?[\d.]+)f?\b', open(os.path.join(_fw, 'config.h')).read()))
for _n in ('A_MAX V_MAX X_SUAVE N_VEL TAU_W V_SW K_SW KX_SW TAU_SW E_INI E_RAMPA E_TOPE V_KICK T_KICK_MS '
           'ANG_CAPT W_CAPT X_CAPT ANG_CAIDA EX_MAX I_MAX A_FRENO').split():
    globals()[_n] = float(_cfg[_n])
N_VEL = int(N_VEL)
W0 = np.sqrt(alpha)

def c2d(A, B):
    n = A.shape[0]
    M = expm(np.block([[A, B], [np.zeros((B.shape[1], n + B.shape[1]))]]) * Ts)
    return M[:n, :n], M[:n, n:]


def disenar():
    A = np.array([[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, alpha, -gam]], float)
    B = np.array([[0], [1], [0], [-beta]], float)
    Ad, Bd = c2d(A, B)
    Q, R = np.diag([400, 10, 100, 1.0]), np.eye(1)
    P = solve_discrete_are(Ad, Bd, Q, R)
    K_lqr = np.linalg.solve(R + Bd.T @ P @ Bd, Bd.T @ P @ Ad).ravel()
    ps = np.array([-3 + 3j, -3 - 3j, -8, -9])          # polos deseados en s
    K_pol = place_poles(Ad, Bd, np.exp(ps * Ts)).gain_matrix.ravel()
    # Observador de Luenberger para [theta, omega] midiendo theta
    Ao, Bo = Ad[2:, 2:], Bd[2:]
    Lo = place_poles(Ao.T, np.array([[1.0], [0.0]]), np.exp(np.array([-60, -70]) * Ts)).gain_matrix.ravel()
    return dict(Ad=Ad, Bd=Bd, K_lqr=K_lqr, K_pol=K_pol, Ao=Ao, Bo=Bo.ravel(), Lo=Lo)


# PID en cascada: theta_ref = -(kpx*ex + kdx*v);  a = Kp*e + Ki*int(e) + Kd*omega
PID = np.array([60.0, 40.0, 9.0, 0.30, 0.25])   # Kp, Ki, Kd, kpx, kdx


def env(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def simular(d, modo=0, obs=False, T=12.0, th0=np.pi, swing=True, xr_fn=lambda t: 0.0, ruido_th0=0.0):
    f = lambda s, u: np.array([s[1], u, s[3], alpha * np.sin(s[2]) - beta * np.cos(s[2]) * u - gam * s[3]])
    s = np.array([0.0, 0.0, th0 + ruido_th0, 0.0])
    q = 2 * np.pi / ENC_CPR
    hist = [round((s[2] - np.pi) / q)] * (N_VEL + 1)
    w = 0.0; v = 0.0; a = 0.0; integ = 0.0
    est = 'SWING' if swing else 'BALANCE'
    xh = np.zeros(2); tKick = T_KICK_MS / 1000; Eref = E_INI; E = -2.0; wAnt = 0.0; thAnt = 0.0
    log = []
    for k in range(int(T / Ts)):
        t = k * Ts
        c = round((s[2] - np.pi) / q)            # cuentas, 0 = abajo
        th = env(c * q + np.pi)
        hist = hist[1:] + [c]
        w += Ts / (Ts + TAU_W) * ((hist[-1] - hist[0]) * q / (N_VEL * Ts) - w)
        x = s[0]
        # observador (predictor): corrige con la medida y usa 'a' del periodo anterior ya aplicado
        thh, wh = xh
        if obs and est == 'BALANCE':
            th_u, w_u = thh, wh
        else:
            th_u, w_u = th, w
        if est == 'SWING':
            # energía medida donde no depende del modelo: en el punto de retorno (w=0) o al cruzar arriba
            if w * wAnt < 0:
                E = np.cos(th) - 1
            elif th * thAnt < 0 and abs(th) < 1:
                E = 0.5 * w * w / W0**2
            wAnt, thAnt = w, th
            if abs(th) < ANG_CAPT and abs(w + W0 * th) < W_CAPT and abs(x) < X_CAPT:   # llega sobre la variedad estable
                est = 'BALANCE'; integ = 0.0; xh = np.array([th, w]); th_u, w_u = th, w
            else:
                # bombeo: v = -k*sin(theta) => dE/dt = k*(beta/alpha)*(w*cos)^2 >= 0, recorrido ~ k/w0
                # la energía objetivo sube despacio hasta que la llegada arriba cae en la ventana de captura
                if E < -0.3 or Eref > E_TOPE:
                    Eref = E_INI
                else:
                    Eref += E_RAMPA * Ts
                vt = -V_SW * np.clip(K_SW * (Eref - E), -1, 1) * np.sin(th) - KX_SW * x
                if t < tKick:
                    vt = V_KICK
                vt = float(np.clip(vt, -V_SW, V_SW))
                a = (vt - v) / TAU_SW
                a = float(np.clip(a, -A_MAX, A_MAX))
        if est == 'BALANCE':
            if abs(th) > ANG_CAIDA or abs(x) > X_SUAVE:
                est = 'CAIDA'
            else:
                ex = float(np.clip(x - xr_fn(t), -EX_MAX, EX_MAX))
                if modo == 2:
                    e = th_u + PID[3] * ex + PID[4] * v
                    integ = float(np.clip(integ + e * Ts, -I_MAX, I_MAX))
                    a = PID[0] * e + PID[1] * integ + PID[2] * w_u
                else:
                    K = d['K_lqr'] if modo == 0 else d['K_pol']
                    a = -(K[0] * ex + K[1] * v + K[2] * th_u + K[3] * w_u)
                a = float(np.clip(a, -A_MAX, A_MAX))
        if est == 'CAIDA':                       # frena y, si venía de swing-up, reintenta
            a = 0.0
            v = v - np.sign(v) * min(abs(v), A_FRENO * Ts)
            if v == 0 and swing:
                est = 'SWING'
        vn = float(np.clip(v + a * Ts, -V_MAX, V_MAX))
        a_real = (vn - v) / Ts
        v = vn
        xh = d['Ao'] @ xh + d['Bo'] * a_real + d['Lo'] * (th - xh[0]) if est == 'BALANCE' else np.array([th, w])
        if est == 'CAIDA':
            xh = np.array([th, w])
        h = Ts / 10
        for _ in range(10):
            k1 = f(s, a_real); k2 = f(s + h / 2 * k1, a_real); k3 = f(s + h / 2 * k2, a_real); k4 = f(s + h * k3, a_real)
            s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        log.append((t, s[0], v, env(s[2]), s[3], a, est))
    return log


if __name__ == '__main__':
    d = disenar()
    np.set_printoptions(precision=4, suppress=True)
    print('K_lqr', d['K_lqr']); print('K_pol', d['K_pol']); print('Lo', d['Lo'])

    # gains.h (generado por MATLAB) debe coincidir con este diseño
    gh = open(os.path.join(_fw, 'gains.h')).read()
    arr = lambda n: np.array([float(x.rstrip('f')) for x in re.search(n + r'\[\d\]\s*=\s*\{([^}]*)\}', gh).group(1).split(',')])
    for n, val in [('K_LQR', d['K_lqr']), ('K_POLOS', d['K_pol']), ('G_PID', PID), ('OBS_A', d['Ao'].ravel()), ('OBS_B', d['Bo']), ('OBS_L', d['Lo'])]:
        assert np.allclose(arr(n), val, rtol=2e-3, atol=2e-5), f'gains.h {n} no coincide: {arr(n)} vs {val}'
    assert abs(float(re.search(r'ALPHA\s+([\d.]+)', gh).group(1)) - alpha) < 1e-3

    # swing-up + cada controlador, con y sin observador, siguiendo una onda cuadrada
    ref = lambda t: REF if (t % 8) < 4 else -REF
    REF = float(_cfg['REF_AMP'])
    for modo, nom in enumerate(['LQR', 'POLOS', 'PID']):
        for obs in (False, True):
            lg = simular(d, modo, obs, T=24, xr_fn=lambda t: ref(t) if t > 8 else 0.0, ruido_th0=0.01)
            tb = next((r[0] for r in lg if r[6] == 'BALANCE'), None)
            xs = np.array([r[1] for r in lg]); ths = np.array([r[3] for r in lg[-2000:]])
            print(f'{nom:5s} obs={int(obs)} captura t={tb:.1f} s  |x|max={abs(xs).max()*1000:.0f} mm  th_rms={np.degrees(ths.std()):.2f} deg')
            assert lg[-1][6] == 'BALANCE' and tb < 15 and abs(xs).max() < X_SUAVE, nom

    # robustez del swing-up: planta distinta al modelo (escala de alpha/beta, fricción, ángulo inicial)
    a0, b0 = alpha, beta
    for sc, gm, n0 in [(1, 0.0, 0.01), (0.85, 0.03, 0.005), (1.15, 0.03, 0), (1.05, 0.04, 0.02), (0.95, 0.1, 0.003), (0.92, 0.15, 0)]:
        alpha, beta, gam = a0 * sc, b0 * sc, gm
        lg = simular(d, 0, False, T=40, ruido_th0=n0)
        tb = max((r[0] for r, q in zip(lg[1:], lg) if r[6] == 'BALANCE' and q[6] != 'BALANCE'), default=np.nan)
        xm = max(abs(r[1]) for r in lg)
        print(f'planta x{sc} fricción {gm}: captura t={tb:.1f} s  |x|max={xm*1000:.0f} mm')
        assert all(r[6] == 'BALANCE' for r in lg[-1000:]) and xm < X_SUAVE
    print('OK')
