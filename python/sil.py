"""Simulación software-in-the-loop: la ley de control es firmware/src/ley.c compilada tal cual.

    python sil.py            # corre todas las pruebas, imprime métricas y guarda las figuras del reporte
    python sil.py --check    # solo las pruebas (para CI): sale con error si alguna no pasa

La planta "real" es la varilla Ø6 mm identificada en la placa el 1-dic-2026 (python/parametros.py: α, β, γ y
fricción seca c_s); el desfase de modelo se prueba con α ±5 % y fricción ×0.7/×1.5. (La varilla anterior usaba
el modelo física + red de python/modelo_ml.md: α 88.76, β 8.543, γ 0.358, 1.43 rad/s², contra α 84.46 del
firmware.) θ se cuantiza a 2400 cuentas/vuelta y x a 60 000 cuentas/m.
"""
import ctypes, subprocess, sys
from pathlib import Path
import numpy as np
import parametros as p

AQUI = Path(__file__).resolve().parent
FW = AQUI.parent / "firmware"
LIB = AQUI / "build" / "libley.so"
FIG = AQUI.parent / "docs" / "reporte" / "fig"
F = ctypes.c_float
PF = ctypes.POINTER(F)


def compilar():
    LIB.parent.mkdir(exist_ok=True)
    src = FW / "src" / "ley.c"
    if not LIB.exists() or LIB.stat().st_mtime < max(src.stat().st_mtime, (FW / "include" / "ley.h").stat().st_mtime):
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-I", str(FW / "include"), str(src), "-o", str(LIB), "-lm"],
                       check=True)
    return ctypes.CDLL(str(LIB))


ley = compilar()


class Obs(ctypes.Structure):
    _fields_ = [("th", F), ("w", F), ("d", F), ("inov", F)]


class Ref(ctypes.Structure):
    _fields_ = [("xr", F), ("vr", F), ("thr", F), ("wr", F), ("aff", F)]


class Bode(ctypes.Structure):
    _fields_ = [("f", F), ("ucs", F), ("ucc", F), ("us", F), ("uc", F), ("n", ctypes.c_uint32)]


for nombre, res, args in [
    ("ley_envolver", F, [F]),
    ("ley_iniciar", None, []),
    ("obs_iniciar", None, [ctypes.POINTER(Obs), F]),
    ("obs_paso", None, [ctypes.POINTER(Obs), F, F, F, F, F, PF, F]),
    ("ley_balance", F, [PF, F, F, PF, PF, F, F, F, F, F, F, ctypes.c_int]),
    ("ley_energia", F, [F, F, F]),
    ("ley_energia_ctl", F, [F, F, F, F, F, F, F, F, F, F, F, F, PF]),
    ("ley_bajar", F, [F, F, F, F, F, F, F]),
    ("ley_plana", None, [PF, F, F, ctypes.POINTER(Ref)]),
    ("ley_ff", None, [F, F, F, F, F, F, ctypes.POINTER(Ref)]),
    ("ley_ff_tiempo", F, [F, F, F, F]),
    ("ley_ff_exceso", F, [F, F, F]),
    ("ley_ff_vpico", F, [F, F, F]),
    ("ley_k_valido", ctypes.c_int, [PF, F, F]),
    ("ley_lyap", F, [PF, PF]),
    ("ley_amax", F, [F, F, F, F]),
    ("bode_iniciar", None, [ctypes.POINTER(Bode), F]),
    ("bode_acum", None, [ctypes.POINTER(Bode), F, F, F]),
    ("bode_resultado", None, [ctypes.POINTER(Bode), PF, PF]),
]:
    fn = getattr(ley, nombre)
    fn.restype, fn.argtypes = res, args


ley.ley_iniciar()


def fa(v):
    return (F * len(v))(*v)


# ---------- ganancias tal como quedan en firmware/include/gains.h ----------
def leer_gains():   # config.h y gains.h, tal como los compila el firmware
    g = {}
    for l in ((FW / "include" / "config.h").read_text() + (FW / "include" / "gains.h").read_text()).splitlines():
        if l.startswith("#define"):
            t = l.split()
            try:
                g[t[1]] = float(t[2].rstrip("f"))
            except ValueError:
                pass
        elif "[" in l and "{" in l:
            n = l.split("[")[0].split()[-1]
            g[n] = [float(x.strip().rstrip("f")) for x in l.split("{")[1].split("}")[0].split(",")]
    return g


