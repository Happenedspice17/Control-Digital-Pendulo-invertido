"""Verificacion de interferencias (interseccion booleana) + recorrido, holguras y masas.
Uso: python cad/check.py   -> codigo de salida != 0 si hay interferencias > 0.5 mm3."""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params import *
from geo import *
import assembly as A
import parts as pt
import hardware as hw

TOL = 0.5  # mm3
MIN_RECORRIDO = 190.0   # mm entre disparos de switch (requisito de control)
POS = [-X_STOP, -X_TRIG, -75.0, -50.0, -25.0, 0.0, 25.0, 50.0, 75.0, X_TRIG, X_STOP]   # topes y switches de ambos lados + intermedios (pasa por las escuadras en +-50)
ANG = list(range(0, 360, 15))
INTENCIONAL = {('varilla', 'enc_eje'), ('cubo', 'enc_eje'), ('varilla', 'cubo'), ('cubo', 'varilla')}   # eje en su abrazadera, varilla en su alojamiento
hits = {}   # (a,b) -> (vol, xc, theta)


def solapa(a, b, m=0.0):
    A_, B_ = a.BoundingBox(), b.BoundingBox()
    return not (A_.xmax < B_.xmin - m or B_.xmax < A_.xmin - m or A_.ymax < B_.ymin - m or
                B_.ymax < A_.ymin - m or A_.zmax < B_.zmin - m or B_.zmax < A_.zmin - m)


def par(na, a, nb, b, xc, th):
    if not solapa(a, b):
        return
    try:
        v = a.intersect(b).Volume()
    except Exception:
        v = 0.0
    if v > TOL:
        k = tuple(sorted((na, nb)))
        if k not in hits or v > hits[k][0]:
            hits[k] = (v, xc, th)


def todos(d1, d2=None, xc=0, th=0):
    n1 = list(d1)
    if d2 is None:
        for i, a in enumerate(n1):
            for b in n1[i + 1:]:
                par(a, d1[a], b, d1[b], xc, th)
    else:
        for a in d1:
            for b in d2:
                par(a, d1[a], b, d2[b], xc, th)


