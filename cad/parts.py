"""Piezas imprimibles. Todas se construyen en coordenadas de ensamble
(carro/pinza/cubo en el marco local del carro: x=0 centro del patin, z del cubo relativo al eje del encoder
solo en cubo()). PRINT_ORIENT da la rotacion para imprimir sin soportes."""
import math
from params import *
from geo import *


# tuercas T del perfil (relativas al extremo del perfil, para que PERFIL_L sea parametrico)
TN_M = (-PERFIL_L / 2 + 5, -PERFIL_L / 2 + 15)
TN_I = (PERFIL_L / 2 - 15, PERFIL_L / 2 - 5)


def _holes_y(xs, z, y0, L, r=M3_PASO / 2):
    return [cyl(r, (x, y0, z), Y, L) for x in xs]


def carro():
    zb0, zb1, zc = Z_PATIN1, Z_BASE1, ENC_ZC
    yfp = ENC_YF + FP_T
    base = box(-27, 27, -14, yfp, zb0, zb1)
    lengueta = box(-20, 20, -30.8, -14, zb0, zb1)
    frente = fuse(box(-22, 22, ENC_YF, yfp, zb1, zc), cyl(22, (0, ENC_YF, zc), Y, FP_T))
    nervios = []
    for ya, yb in ((-21.0, -16.2), (-2.4, 2.4)):   # sillin del cuerpo del encoder
        n = box(-22, 22, ya, yb, zb1, zc - 8)
        nervios.append(cut(n, cyl(ENC_D / 2 + 0.4, (0, ya - 1, zc), Y, yb - ya + 2)))
    for x0, x1 in ((19.6, 22), (-22, -19.6)):      # escuadras laterales de la placa frontal
        nervios.append(poly_yz([(ENC_YF, zb1), (ENC_YF, zc + 8), (-3, zb1)], x0, x1))
    c = fuse(base, lengueta, frente, *nervios)   # la cara inferior de la lengüeta roza la espalda de la correa
    cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):                          # 4xM3 al patin 20x20, cabeza ahogada
            x, y = sx * PATIN_PATRON / 2, sy * PATIN_PATRON / 2
            cuts += [cyl(M3_PASO / 2, (x, y, zb0 - 1), Z, BASE_T + 2),
                     cyl(M3_CAB_D / 2, (x, y, zb1 - M3_CAB_PROF), Z, M3_CAB_PROF + 1)]
    cuts += [cyl(ENC_BOSS_D / 2 + 0.1, (0, ENC_YF - 1, zc), Y, FP_T + 2),     # Ø20.2 para el resalte
             tear_y(ENC_BOSS_D / 2 + 0.1, 0, zc, ENC_YF - 1, FP_T + 2)]    # remate en gota: sin soporte al imprimir
    for a in (90, 210, 330):                         # 3xM3 del encoder en Ø30
        x, z = ENC_BARR_D / 2 * math.cos(math.radians(a)), zc + ENC_BARR_D / 2 * math.sin(math.radians(a))
        cuts += [cyl(M3_PASO / 2, (x, ENC_YF - 1, z), Y, FP_T + 2),
                 cyl(M3_CAB_D / 2, (x, yfp - 2.4, z), Y, 3)]
    for sx in (-1, 1):                               # pinza de correa: tuerca arriba, tornillo desde abajo
        x = sx * PINZA_TORN_X
        cuts += [cyl(M3_PASO / 2, (x, PINZA_TORN_Y, zb0 - 1), Z, BASE_T + 2),
                 hexp(TUERCA_AF, (x, PINZA_TORN_Y, zb1 - TUERCA_PROF), Z, TUERCA_PROF + 1)]
    return cut(c, *cuts)


def pinza_bandera():
    """Mordaza dentada inferior (GT2, paso 2) + pierna + pie que acciona el final de carrera."""
    placa = box(-PL_HW, PL_HW, PINZA_Y0, PINZA_Y1, PINZA_Z0, PINZA_Z1)
    pierna = box(-PL_HW, PL_HW, PINZA_Y0, PINZA_Y0 + 2.8, BANDERA_Z0, PINZA_Z1)
    pie = box(-PL_HW, PL_HW, PINZA_Y0, FC_PIE_Y1, BANDERA_Z0, BANDERA_Z0 + 2.4)
    p = fuse(placa, pierna, pie)
    cuts = [cyl(M3_PASO / 2, (sx * PINZA_TORN_X, PINZA_TORN_Y, PINZA_Z0 - 1), Z, PINZA_T + 2) for sx in (-1, 1)]
    for sx in (-1, 1):                               # dientes: medias cañas de Ø1.2 cada 2 mm
        for k in range(4):
            x = sx * (CORREA_GAP + 1.0 + CORREA_PASO * k)
            cuts.append(cyl(0.6, (x, CORREA_Y0 - 0.2, PINZA_Z1), Y, CORREA_W + 0.4))
    return cut(p, *cuts)