G = leer_gains()
TS = 1 / G["CTL_HZ"]
AL, BE, GA = G["ALPHA_P"], G["BETA_P"], G["GAMMA_P"]
QTH = 2 * np.pi / p.enc_cpr
QX = 1 / 60000
REAL = dict(al=p.alpha, be=p.beta, ga=p.gam, c=p.c_s)   # planta "real": varilla Ø6 mm identificada (1-dic-2026)


def planta(s, u, h, pl, dist=0.0):
    """Un paso h de θ, ω con RK4; el carro sigue la velocidad que se le manda."""
    def f(z):
        return np.array([z[1], pl["al"] * np.sin(z[0]) - pl["be"] * np.cos(z[0]) * u - pl["ga"] * z[1]
                         - pl["c"] * np.tanh(z[1] / 0.01) + dist])
    k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
    return s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


class Sim:
    """Lazo de 500 Hz como en main.cpp: medir, estimar, ley, integrar v, planta con 10 subpasos."""

    def __init__(self, th0=0.0, w0=0.0, x0=0.0, observador=True, friccion_tanh=True, pl=REAL, ruido=0.0, semilla=1):   # como el firmware (o1)
        self.s = np.array([th0, w0]); self.x = x0; self.v = 0.0; self.aApl = 0.0
        self.obsOn, self.tanh, self.pl = observador, friccion_tanh, pl
        self.o = Obs(); ley.obs_iniciar(ctypes.byref(self.o), th0)
        self.o.w = w0
        self.hist = [round(th0 / QTH)] * (p.N_vel + 1); self.wf = w0
        self.K = fa(G_K); self.L = fa(G["L_OBS"]); self.iX = F(0); self.sg = F(1)
        self.rng = np.random.default_rng(semilla); self.ruido = ruido; self.fca = G["FC_A"]

    def medir(self):
        c = round(self.s[0] / QTH)
        self.hist = self.hist[1:] + [c]
        self.wf += TS / (TS + p.tau_w) * ((self.hist[-1] - self.hist[0]) * QTH / (p.N_vel * TS) - self.wf)
        th = float(ley.ley_envolver(c * QTH))
        ley.obs_paso(ctypes.byref(self.o), th, self.aApl, AL, BE, GA, self.L, TS)
        x = round(self.x / QX) * QX
        if self.obsOn:
            return x, th, self.o.w, self.o.th
        return x, th, self.wf, th

    def aplicar(self, a, dist=0.0):
        vn = float(np.clip(self.v + a * TS, -p.v_max, p.v_max))
        self.aApl = (vn - self.v) / TS
        for _ in range(10):
            self.s = planta(self.s, self.aApl, TS / 10, self.pl, dist + self.ruido * self.rng.standard_normal())
        self.s[0] = (self.s[0] + np.pi) % (2 * np.pi) - np.pi
        self.x += (self.v + vn) / 2 * TS; self.v = vn

    def balance(self, x, th, w, ref=None, integrar=True, amax=None):
        r = ref or Ref()
        e = fa([float(np.clip(x - r.xr, -0.1, 0.1)), self.v - r.vr, th - r.thr, w - r.wr])
        fcws = G["FC_WS"] if self.tanh else 0.0
        a = ley.ley_balance(self.K, G["PID_KIX"], G["PID_IMAX"], ctypes.byref(self.iX), e, r.aff, self.fca,
                            fcws, w, amax or ley.ley_amax(self.v, G["A_V0"], G["A_V1"], p.v_max), TS, int(integrar))
        if not self.tanh and abs(w) > p.fc_wd:   # versión anterior: compensación con signo
            a -= self.fca * np.sign(w)
        return a


G_K = G["K_LQR"]


def correr(sim, n, ley_fn, dist=lambda k: 0.0):
    log = np.zeros((n, 8))
    for k in range(n):
        x, th, w, thf = sim.medir()
        a = ley_fn(k, x, th, w, thf)
        log[k] = [k * TS, sim.x, sim.v, sim.s[0], sim.s[1], a, w, sim.o.d]
        sim.aplicar(a, dist(k))
    return log


# ---------- pruebas ----------
def prueba_observador():
    """Balance 10 s: derivada + filtro y FC_A 1.5 con signo (antes) contra observador y FC_A·tanh (ahora)."""
    res = {}
    for nom, obs, tan, fca in [("antes", False, False, 1.5), ("fricción", False, True, G["FC_A"]), ("observador", True, True, G["FC_A"])]:
        s = Sim(th0=0.03, observador=obs, friccion_tanh=tan, ruido=0.5)
        s.fca = fca
        log = correr(s, int(10 / TS), lambda k, x, th, w, thf: s.balance(x, thf, w))
        q = log[int(2 / TS):]
        res[nom] = dict(log=log, th_rms=np.degrees(q[:, 3].std()), a_rms=q[:, 5].std(), x_rms=1e3 * q[:, 1].std(),
                        w_err=np.sqrt(np.mean((q[:, 6] - q[:, 4]) ** 2)))
    return res