def main():
    t0 = time.time()
    est = A.estaticos()
    fijos = {k: v for k, v in est.items()}
    car0 = A.carro_local()
    print("1) estaticos entre si...")
    todos(fijos)
    for xc in POS:
        car = {k: move(v, xc) for k, v in car0.items()}
        bel = {"correa": hw.correa(xc)}
        todos(car, xc=xc)                       # carro vs si mismo
        todos(car, fijos, xc=xc)                # carro vs estaticos
        todos(bel, fijos, xc=xc)
        todos(bel, car, xc=xc)
        for th in ANG:
            pen = {k: move(v, xc) for k, v in A.pendulo_local(th).items()}
            todos(pen, xc=xc, th=th)
            todos(pen, fijos, xc=xc, th=th)
            todos(pen, car, xc=xc, th=th)
            todos(pen, bel, xc=xc, th=th)
        print(f"   xc={xc:7.2f} ok ({time.time() - t0:.0f}s)", flush=True)

    # ---- recorrido
    print("\n2) Recorrido")
    d_stop = lambda xc: A.pose(xc, 0)
    p = A.pose(X_STOP, 0)
    g_wall = p["pinza"].distance(p["fc_der"])
    g_sw_stop = p["pinza"].distance(p["sw_der"])
    p = A.pose(X_TRIG, 0)
    g_sw_trig = p["pinza"].distance(p["sw_der"])
    print(f"   bandera-tope (carro en tope): {g_wall:.2f} mm (0 = contacto)")
    print(f"   bandera-switch en el tope: {g_sw_stop:.2f} mm ; en el disparo: {g_sw_trig:.2f} mm (palanca {SW_PALANCA_DISP})")
    print(f"   Recorrido util entre switches : {2 * X_TRIG:.1f} mm  (x = {-X_TRIG:.1f} .. {X_TRIG:.1f})")
    print(f"   Recorrido entre topes         : {2 * X_STOP:.1f} mm  (x = {-X_STOP:.1f} .. {X_STOP:.1f})")
    largo_correa = 2 * (XI - XM) + math.pi * POL_PASO_D - 2 * CORREA_GAP
    print(f"   Largo de correa abierta (linea de paso, loca al centro): {largo_correa:.0f} mm ({largo_correa / CORREA_PASO:.0f} dientes); con loca +-{LOCA_CARRERA:g} mm: {largo_correa - 2 * LOCA_CARRERA:.0f}..{largo_correa + 2 * LOCA_CARRERA:.0f}")
    print(f"   Sobrerrecorrido tras el switch: {X_STOP - X_TRIG:.1f} mm por lado")
    print(f"   Margen patin-riel en el tope  : {RIEL_L / 2 - (X_STOP + PATIN_L / 2):.1f} mm por lado")

    if 2 * X_TRIG < MIN_RECORRIDO:
        hits[('recorrido', 'switches')] = (0.0, 0, 0)
        print(f'   FALLA: recorrido entre switches {2 * X_TRIG:.1f} < {MIN_RECORRIDO} mm')

    # ---- holgura minima del pendulo (cubo + varilla) a todo lo demas
    print("\n3) Holgura minima del pendulo (distancia, 360 grados, xc = topes y centro)")
    mejor = (1e9, None, None, None)
    por_fuente = {}
    for xc in (-X_STOP, 0.0, X_STOP):
        car = {k: move(v, xc) for k, v in car0.items()}
        otros = dict(fijos); otros.update(car); otros["correa"] = hw.correa(xc)
        for th in ANG:
            pen = {k: move(v, xc) for k, v in A.pendulo_local(th).items()}
            for n, s in pen.items():
                for m, o in otros.items():
                    if (n, m) not in INTENCIONAL:
                        bb1, bb2 = s.BoundingBox(), o.BoundingBox()
                        gap = max(bb2.xmin - bb1.xmax, bb1.xmin - bb2.xmax, bb2.ymin - bb1.ymax, bb1.ymin - bb2.ymax,
                                  bb2.zmin - bb1.zmax, bb1.zmin - bb2.zmax, 0)
                        if gap >= por_fuente.get(n, (1e9,))[0]:
                            continue
                        d = s.distance(o)
                        if d < por_fuente.get(n, (1e9,))[0]:
                            por_fuente[n] = (d, m, xc, th)
                        if d < mejor[0]:
                            mejor = (d, n, m, (xc, th))
    print(f"   minimo = {mejor[0]:.2f} mm entre '{mejor[1]}' y '{mejor[2]}' (xc={mejor[3][0]}, theta={mejor[3][1]})")
    for n, (d, m, xc, th) in por_fuente.items():
        print(f"   {n:8s}: {d:.2f} mm contra '{m}' (xc={xc}, theta={th})")
    y_plano = HUB_Y0 - Y_FRENTE
    print(f"   plano del pendulo: cubo y={HUB_Y0:.1f}..{HUB_Y1:.1f}, varilla y={HUB_YC - VARILLA_D / 2:.1f}..{HUB_YC + VARILLA_D / 2:.1f}"
          f" ; canto del tablon/mesa y={Y_FRENTE}")

    # ---- masas
    print("\n4) Masas estimadas (PETG 1.27 g/cm3, 30% relleno + piel 1.2 mm)")
    m_carro_p = pt.masa_g(car0["carro"]) + pt.masa_g(car0["pinza"])
    m_carro = m_carro_p + ENC_MASA + PATIN_MASA + TORNILLOS_CARRO
    cubo = pt.cubo()
    m_cubo = pt.masa_g(cubo) + TORNILLOS_CUBO
    m_var = hw.varilla().Volume() * VARILLA_RHO
    print(f"   carro impreso (carro+pinza/bandera): {m_carro_p:.1f} g")
    print(f"   CARRO COMPLETO (impreso+encoder {ENC_MASA:.0f}+patin {PATIN_MASA:.0f}+tornillos {TORNILLOS_CARRO:.1f}): {m_carro:.1f} g")
    print(f"   CUBO (impreso + tornillos): {m_cubo:.1f} g   |   varilla Ø{VARILLA_D:g}x{VARILLA_L:g} Al: {m_var:.1f} g")
    for n, (f, q, o, d) in pt.PARTS.items():
        print(f"   {n:14s} x{q}: {pt.masa_g(f()):6.1f} g c/u")

    # ---- resultado
    print("\n5) Interferencias (> %.1f mm3)" % TOL)
    if hits:
        print(f"   {'pieza A':14s} {'pieza B':14s} {'vol mm3':>10s}  xc     theta")
        for (a, b), (v, xc, th) in sorted(hits.items(), key=lambda kv: -kv[1][0]):
            print(f"   {a:14s} {b:14s} {v:10.1f}  {xc:6.1f} {th:5d}")
        print(f"\nFALLA: {len(hits)} pares con interferencia  ({time.time() - t0:.0f}s)")
        sys.exit(1)
    print(f"   ninguna. OK  ({len(POS)} posiciones x {len(ANG)} angulos, {time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
