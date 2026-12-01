"""Modelo de dinámica del péndulo aprendido de los logs: física identificada + red neuronal sobre el residuo.

    python modelo_ml.py                  # usa data/*.csv, data/*.log y data/*.txt
    python modelo_ml.py mi_log.txt ...   # o los archivos que le pases

Lee los CSV de data/ y también logs crudos del monitor serie (pio device monitor -f log2file, o copiar y
pegar la terminal a un .txt): líneas "s,..." del swing-up y telemetría de 9 columnas (t1).

Modelo (θ = 0 arriba, a = aceleración real del carro = dv/dt):
    física:  θ̈ = α·sin θ − β·cos θ·a − γ·θ̇ − c·sign(θ̇)
    ML:      θ̈ = física + red(sin θ, cos θ, θ̇, a)      (la red solo aprende lo que la física no explica)
Validación dejando un archivo fuera a la vez: R² de θ̈ en un paso y error de θ simulando 0.5 s en lazo abierto
con la a medida. Escribe modelo_ml.md (reporte) y modelo_ml.npz (parámetros y pesos de la red).
"""
import sys
from pathlib import Path
import numpy as np
from sklearn.neural_network import MLPRegressor

AQUI = Path(__file__).resolve().parent
DATA = AQUI.parent / "data"
HOR = 0.2   # s, horizonte (el péndulo es inestable: a 0.5 s el error crece ~100x) de la simulación en lazo abierto


def leer(f):
    """Devuelve tramos [(t s, v, θ rad, nombre)] de un CSV de data/ o de un log crudo."""
    txt = f.read_text(errors="ignore").splitlines()
    sub, tel, grados = [], [], "theta_deg" in (txt[0] if txt else "")   # "s," y telemetría van por separado: se intercalan
    for l in txt:
        p = l.strip().split(",")
        try:
            if p[0] == "s" and len(p) == 8:
                t, x, v, th = map(float, p[1:5]); sub.append((t, v, np.deg2rad(th), 5))
            elif len(p) >= 9:
                c = list(map(float, p)); tel.append((c[0], c[2], c[3], c[7]))
            elif len(p) in (7, 8):
                c = list(map(float, p)); tel.append((c[0], c[2], np.deg2rad(c[3]) if grados else c[3], 5 if grados else c[7]))
        except ValueError:
            continue
    if sub:   # con t1 encendido el swing-up sale dos veces (líneas "s," y telemetría): no duplicar datos en la validación
        tel = [r for r in tel if r[3] != 5]
    tramos = []
    for filas in (sub, tel):
        ini = 0
        for i in range(1, len(filas) + 1):   # corta en huecos de tiempo o fuera de BALANCE/SUBIR
            if i == len(filas) or not 0 < filas[i][0] - filas[i - 1][0] <= 100 or filas[i][3] != filas[i - 1][3]:
                d = np.array(filas[ini:i])
                if len(d) > 40 and d[0, 3] in (3, 5):
                    tramos.append((d[:, 0] / 1000, d[:, 1], d[:, 2], f"{f.name}#{len(tramos)}"))
                ini = i
    return tramos


def regresores(t, v, th):
    thu = np.unwrap(th)
    w = np.gradient(thu, t); dw = np.gradient(w, t); a = np.gradient(v, t)
    s = slice(2, -2)
    return thu[s], w[s], a[s], dw[s], t[s]


def fisica_X(th, w, a):
    return np.c_[np.sin(th), -np.cos(th) * a, -w, -np.sign(w)]


def feats(th, w, a):
    return np.c_[np.sin(th), np.cos(th), w / 20, a / 5]


def ajustar(tr):
    X = np.vstack([fisica_X(*r[:3]) for r in tr]); y = np.hstack([r[3] for r in tr])
    p, *_ = np.linalg.lstsq(X, y, rcond=None)
    F = np.vstack([feats(*r[:3]) for r in tr]); res = y - X @ p
    red = MLPRegressor(hidden_layer_sizes=(32, 32), activation="tanh", alpha=1e-3, max_iter=3000, early_stopping=True, random_state=0)
    red.fit(F, res / 50)
    return p, red