def prueba_golpe(w0):
    s = Sim(w0=w0)
    log = correr(s, int(3 / TS), lambda k, x, th, w, thf: s.balance(x, thf, w))
    return log, abs(log[-1, 3]) < 0.05 and np.abs(log[:, 3]).max() < p.x_lim * 0 + 0.52 and np.abs(log[:, 1]).max() < p.x_lim


def recupera(e0):
    """¿El balance se recupera desde [0, v, θ, ω] con xr = x (captura sin salto)?"""
    s = Sim(th0=e0[2], w0=e0[3]); s.v = e0[1]
    for k in range(int(2.5 / TS)):
        x, th, w, thf = s.medir()
        if abs(s.s[0]) > 0.52 or abs(s.x) > 0.14:
            return False
        s.aplicar(s.balance(x, thf, w))
    return abs(s.s[0]) < 0.05


def frontera_captura(n=40, semilla=0):
    """c máximo tal que todos los estados muestreados con V = c se recuperan."""
    rng = np.random.default_rng(semilla); P = fa(G["P_LYAP"])
    dirs = []
    for _ in range(n):
        e = rng.standard_normal(4); e[0] = 0; e[2] *= 0.3; e[3] *= 3; e[1] *= 0.3
        dirs.append(e / np.sqrt(ley.ley_lyap(P, fa(e))))
    lo, hi = 500.0, 40000.0
    for _ in range(10):
        c = np.sqrt(lo * hi)
        if all(recupera(np.sqrt(c) * d) for d in dirs):
            lo = c
        else:
            hi = c
    return lo


def swingup(eObj_loops=0.0, vueltas=0, captura="nueva", pl=REAL, th0=np.pi - 0.002, tmax=25):
    """Estado SUBIR del firmware (y looping): energía, luego captura y 3 s de balance.
    captura "antes": |θ| < 20° y xr = 0 de golpe; "nueva": además V < C_CAP y xr = x con feedforward al centro."""
    s = Sim(th0=th0, pl=pl); P = fa(G["P_LYAP"]); est = "SUBIR"; tc = None; cont = 0; ult = th0
    xr = 0.0; tff = 0; xA = 0.0; log = []
    eObj = eObj_loops if vueltas else 0.0
    for k in range(int(tmax / TS)):
        t = k * TS
        x, th, w, thf = s.medir()
        if est == "SUBIR":
            if vueltas and abs(thf) < 0.5 and np.sign(thf) != np.sign(ult) and abs(w) > 1:
                cont += 1
                if cont >= vueltas: eObj = 0.0
            ult = thf
            V = ley.ley_lyap(P, fa([0, s.v, thf, w]))
            listo = abs(thf) < G["SU_ANG"] and (captura == "antes" or V < G["C_CAP"])
            if eObj == 0 and listo and abs(x) < G["SU_CAP"]:
                est, tc, xA, tff = "BAL", t, x, k
                s.iX = F(0)
            elif abs(x) > 0.14:
                return dict(ok=False, motivo="riel", log=np.array(log))
            else:
                a = ley.ley_energia_ctl(thf, w, x, s.v, eObj, AL, G["SU_E0"], G["SU_KE"], G["SU_AMAX"],
                                        G["SU_KX"], G["SU_KV"], G["SU_WMIN"], ctypes.byref(s.sg))
                a = float(np.clip(a, -10, 10))
        if est == "BAL":
            if abs(s.s[0]) > 0.52 or abs(s.x) > p.x_lim:
                return dict(ok=False, motivo="cae", log=np.array(log), tc=tc)
            r = Ref(); u = (k - tff) * TS / 1.5
            if captura == "nueva":
                ley.ley_ff(F(u), F(1.5), F(xA), F(-xA), F(AL), F(BE), ctypes.byref(r))
            a = s.balance(x, thf, w, r, integrar=u >= 1 or captura == "antes")
            if t - tc > 3:
                Lg = np.array(log); j = int(tc / TS)
                return dict(ok=True, tc=tc, log=Lg, thmax=np.degrees(np.abs(Lg[j:, 3]).max()), xmax=np.abs(Lg[:, 1]).max(),
                            amax=np.abs(Lg[j:j + 100, 5]).max(), vueltas=cont)
        log.append([t, s.x, s.v, ley.ley_envolver(F(s.s[0])), s.s[1], a, 0, 0])
        s.aplicar(a)
    return dict(ok=False, motivo="tiempo", log=np.array(log))


