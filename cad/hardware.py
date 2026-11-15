"""Hardware comprado, modelado de forma simplificada (no se imprime)."""
import math
from params import *
from geo import *


def perfil():
    L, h, c = PERFIL_L, PERFIL / 2, 10.0
    p = box(-L / 2, L / 2, -h, h, 0, PERFIL)
    ab, lb, cw, pr = RANURA_ABERT / 2, RANURA_LABIO, RANURA_CAV_W / 2, RANURA_PROF
    cuts = [
        # trasera (y=-10), delantera (y=+10), superior (z=20), inferior (z=0)
        box(-L, L, -h - 1, -h + lb, c - ab, c + ab), box(-L, L, -h + lb - .01, -h + pr, c - cw, c + cw),
        box(-L, L, h - lb, h + 1, c - ab, c + ab), box(-L, L, h - pr, h - lb + .01, c - cw, c + cw),
        box(-L, L, -ab, ab, PERFIL - lb, PERFIL + 1), box(-L, L, -cw, cw, PERFIL - pr, PERFIL - lb + .01),
        box(-L, L, -ab, ab, -1, lb), box(-L, L, -cw, cw, lb - .01, pr),
        cyl(2.1, (-L, 0, c), X, 2 * L),
    ]
    return cut(p, *cuts)


def riel():
    r = box(-RIEL_L / 2, RIEL_L / 2, -RIEL_W / 2, RIEL_W / 2, Z_RIEL0, Z_RIEL1)
    n = int(RIEL_L // RIEL_PASO)
    hs = []
    for i in range(n):
        x = -RIEL_L / 2 + RIEL_PASO / 2 + i * RIEL_PASO
        hs += [cyl(1.75, (x, 0, Z_RIEL0 - 1), Z, RIEL_H + 2), cyl(3.0, (x, 0, Z_RIEL1 - 4.5), Z, 5)]
    return cut(r, *hs)


def patin():
    b = box(-PATIN_L / 2, PATIN_L / 2, -PATIN_W / 2, PATIN_W / 2, Z_PATIN0, Z_PATIN1)
    return cut(b, box(-PATIN_L, PATIN_L, -RIEL_W / 2, RIEL_W / 2, Z_PATIN0 - 1, Z_RIEL1))


def motor():
    y0 = MOTOR_Y_CARA
    w = MOTOR_W / 2
    cuerpo = box(-w, w, y0 - MOTOR_L, y0, MOTOR_Z - w, MOTOR_Z + w)
    cuerpo = move(cuerpo, XM)
    boss = cyl(MOTOR_BOSS_D / 2 - HW_EPS, (XM, y0, MOTOR_Z), Y, MOTOR_BOSS_H)
    eje = cyl(MOTOR_EJE_D / 2 - HW_EPS, (XM, y0 + MOTOR_BOSS_H, MOTOR_Z), Y, MOTOR_EJE_L)
    return fuse(cuerpo, boss, eje)


def pol_motriz():
    yb = Y_CORREA - 8.0
    r = POL_DIENTES_D / 2
    p = [cyl(6.0, (XM, yb, MOTOR_Z), Y, 3.5), cyl(POL_BRIDA_D / 2, (XM, yb + 3.5, MOTOR_Z), Y, 1),
         cyl(r, (XM, yb + 4.5, MOTOR_Z), Y, 7), cyl(POL_BRIDA_D / 2, (XM, yb + 11.5, MOTOR_Z), Y, 1),
         cyl(6.0, (XM, yb + 12.5, MOTOR_Z), Y, 3.5)]
    return cut(fuse(*p), cyl(MOTOR_EJE_D / 2, (XM, yb - 1, MOTOR_Z), Y, POL_L + 2))


def loca(x=XI):
    """Polea loca + perno M5 + separador + tuerca (cuatro solidos)."""
    yc = Y_CORREA
    r = POL_DIENTES_D / 2
    fl = (LOCA_ANCHO - 7.0) / 2
    pol = fuse(cyl(r, (x, yc - 3.5, POL_Z), Y, 7), cyl(POL_BRIDA_D / 2, (x, yc - 3.5 - fl, POL_Z), Y, fl),
               cyl(POL_BRIDA_D / 2, (x, yc + 3.5, POL_Z), Y, fl))
    pol = cut(pol, cyl(LOCA_BORE / 2, (x, yc - 6, POL_Z), Y, 12))
    yn1 = yc + LOCA_ANCHO / 2 + 0.8
    perno = fuse(cyl(LOCA_BORE / 2 - HW_EPS, (x, IP_Y0, POL_Z), Y, yn1 + 4 - IP_Y0),
                 cyl(4.25, (x, IP_Y0 - 3.5, POL_Z), Y, 3.5))
    sep = cut(cyl(4.0, (x, IP_Y1, POL_Z), Y, yc - LOCA_ANCHO / 2 - IP_Y1),
              cyl(LOCA_BORE / 2, (x, IP_Y1 - 1, POL_Z), Y, 20))
    tuerca = cut(hexp(8.0, (x, yn1, POL_Z), Y, 4.0), cyl(LOCA_BORE / 2, (x, yn1 - 1, POL_Z), Y, 6))
    return dict(loca_polea=pol, loca_perno=perno, loca_sep=sep, loca_tuerca=tuerca)


def correa(xc):
    """Correa abierta como lazo con las dos puntas en el carro (hueco de +-CORREA_GAP)."""
    def est(R):
        return fuse(box(XM, XI, CORREA_Y0, CORREA_Y1, POL_Z - R, POL_Z + R),
                    cyl(R, (XM, CORREA_Y0, POL_Z), Y, CORREA_W), cyl(R, (XI, CORREA_Y0, POL_Z), Y, CORREA_W))
    lazo = cut(est(CORREA_RO), est(CORREA_RI))
    return cut(lazo, box(xc - CORREA_GAP, xc + CORREA_GAP, CORREA_Y0 - 1, CORREA_Y1 + 1, CORREA_ZSUP - 1, CORREA_ZSUP_TOP + 1))


def encoder():
    """Marco local del carro: eje del encoder paralelo a y, apuntando al frente."""
    c = (0, ENC_ZC)
    cuerpo = cyl(ENC_D / 2, (0, ENC_YF - ENC_L, ENC_ZC), Y, ENC_L)
    boss = cyl(ENC_BOSS_D / 2 - HW_EPS, (0, ENC_YF, ENC_ZC), Y, ENC_BOSS_H)
    return fuse(cuerpo, boss)


def enc_eje():
    return cyl(ENC_EJE_D / 2 - HW_EPS, (0, ENC_YF + ENC_BOSS_H, ENC_ZC), Y, ENC_EJE_L)


def varilla():
    """Marco del cubo (0 = eje del encoder), colgando hacia -z."""
    return cyl(VARILLA_D / 2 - HW_EPS, (0, HUB_YC, VARILLA_Z0), (0, 0, -1), VARILLA_L)


def interruptor(lado):
    s = box(X_SW_CARA, X_SW_CARA + SW_L, SW_Y - SW_W / 2, SW_Y + SW_W / 2,
            FC_SHELF_Z0 + FC_SHELF_T, FC_SHELF_Z0 + FC_SHELF_T + SW_T)
    return s if lado > 0 else s.mirror("YZ")


def tablon():
    return box(-TABLON_X / 2, TABLON_X / 2, Y_FRENTE - TABLON_Y, Y_FRENTE, -TABLON_T, 0)


def mesa():
    return box(-300, 300, -300, Y_FRENTE, -TABLON_T - MESA_T, -TABLON_T)