def cubo():
    """Cubo del pendulo, marco local: eje del encoder = eje y por el origen. Varilla hacia -z."""
    y0, y1, yc = HUB_Y0, HUB_Y1, HUB_YC
    cuerpo = fuse(cyl(HUB_R, (0, y0, 0), Y, HUB_L), box(-CUBO_HW, CUBO_HW, y0, y1, -24, 0), box(-6.5, 6.5, y0, y1, 0, 14.4))
    cuts = [cyl(EJE_ENC_BORE / 2, (0, y0 - 1, 0), Y, HUB_L + 2),            # eje Ø6.1
            box(-0.5, 0.5, y0 - 1, y1 + 1, 0, 15.4),                         # ranura de la abrazadera al eje
            cyl(M3_PASO / 2, (-7, yc, 8.6), X, 14),                          # tornillo M3 de la abrazadera
            cyl(M3_CAB_D / 2, (-6.6, yc, 8.6), X, M3_CAB_PROF + .1),
            hexp(TUERCA_AF, (6.6, yc, 8.6), (-1, 0, 0), TUERCA_PROF + .1),
            cyl(VARILLA_BORE / 2, (0, yc, -25), Z, 21),                      # alojamiento varilla (20 mm de entrada)
            box(-CUBO_HW - 1, CUBO_HW + 1, yc - 0.5, yc + 0.5, -25, -9)]                        # ranura de la abrazadera a la varilla
    for sx in (-1, 1):
        x = sx * CUBO_TORN_X
        cuts += [cyl(M3_PASO / 2, (x, y0 - 1, -16), Y, HUB_L + 2),
                 cyl(M3_CAB_D / 2, (x, y1 - M3_CAB_PROF, -16), Y, M3_CAB_PROF + 1),
                 hexp(TUERCA_AF, (x, y0 - .1, -16), Y, TUERCA_PROF + .1)]
    return cut(cuerpo, *cuts)


def _pijas(pts):
    """Barrenos Ø4 para pijas con avellanado desde arriba (z=4.8)."""
    r = []
    for x, y in pts:
        r += [cyl(PIJA_D / 2, (x, y, -1), Z, 7), cq.Solid.makeCone(PIJA_D / 2, PIJA_D / 2 + 2.2, 2.2, V(x, y, 2.6), V(*Z))]
    return r