def rescate(w0, pl=REAL, tmax=15, g=0.0):
    """Estado BALANCE con rescate (main.cpp): golpe w0; si V > C_CAP RESC_N ciclos o |θ| > 30°, pasa a SUBIR con
    RESC_E0/RESC_KX/RESC_KV y solo atrapa con V(x, v, θ, ω) < C_CAP. Éxito: 4 s balanceando tras la última captura.
    g: en vez del golpe instantáneo, el golpe programado del firmware (comando g): pulso de GOLPE_A por Δω/(β·GOLPE_A)."""
    gN = round(abs(g) / (BE * G["GOLPE_A"]) / TS); gA = -np.copysign(G["GOLPE_A"], g)
    s = Sim(w0=w0, pl=pl); P = fa(G["P_LYAP"]); est = "BAL"; malo = 0; xA = 0.0; tff = 0; xm = 0.0; n = 0; tcap = -9.0
    for k in range(int(tmax / TS)):
        t = k * TS; x, th, w, thf = s.medir(); a = 0.0
        if est == "BAL":
            r = Ref(); u = (k - tff) * TS / G["FF_T_CAPTURA"]
            ley.ley_ff(F(u), F(G["FF_T_CAPTURA"]), F(xA), F(-xA), F(AL), F(BE), ctypes.byref(r))
            e = [float(np.clip(x - r.xr, -G["EX_MAX"], G["EX_MAX"])), s.v - r.vr, thf - r.thr, w - r.wr]
            if malo >= G["RESC_N"] or abs(thf) > G["ANG_CAIDA"]:
                if abs(x) >= G["SU_XMAX"]: return dict(ok=False, motivo="riel", n=n, xmax=xm)
                est = "SUBIR"; n += 1; s.sg = F(1 if w * np.cos(thf) >= 0 else -1)
            else:
                malo = malo + 1 if ley.ley_lyap(P, fa(e)) > G["RESC_FV"] * G["C_CAP"] and t - tcap > G["RESC_GRACIA"] and k >= gN else 0
                a = s.balance(x, thf, w, r, integrar=u >= 1)
                if k < gN: a = gA
                if t - max(tcap, 0) > 4: return dict(ok=True, n=n, xmax=xm, tcap=max(tcap, 0))
        if est == "SUBIR":
            if abs(thf) < G["SU_ANG"] and ley.ley_lyap(P, fa([x, s.v, thf, w])) < G["RESC_FCAP"] * G["C_CAP"] and abs(x) < G["SU_CAP"]:
                est = "BAL"; tcap = t; xA = x; tff = k; s.iX = F(0); malo = 0
            else:
                a = float(np.clip(ley.ley_energia_ctl(thf, w, x, s.v, 0, AL, G["RESC_E0"], G["SU_KE"], G["SU_AMAX"],
                                                      G["RESC_KX"], G["RESC_KV"], G["SU_WMIN"], ctypes.byref(s.sg)), -G["A_MAX"], G["A_MAX"]))
        xm = max(xm, abs(s.x))
        if abs(s.x) > G["SU_XMAX"]: return dict(ok=False, motivo="riel", n=n, xmax=xm)
        s.aplicar(a)
    return dict(ok=False, motivo="tiempo", n=n, xmax=xm)


def bajar():
    """De arriba a colgando quieto (estado BAJAR): empujoncito, cae, y a = kd·ω·cos θ le quita la energía."""
    s = Sim(th0=0.02)
    def fn(k, x, th, w, thf):
        if k < 10: return 1.0   # empujoncito para que deje la cima
        return float(np.clip(ley.ley_bajar(thf, w, x, s.v, G["BJ_KD"], G["BJ_KX"], G["BJ_KV"]), -G["SU_AMAX"], G["SU_AMAX"]))
    log = correr(s, int(6 / TS), fn)
    quieto = np.flatnonzero((np.abs(np.abs(log[:, 3]) - np.pi) < 0.05) & (np.abs(log[:, 4]) < 0.2))
    return log, (log[quieto[0], 0] if len(quieto) else None)


