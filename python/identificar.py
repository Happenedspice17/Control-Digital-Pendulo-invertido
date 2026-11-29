"""Identificación de α, β, γ y la fricción seca con los logs del swing-up (data/swingup_*.csv).

    python identificar.py

Modelo (θ = 0 arriba, a = aceleración real del carro):
    θ̈ = α·sin θ − β·cos θ·a − γ·θ̇ − c·sign(θ̇)
con α = g·β (péndulo rígido). Mínimos cuadrados con θ̇ y θ̈ derivados de θ (sin el retardo del filtro
del firmware) y a derivada de v. Se reporta cada corrida por separado y las tres juntas, con error
estándar e IC 95 %. Las muestras consecutivas están correlacionadas, así que el IC de la regresión
es optimista: la dispersión entre corridas es la medida de error más honesta.
"""
from pathlib import Path
import numpy as np
from scipy import stats

G = 9.81
DATA = Path(__file__).resolve().parent.parent / "data"


def regresores(f):
    d = np.loadtxt(f, delimiter=",", skiprows=1)
    t, v, th = d[:, 0] / 1000, d[:, 2], np.deg2rad(d[:, 3])
    thu = np.unwrap(th)
    w = np.gradient(thu, t); acc = np.gradient(w, t); a = np.gradient(v, t)
    s = slice(1, -1)
    X = np.c_[G * np.sin(th) - np.cos(th) * a, -w, -np.sign(w)][s]
    return X, acc[s]


def ajustar(X, y):
    c, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ c
    n, k = X.shape
    s2 = r @ r / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return c, se, 1 - r.var() / y.var(), n


archivos = sorted(DATA.glob("swingup_*.csv"))
todos = [regresores(f) for f in archivos]
fila = "{:<14} {:>4}  β={:6.3f}±{:.3f}  α={:6.2f}±{:.2f}  γ={:6.3f}±{:.3f}  c={:6.3f}±{:.3f}  R²={:.4f}"
print("IC 95 % (t de Student). α = g·β; γ en 1/s; c (fricción seca) en rad/s²")
est = []
for f, (X, y) in zip(archivos, todos):
    c, se, r2, n = ajustar(X, y)
    h = stats.t.ppf(0.975, n - 3) * se
    est.append(c)
    print(fila.format(f.stem, n, c[0], h[0], G * c[0], G * h[0], c[1], h[1], c[2], h[2], r2))
X = np.vstack([x for x, _ in todos]); y = np.hstack([y for _, y in todos])
c, se, r2, n = ajustar(X, y)
h = stats.t.ppf(0.975, n - 3) * se
print(fila.format("juntas", n, c[0], h[0], G * c[0], G * h[0], c[1], h[1], c[2], h[2], r2))

E = np.array(est)
m, sd = E.mean(0), E.std(0, ddof=1)
hc = stats.t.ppf(0.975, len(E) - 1) * sd / np.sqrt(len(E))
print(f"\nEntre corridas (media ± IC 95 %, n = {len(E)}):")
print(f"  β = {m[0]:.3f} ± {hc[0]:.3f}   α = {G * m[0]:.2f} ± {G * hc[0]:.2f}   "
      f"γ = {m[1]:.3f} ± {hc[1]:.3f}   c = {m[2]:.3f} ± {hc[2]:.3f}")
print(f"  Longitud equivalente l = g/α = {1000 / m[0]:.1f} mm")