def dw_modelo(p, red, th, w, a):
    f = fisica_X(np.atleast_1d(th), np.atleast_1d(w), np.atleast_1d(a)) @ p
    return f if red is None else f + 50 * red.predict(feats(np.atleast_1d(th), np.atleast_1d(w), np.atleast_1d(a)))


def rollout(p, red, r):
    """Error RMS de θ (grados) al simular HOR s desde cada punto, con la a medida."""
    th, w, a, _, t = r
    dt = np.median(np.diff(t)); n = int(round(HOR / dt)); errs = []
    for i0 in range(0, len(t) - n, max(1, n // 2)):
        x, ww = th[i0], w[i0]
        for k in range(n):
            sub = 4; h = (t[i0 + k + 1] - t[i0 + k]) / sub
            for _ in range(sub):
                ww += h * dw_modelo(p, red, x, ww, a[i0 + k])[0]; x += h * ww
        errs.append(x - th[i0 + n])
    return np.rad2deg(np.sqrt(np.mean(np.square(errs)))) if errs else np.nan


def r2(y, yh):
    return 1 - np.var(y - yh) / np.var(y)


archivos = [Path(a) for a in sys.argv[1:]] or sorted([*DATA.glob("*.csv"), *DATA.glob("*.log"), *DATA.glob("*.txt")])
tramos = [(regresores(t, v, th), nom) for f in archivos for (t, v, th, nom) in leer(f)]
if len(tramos) < 2:
    sys.exit("Hacen falta al menos 2 tramos de BALANCE o SUBIR para validar.")

filas = []
for i, (r, nom) in enumerate(tramos):
    p, red = ajustar([x for j, (x, _) in enumerate(tramos) if j != i])
    th, w, a, dw, t = r
    filas.append((nom, len(t), r2(dw, dw_modelo(p, None, th, w, a)), r2(dw, dw_modelo(p, red, th, w, a)),
                  rollout(p, None, r), rollout(p, red, r)))
p, red = ajustar([x for x, _ in tramos])
np.savez(AQUI / "modelo_ml.npz", fisica=p, W=np.array(red.coefs_, dtype=object), b=np.array(red.intercepts_, dtype=object))

F = np.array([f[2:] for f in filas], dtype=float)
med = np.nanmedian(F, axis=0)
mejora = 100 * (1 - med[3] / med[2])
md = [
    "# Modelo de dinámica del péndulo (física + red neuronal)", "",
    "Generado por `python/modelo_ml.py`. θ̈ = α·sin θ − β·cos θ·a − γ·θ̇ − c·sign(θ̇) + red(sin θ, cos θ, θ̇, a).", "",
    "## Parámetros físicos (todos los datos)", "",
    "| α [1/s²] | β [1/m] | γ [1/s] | c [rad/s²] | l = g/α [mm] |", "|---|---|---|---|---|",
    f"| {p[0]:.2f} | {p[1]:.3f} | {p[2]:.3f} | {p[3]:.3f} | {9810 / p[0]:.1f} |", "",
    f"En el firmware: `ALPHA_P` {84.46}, `BETA_P` {8.61}.", "",
    "## Validación dejando cada tramo fuera", "",
    f"R² de θ̈ en un paso y error RMS de θ simulando {HOR} s en lazo abierto con la a medida.", "",
    "| Tramo | Muestras | R² física | R² física+red | θ err física [°] | θ err física+red [°] |", "|---|---|---|---|---|---|",
    *[f"| {n} | {m} | {a:.3f} | {b:.3f} | {c:.2f} | {d:.2f} |" for n, m, a, b, c, d in filas],
    f"| **mediana** | | **{med[0]:.3f}** | **{med[1]:.3f}** | **{med[2]:.2f}** | **{med[3]:.2f}** |", "",
    "## Conclusión", "",
    (f"La red reduce el error de simulación {mejora:.0f} %: hay dinámica que la física no captura y vale la pena "
     "usar el modelo con red en el simulador." if mejora > 10 else
     f"La red cambia el error {mejora:+.0f} % (negativo = peor): la física identificada ya explica los datos; "
     "con más datos variados (golpes, onda cuadrada, swing-ups) puede cambiar."), "",
    f"Archivos: {', '.join(f.name for f in archivos)}. Tramos: {len(tramos)}.", "",
]
(AQUI / "modelo_ml.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