def bode_medido(freqs, amp=None, pl=REAL, observador=True, fca=None):
    """Inyección senoidal a la entrada de la planta y correlación (bode_acum), igual que el comando n."""
    out = []; amp = amp or G["BODE_AMP"]
    for f in freqs:
        s = Sim(pl=pl, observador=observador); b = Bode(); ley.bode_iniciar(ctypes.byref(b), F(f))
        if fca is not None: s.fca = fca
        nper = max(3, round(2.0 * f)); n0 = int(1.0 / TS); n1 = int(round(nper / f / TS))
        for k in range(n0 + n1):
            x, th, w, thf = s.medir()
            uc = s.balance(x, thf, w, amax=50)
            r = amp * np.sin(2 * np.pi * f * k * TS)
            if k >= n0:
                ley.bode_acum(ctypes.byref(b), F((k - n0) * TS), F(uc), F(uc + r))
            s.aplicar(uc + r)
        m, ph = F(), F(); ley.bode_resultado(ctypes.byref(b), ctypes.byref(m), ctypes.byref(ph))
        out.append((f, m.value, ph.value))
    return np.array(out)


def bode_teorico(freqs):
    A = np.array([[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, AL, -GA]]); B = np.array([0, 1, 0, -BE])
    K = np.array(G_K)
    return np.array([K @ np.linalg.solve(2j * np.pi * f * np.eye(4) - A, B) for f in freqs])


def margen(fr, mag, fase):
    i = np.flatnonzero(np.diff(np.sign(mag - 1)))
    if not len(i): return None
    j = i[-1]; t = (1 - mag[j]) / (mag[j + 1] - mag[j])
    fc = fr[j] + t * (fr[j + 1] - fr[j]); ph = fase[j] + t * (fase[j + 1] - fase[j])
    pm = 180 - abs(ph)
    return fc, pm, np.radians(pm) / (2 * np.pi * fc) * 1e3


def baile(th_amp=np.radians(8), f=1.2, dur=10):
    s = Sim(); Om = 2 * np.pi * f; A = th_amp * AL / (BE * Om * Om)
    def fn(k, x, th, w, thf):
        t = k * TS; env = min(1.0, t / 2.5, max(0.0, (dur - t) / 2.5)); env = env * env * (3 - 2 * env)
        y = [A * env * np.sin(Om * t), A * env * Om * np.cos(Om * t), -A * env * Om ** 2 * np.sin(Om * t),
             -A * env * Om ** 3 * np.cos(Om * t), A * env * Om ** 4 * np.sin(Om * t)]
        r = Ref(); ley.ley_plana(fa(y), AL, BE, ctypes.byref(r))
        return s.balance(x, thf, w, r, integrar=False)
    return correr(s, int(dur / TS), fn), A


def planear(xr, obj, tmin):
    """Lo mismo que planear() en main.cpp: alarga T si el feedforward pide más de AFF_MAX o si xr se acerca a XREF_MAX."""
    lim = G["XR_LIM"]; T = ley.ley_ff_tiempo(F(obj - xr), F(AL), F(tmin), F(min(G["AFF_MAX"], 0.8 * G["A_V1"])))
    vp = ley.ley_ff_vpico(F(obj - xr), F(T), F(AL))
    if vp > G["VFF_MAX"]: T *= vp / G["VFF_MAX"]
    m = max(abs(xr), abs(obj)); ex = ley.ley_ff_exceso(F(obj - xr), F(T), F(AL))
    if m + ex > lim > m:
        T = min(4, T * np.sqrt(ex / (lim - m))); ex = ley.ley_ff_exceso(F(obj - xr), F(T), F(AL))
    if abs(obj) + ex > lim: obj = np.copysign(max(lim - ex, 0), obj)
    return obj, T


def freno(d=0.08, x0=0.0):
    d, T = planear(x0, d, G["FF_T_RAPIDO"]); d -= x0
    s = Sim(x0=x0); n = int((T + 1.5) / TS)
    def fn(k, x, th, w, thf):
        r = Ref(); ley.ley_ff(F(min(1, k * TS / T)), F(T), F(x0), F(d), F(AL), F(BE), ctypes.byref(r))
        return s.balance(x, thf, w, r, integrar=k * TS > T)
    return correr(s, n, fn), T


def paro_sin_control(v0=0.4, t_paro=0.06):
    """Si control() se detiene: antes el carro seguía a v0; ahora la interrupción de pasos frena a A_MAX tras 10 ms."""
    antes = v0 * t_paro
    t_det = 0.010; ahora = v0 * t_det + v0 ** 2 / (2 * p.a_max)
    return antes, ahora