def soporte_motor():
    p = fuse(box(MP_X0, MP_X1, MP_Y0, MP_Y1, 0, MP_ZTOP),
             box(MP_X0, MP_X1, MP_Y0, -10, 0, 4.8),
             box(MP_X0, min(TN_M[1] + 7, -135.0), -14, -10, 0, 16),
             box(XM - 11.6, XM - 8.4, MP_Y0, -24.5, 0, 46), box(XM + 19.5, XM + 23.5, MP_Y0, -28.4, 0, 46))
    cuts = [cyl(MOTOR_BOSS_D / 2 + DESL, (XM, MP_Y0 - 1, MOTOR_Z), Y, MP_T + 2),
            tear_y(MOTOR_BOSS_D / 2 + DESL, XM, MOTOR_Z, MP_Y0 - 1, MP_T + 2)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = XM + sx * MOTOR_BARR / 2, MOTOR_Z + sz * MOTOR_BARR / 2
            cuts += [cyl(M3_PASO / 2, (x, MP_Y0 - 1, z), Y, MP_T + 2),
                     cyl(M3_CAB_D / 2, (x, MP_Y1 - M3_CAB_PROF, z), Y, M3_CAB_PROF + 1)]
    cuts += _holes_y(TN_M, 10, -15, 6)                                        # tuercas T M3 en la ranura trasera
    cuts += _pijas([(-146, -20), (-128, -20)])                               # solo donde hay madera (x > -150)
    return cut(p, *cuts)


def soporte_loca():
    p = fuse(box(IP_X0, IP_X1, IP_Y0, IP_Y1, 0, 36), box(IP_X0, IP_X1, IP_Y0, -10, 0, 4.8),
             box(XI + 14.4, IP_X1, IP_Y0, -10, 0, 36), box(max(TN_I[0] - 7, IP_X0), IP_X1, -14, -10, 0, 16))
    ym = (IP_Y0 + IP_Y1) / 2
    cuts = [slot_x(M5_RANURA, XI - LOCA_CARRERA, XI + LOCA_CARRERA, IP_Y0 - 1, POL_Z, IP_T + 2),
            cyl(M3_PASO / 2, (IP_X0 - 1, ym, POL_Z), X, XI - LOCA_CARRERA - IP_X0 + 1),    # tornillo tensor M3
            box(IP_X0 + 2.5, IP_X0 + 2.5 + TUERCA_PROF, ym - TUERCA_AF / 2 - 0.1, ym + TUERCA_AF / 2 + 0.1, POL_Z - 3.4, 37)]
    cuts += _holes_y(TN_I, 10, -15, 6)
    cuts += _pijas([(IP_X0 + 3.5, -20), (IP_X0 + 8.5, -28)])   # solo donde hay madera (x < 150)
    return cut(p, *cuts)


def soporte_fc(lado=1):
    """Soporte de final de carrera + tope. lado=+1 derecho, -1 izquierdo (espejo)."""
    xb = X_SW_CARA
    x0, x1 = xb - 2.5, xb + SW_L + 0.5
    z0, z1 = FC_SHELF_Z0, FC_SHELF_Z0 + FC_SHELF_T
    s = fuse(box(x0, x1, -27.2, -12.4, z0, z1), box(FC_XW, FC_XW + 8, -30.0, -26.0, z0, z1),   # repisa
             box(x0, x1, -12.4, -10, z0, 17),              # placa contra la cara trasera del perfil
             box(FC_XW, FC_XW + 8, -35.4, -28.4, z0, 26))  # tope: choca contra la pierna de la bandera
    cx = (x0 + x1) / 2
    cuts = _holes_y((cx - 6.5, cx + 6.5), 10, -13, 4)
    cuts += [cyl((SW_BARR_D - 0.5) / 2, (xb + SW_L / 2 + dx, SW_Y, z0 - 1), Z, FC_SHELF_T + 2) for dx in (-SW_BARR_SEP / 2, SW_BARR_SEP / 2)]
    s = cut(s, *cuts)
    return s if lado > 0 else s.mirror("YZ")


def escuadra(xc=0.0):
    tab = box(xc - 12, xc + 12, -13.2, -10, 0, 15)
    piso = box(xc - 12, xc + 12, -33, -10, 0, 4.8)
    gus = [poly_yz([(-13.2, 4.8), (-13.2, 9.0), (-24, 4.8)], xc + a, xc + b) for a, b in ((9.2, 11.8), (-11.8, -9.2))]
    e = fuse(tab, piso, *gus)
    cuts = _holes_y((xc - 6, xc + 6), 10, -14, 6) + _pijas([(xc - 8, -26), (xc + 8, -26)])
    return cut(e, *cuts)


# nombre -> (constructor, cantidad, orientacion de impresion: lista de (eje, grados), descripcion)
PARTS = {
    "carro":         (carro, 1, [], "plana: cara inferior (la que apoya en el patin) sobre la cama"),
    "pinza_bandera": (pinza_bandera, 1, [(Y, 90)], "de lado (una cara en x sobre la cama)"),
    "cubo":          (cubo, 1, [], "de pie: extremo del alojamiento de la varilla sobre la cama"),
    "soporte_motor": (soporte_motor, 1, [], "plano: base (la que apoya en el tablon) sobre la cama"),
    "soporte_loca":  (soporte_loca, 1, [], "plano: base (la que apoya en el tablon) sobre la cama"),
    "fc_der":        (lambda: soporte_fc(1), 1, [], "plano: repisa sobre la cama"),
    "fc_izq":        (lambda: soporte_fc(-1), 1, [], "plano: repisa sobre la cama (version espejo)"),
    "escuadra":      (escuadra, 2, [], "plana: base sobre la cama"),
}


def orientar(shape, rots):
    for ax, ang in rots:
        shape = rot(shape, ax, ang)
    x0, x1, y0, y1, z0, z1 = bbox(shape)
    return move(shape, -(x0 + x1) / 2, -(y0 + y1) / 2, -z0)


def masa_g(shape):
    """Masa impresa PETG estimada: cascaron macizo + 30% de relleno en el interior."""
    v = shape.Volume()
    a = sum(f.Area() for f in shape.Faces())
    shell = min(v, a * CASCARON)      # piel maciza de CASCARON mm
    return PETG_RHO * (shell + RELLENO * (v - shell))
