"""Renders PNG sin GPU: teselado de CadQuery + rasterizador z-buffer en numpy (ortografico, sombreado plano).
Uso: python cad/render.py [xc] [theta]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assembly as A
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "img")


def malla(shape, tol=0.25):
    v, t = shape.tessellate(tol, 0.3)
    return np.array([[p.x, p.y, p.z] for p in v], float), np.array(t, int)


def base(az, el):
    d = np.array([np.cos(np.radians(el)) * np.cos(np.radians(az)), np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el))])
    f = -d
    r = np.cross(f, [0, 0, 1])
    if np.linalg.norm(r) < 1e-6:
        r = np.array([1.0, 0, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return d, r, u


def render(meshes, colores, az, el, centro, mitad, fname, W=1500, H=1000, ss=2):
    d, r, u = base(az, el)
    W2, H2 = W * ss, H * ss
    esc = H2 / (2 * mitad)
    zb = np.full((H2, W2), -1e18)
    img = np.ones((H2, W2, 3)) * np.array([0.93, 0.94, 0.96])
    idb = np.full((H2, W2), -1, int)
    nb = np.zeros((H2, W2), int)
    L = np.array([0.35, 0.55, 0.75]); L /= np.linalg.norm(L)
    c = np.array(centro, float)
    for pid, (nombre, (V, T)) in enumerate(meshes.items()):
        col = np.array(colores[nombre])
        P = V - c
        sx = P @ r * esc + W2 / 2
        sy = -(P @ u) * esc + H2 / 2
        sz = P @ d
        for tri in T:
            a, b, cc = tri
            x = sx[[a, b, cc]]; y = sy[[a, b, cc]]; z = sz[[a, b, cc]]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W2 - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H2 - 1))
            if x1 < x0 or y1 < y0:
                continue
            n = np.cross(V[b] - V[a], V[cc] - V[a])
            ln = np.linalg.norm(n)
            if ln < 1e-12:
                continue
            n /= ln
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            w2 = 1 - w0 - w1
            m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not m.any():
                continue
            zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            ok = m & (zz > sub)
            if not ok.any():
                continue
            sub[ok] = zz[ok]
            lam = 0.40 + 0.60 * abs(n @ L)
            img[y0:y1 + 1, x0:x1 + 1][ok] = np.clip(col * lam, 0, 1)
            idb[y0:y1 + 1, x0:x1 + 1][ok] = pid
            nb[y0:y1 + 1, x0:x1 + 1][ok] = int(abs(n[0]) * 7 + abs(n[1]) * 77 + abs(n[2]) * 777 + (n[0] > 0) + 2 * (n[1] > 0) + 4 * (n[2] > 0) + 1000 * pid) % 100003
    # bordes: cambio de pieza, de normal o salto de profundidad
    e = np.zeros((H2, W2), bool)
    for ax in (0, 1):
        e[:-1 if ax == 0 else None, :-1 if ax == 1 else None] |= (np.diff(idb, axis=ax) != 0) | (np.diff(nb, axis=ax) != 0)
    img[e] *= 0.35
    from PIL import Image
    im = Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    im.save(fname)
    print("  ->", fname)


def main():
    xc = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
    th = float(sys.argv[2]) if len(sys.argv) > 2 else 25.0
    os.makedirs(OUT, exist_ok=True)
    solo = len(sys.argv) > 3
    pose = A.pose(xc, th)
    col = dict(A.COLOR)
    for k in pose:
        col.setdefault(k, A.PRINTED)
    col["cubo"] = (.95, .3, .1)
    mallas = {k: malla(v, 0.3 if k not in ("mesa", "tablon") else 5) for k, v in pose.items()}
    todo = {k: m for k, m in mallas.items() if k != "mesa"}
    pc = {k: v for k, v in mallas.items() if k not in ("mesa", "tablon", "varilla")}
    if not solo:
        render(todo, col, 40, 22, (0, -10, -45), 200, f"{OUT}/iso.png")
        render(todo, col, 90, 0, (0, 0, -80), 175, f"{OUT}/frontal.png")
        render(todo, col, 90, 90, (0, -30, 0), 125, f"{OUT}/superior.png")
        render(todo, col, 0, 0, (0, -30, -80), 175, f"{OUT}/lateral.png")
        render(pc, col, 40, 28, (xc, -5, 45), 70, f"{OUT}/carro_iso.png")
        render(pc, col, 215, 28, (xc, -15, 40), 70, f"{OUT}/carro_atras.png")
    # piezas en orientacion de impresion
    import parts as pt
    from geo import move
    grupos = [("piezas_a", ["carro", "pinza_bandera", "cubo", "escuadra"]), ("piezas_b", ["soporte_motor", "soporte_loca", "fc_der", "fc_izq"])]
    for nombre, lista in grupos:
        ms, x = {}, 0.0
        for n in lista:
            s_ = pt.orientar(pt.PARTS[n][0](), pt.PARTS[n][2])
            bb = s_.BoundingBox()
            ms[n] = malla(move(s_, x + bb.xlen / 2, 0, 0), 0.15)
            col[n] = A.PRINTED
            x += bb.xlen + 15
        render(ms, col, 75, 40, (x / 2, 0, 25), max(x / 3, 70), f"{OUT}/{nombre}.png", W=1500, H=700)

if __name__ == "__main__":
    main()