def principal(graficar=True):
    ok = True
    print(f"Ganancias: K={G_K}  L={G['L_OBS']}  c={G['C_CAP']:.0f}")
    # 1. validación de K
    assert ley.ley_k_valido(fa(G_K), AL, BE) == 1, "K de fábrica no pasa la validación"
    assert ley.ley_k_valido(fa([43, 22, 62, 6.6]), AL, BE) == 0, "K con signo invertido debió rechazarse"
    print("Validación de K: la de fábrica pasa, la de signo invertido se rechaza")

    r = prueba_observador()
    for k, txt in (("antes", "derivada, FC_A 1.5 con signo"), ("fricción", f"derivada, FC_A {G['FC_A']:g} con tanh"), ("observador", f"observador, FC_A {G['FC_A']:g} con tanh")):
        q = r[k]; print(f"Balance {txt:31}: θ_rms={q['th_rms']:.2f}°  a_rms={q['a_rms']:.2f} m/s²  x_rms={q['x_rms']:.1f} mm  error ω={q['w_err']:.3f} rad/s")
    ok &= r["fricción"]["a_rms"] < r["antes"]["a_rms"] and r["fricción"]["th_rms"] < r["antes"]["th_rms"] and r["observador"]["w_err"] < r["fricción"]["w_err"]   # mismo FC_A: solo cambia el estimador de ω
    sin = {**REAL, "c": 0.0}
    for nom, o in (("derivada", False), ("observador", True)):
        s_ = Sim(th0=0.03, observador=o, pl=sin, ruido=2.0); s_.fca = 0.0
        q = correr(s_, int(8 / TS), lambda k, x, th, w, thf: s_.balance(x, thf, w))[int(3 / TS):]
        print(f"Sin fricción, ruido de par, {nom:10}: a_rms={q[:, 5].std():.2f} m/s²  error ω={np.sqrt(np.mean((q[:, 6] - q[:, 4]) ** 2)):.3f} rad/s")

    gol = max(w0 for w0 in np.arange(0.5, 6, 0.25) if prueba_golpe(w0)[1])
    print(f"Golpe más fuerte que aguanta: Δω = {gol:.2f} rad/s")
    W = [3.5, 4, 5, 6, 8, 10, -4, -7]
    for nom, pl in [("nominal", REAL), ("fricción ×1.5", {**REAL, "c": REAL["c"] * 1.5}), ("fricción ×0.7", {**REAL, "c": REAL["c"] * 0.7}),
                    ("α −5 %", {**REAL, "al": REAL["al"] * 0.95}), ("α +5 %", {**REAL, "al": REAL["al"] * 1.05})]:
        rs = [rescate(w0, pl) for w0 in W]
        print(f"Rescate {nom:14}: lo vuelve a atrapar en {sum(r['ok'] for r in rs)}/{len(W)} golpes de 3.5 a 10 rad/s "
              f"(|x| máx {1e3 * max(r['xmax'] for r in rs if r['ok']):.0f} mm); los demás terminan en LISTO como antes")
        if nom == "nominal": ok &= all(r["ok"] for r in rs)
    rg = [rescate(0, g=g) for g in (4.5, -4.5)]
    print(f"Golpe programado g4.5 (el botón «Golpe fuerte»): rescate {'lo atrapa en %.2f s' % rg[0]['tcap'] if rg[0]['ok'] else 'falla'}, |x| máx {1e3 * rg[0]['xmax']:.0f} mm")
    ok &= all(r["ok"] for r in rg)

    c = frontera_captura()
    print(f"Región de captura: en 40 direcciones al azar, todo estado con V ≤ {c:.0f} se recupera; "
          f"las 4 capturas reales dieron V = 1700–4100; la guarda C_CAP = {G['C_CAP']:.0f} solo rechaza lo claramente perdido")

    filas = []
    for nom, pl in [("nominal", REAL), ("fricción ×1.5", {**REAL, "c": REAL["c"] * 1.5}), ("fricción ×0.7", {**REAL, "c": REAL["c"] * 0.7}),
                    ("α −5 %", {**REAL, "al": REAL["al"] * 0.95}), ("α +5 %", {**REAL, "al": REAL["al"] * 1.05})]:
        for cap in ("antes", "nueva"):
            su = swingup(captura=cap, pl=pl)
            filas.append((nom, cap, su))
            print(f"Swing-up {nom:14} captura {cap:5}: "
                  + (f"atrapa en {su['tc']:.2f} s, θ máx {su['thmax']:.1f}°, a máx al atrapar {su['amax']:.1f} m/s², |x| máx {1e3 * su['xmax']:.0f} mm"
                     if su["ok"] else f"falla ({su['motivo']})"))
    ok &= all(su["ok"] for _, cap, su in filas if cap == "nueva")

    for nom, o in (("derivada", False), ("observador", True)):   # las rutinas de movimiento grande, con cada estimador
        Sim.__init__.__defaults__ = (0.0, 0.0, 0.0, o, True, REAL, 0.0, 1)
        l_, (b_, t_) = swingup(eObj_loops=0.6 * AL, vueltas=2), bajar()
        print(f"Con ω por {nom:10}: looping {'atrapa' if l_['ok'] else 'falla (' + l_['motivo'] + ')'}, bajar {'quieto en %.1f s' % t_ if t_ else 'no se aquieta'}")
    Sim.__init__.__defaults__ = (0.0, 0.0, 0.0, True, True, REAL, 0.0, 1)
    lp = swingup(eObj_loops=0.6 * AL, vueltas=2)
    print("Looping 2 vueltas: " + (f"atrapa en {lp['tc']:.2f} s, |x| máx {1e3 * lp['xmax']:.0f} mm" if lp["ok"] else f"falla ({lp['motivo']})"))
    lb, tq = bajar(); print(f"Bajar: queda colgando quieto en {tq:.2f} s, |x| máx {1e3 * np.abs(lb[:, 1]).max():.0f} mm" if tq else "Bajar: no se aquietó")
    ok &= tq is not None and np.abs(lb[:, 1]).max() < 0.14

    fr = np.array([1, 1.5, 2, 3, 4, 5, 6, 8, 10, 14])
    lineal = {**REAL, "c": 0.0}
    bm = bode_medido(fr, pl=lineal, fca=0.0); bd = bode_medido(fr, pl=lineal, fca=0.0, observador=False)
    bf = bode_medido(fr); Lt = bode_teorico(fr)
    mt = margen(fr, np.abs(Lt), np.degrees(np.angle(Lt)))
    print(f"Lazo teórico K·(sI−A)⁻¹B          : cruce {mt[0]:.2f} Hz, margen de fase {mt[1]:.1f}°, margen de retardo {mt[2]:.1f} ms")
    for nom, b_ in (("medido, observador (sin fricción)", bm), ("medido, derivada  (sin fricción)", bd), ("medido, observador, con fricción ", bf)):
        m_ = margen(fr, b_[:, 1], b_[:, 2])
        print(f"Lazo {nom}: cruce {m_[0]:.2f} Hz, margen de fase {m_[1]:.1f}°, margen de retardo {m_[2]:.1f} ms")
    mo, md = margen(fr, bm[:, 1], bm[:, 2]), margen(fr, bd[:, 1], bd[:, 2])
    ok &= mo[1] > md[1] + 10 and abs(mo[1] - mt[1]) < 10

    d, Tg = planear(0.0, min(0.15, G["XREF_MAX"]), G["FF_T"]); d2, Tr = planear(-0.1, 0.1, G["FF_T_RAPIDO"])
    print(f"Gobernador: pedir 15 cm queda en {1e3 * d:.0f} mm en {Tg:.2f} s (comando r: tope ±{1e3 * G['XREF_MAX']:.0f} mm menos el sobrepaso); "
          f"un traslado rápido de −10 a {1e3 * d2:.0f} mm se alarga de {G['FF_T_RAPIDO']} a {Tr:.2f} s")
    lbai, Ab = baile(); print(f"Baile: θ ±{np.degrees(np.abs(lbai[int(4 / TS):int(7 / TS), 3]).max()):.1f}°, x ±{1e3 * np.abs(lbai[:, 1]).max():.0f} mm, a máx {np.abs(lbai[:, 5]).max():.1f} m/s²")
    lfr, Tf = freno(); print(f"Freno en seco: 8 cm en {Tf:.2f} s, |x| máx {1e3 * np.abs(lfr[:, 1]).max():.0f} mm, θ residual {np.degrees(np.abs(lfr[-int(0.5 / TS):, 3]).max()):.2f}°, a máx {np.abs(lfr[:, 5]).max():.1f} m/s²")
    ok &= np.abs(lfr[:, 1]).max() < p.x_lim - 0.01
    l2, T2 = freno(0.1, -0.1); vm = np.abs(l2[:, 2]).max()
    print(f"Traslado rápido −10 → +10 cm: {T2:.2f} s, v máx {vm:.2f} m/s (tope {p.v_max}), |x| máx {1e3 * np.abs(l2[:, 1]).max():.0f} mm")
    ok &= vm < p.v_max - 0.05 and np.abs(l2[:, 1]).max() < p.x_lim - 0.01
    pa, pn = paro_sin_control(); print(f"Control detenido 60 ms a 0.4 m/s: antes recorría {1e3 * pa:.0f} mm sin freno, ahora frena en {1e3 * pn:.0f} mm")

    if graficar:
        figuras(r, filas, lp, lb, fr, bm, bd, Lt, lbai, lfr, Tf)
    print("TODAS LAS PRUEBAS PASAN" if ok else "ALGUNA PRUEBA FALLÓ")
    return ok


def figuras(r, filas, lp, lb, fr, bm, bd, Lt, lbai, lfr, Tf):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9})
    FIG.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(3, 1, sharex=True, figsize=(7, 5.2))
    for k, c in (("antes", "0.6"), ("observador", "C0")):
        L = r[k]["log"]; t = L[:, 0]
        ax[0].plot(t, L[:, 6], c=c, lw=0.8, label=f"ω estimada ({k})")
        ax[1].plot(t, np.degrees(L[:, 3]), c=c, lw=0.8)
        ax[2].plot(t, L[:, 5], c=c, lw=0.6, label=f"{k}: a_rms {r[k]['a_rms']:.2f} m/s²")
    ax[0].plot(r["observador"]["log"][:, 0], r["observador"]["log"][:, 4], "k--", lw=0.7, label="ω real")
    ax[0].set_ylabel("ω [rad/s]"); ax[1].set_ylabel("θ [°]"); ax[2].set_ylabel("a [m/s²]"); ax[2].set_xlabel("t [s]")
    ax[0].legend(fontsize=7, ncol=3); ax[2].legend(fontsize=7)
    for a in ax: a.grid(alpha=.3)
    ax[0].set_xlim(4, 6)
    fig.tight_layout(); fig.savefig(FIG / "sil_observador.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(2, 1, sharex=True, figsize=(7, 4.5))
    f2 = np.logspace(-0.3, 1.3, 200); L2 = bode_teorico(f2)
    ax[0].loglog(f2, np.abs(L2), "k", lw=1, label="teórico K(sI−A)⁻¹B")
    ax[0].loglog(bm[:, 0], bm[:, 1], "o", c="C0", label="medido, ω del observador"); ax[0].loglog(bd[:, 0], bd[:, 1], "s", c="C3", mfc="none", label="medido, ω por derivada")
    ax[0].axhline(1, c="0.5", lw=0.6); ax[0].set_ylabel("|L|"); ax[0].legend(fontsize=7)
    ax[1].semilogx(f2, np.degrees(np.angle(L2)), "k", lw=1); ax[1].semilogx(bm[:, 0], bm[:, 2], "o", c="C0"); ax[1].semilogx(bd[:, 0], bd[:, 2], "s", c="C3", mfc="none")
    ax[1].set_ylabel("∠L [°]"); ax[1].set_xlabel("f [Hz]")
    for a in ax: a.grid(alpha=.3, which="both")
    fig.tight_layout(); fig.savefig(FIG / "sil_bode.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(2, 2, figsize=(8, 5))
    su = next(s for n, c, s in filas if n == "nominal" and c == "nueva")
    for a_, L, tit in ((ax[0, 0], su["log"], "Swing-up y captura sin salto"), (ax[0, 1], lp["log"], "Looping: 2 vueltas y captura")):
        a_.plot(L[:, 0], np.degrees(L[:, 3]), lw=0.8); a2 = a_.twinx(); a2.plot(L[:, 0], 1e3 * L[:, 1], c="C1", lw=0.8)
        a_.set_title(tit, fontsize=9); a_.set_ylabel("θ [°]"); a2.set_ylabel("x [mm]", color="C1"); a_.set_xlabel("t [s]")
    ax[1, 0].plot(lbai[:, 0], np.degrees(lbai[:, 3]), lw=0.8, label="θ [°]"); ax[1, 0].plot(lbai[:, 0], 1e3 * lbai[:, 1] / 5, lw=0.8, label="x/5 [mm]")
    ax[1, 0].set_title("Baile: θ ±8° a 1.2 Hz", fontsize=9); ax[1, 0].legend(fontsize=7); ax[1, 0].set_xlabel("t [s]")
    ax[1, 1].plot(lfr[:, 0], 1e3 * lfr[:, 1], lw=0.8, label="x [mm]"); ax[1, 1].plot(lfr[:, 0], 10 * np.degrees(lfr[:, 3]), lw=0.8, label="10·θ [°]")
    ax[1, 1].axvline(Tf, c="0.5", lw=0.6); ax[1, 1].set_title(f"Traslado rápido: 8 cm en {Tf:.2f} s", fontsize=9); ax[1, 1].legend(fontsize=7); ax[1, 1].set_xlabel("t [s]")
    for a in ax.flat: a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(FIG / "sil_rutinas.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    sys.exit(0 if principal(graficar="--check" not in sys.argv) else 1)
