"""Parametros unicos del CAD del pendulo invertido (mm, g).

Ejes: x = a lo largo del riel, y = hacia el frente/operador, z = arriba.
Origen: centro del perfil 2020 en x, y=0 centro del perfil, z=0 cara superior del tablon.
Todo lo que el usuario debe medir esta en la seccion 1 (hardware).
"""
import math

# ============================================================ 1. HARDWARE (MEDIR)
# --- Perfil V-slot 2020 (eje X de Ender 3 V2)
PERFIL_L = 330.0          # largo del perfil  <-- MEDIR
PERFIL = 20.0             # seccion 20x20
RANURA_ABERT = 6.2        # abertura de la ranura (6 nominal)
RANURA_LABIO = 1.8        # espesor del labio
RANURA_CAV_W = 9.6        # ancho de la cavidad de la tuerca T (simplificado)
RANURA_PROF = 5.0         # profundidad total de la ranura

# --- Riel MGN12 + patin MGN12H
RIEL_L = 300.0
RIEL_W = 12.0
RIEL_H = 8.0
RIEL_PASO = 25.0          # barrenos M3 cada 25 mm
PATIN_L = 45.4            # largo (en x)
PATIN_W = 27.0            # ancho (en y)
PATIN_H_TOT = 13.0        # altura riel+patin sobre la base del riel
PATIN_BAJO = 3.0          # luz bajo el patin respecto a la base del riel
PATIN_PATRON = 20.0       # 4xM3 en 20x20
PATIN_MASA = 34.0

# --- Motor NEMA 17
MOTOR_W = 42.3
MOTOR_BARR = 31.0         # separacion de barrenos M3
MOTOR_BOSS_D = 22.0
MOTOR_BOSS_H = 2.0
MOTOR_EJE_D = 5.0
MOTOR_EJE_L = 24.0        # desde el resalte
MOTOR_L = 48.0            # cuerpo: 34 (Ender) o 48 (LDO Super Speedy). Se modela el mas largo.

# --- Poleas / correa GT2
POL_DIENTES_D = 12.2      # OD de los dientes (20T)
POL_PASO_D = 12.73
POL_BRIDA_D = 16.0
POL_L = 16.0              # largo total polea motriz
CORREA_W = 6.0
CORREA_T = 1.4
CORREA_PASO = 2.0
Y_CORREA = -19.5          # centro de la correa en y
LOCA_BORE = 5.0           # eje de la polea loca (tornillo M5)  <-- MEDIR
LOCA_ANCHO = 9.0          # ancho total polea loca            <-- MEDIR

# --- Encoder E38S6G5-600B-G24N
ENC_D = 38.0
ENC_L = 35.5
ENC_BOSS_D = 20.0
ENC_BOSS_H = 5.0
ENC_EJE_D = 6.0
ENC_EJE_L = 13.0
ENC_BARR_D = 30.0         # 3 barrenos M3 en circulo Ø30 a 120 grados
ENC_MASA = 130.0

# --- Varilla del pendulo
VARILLA_D = 6.0           # <-- MEDIR
VARILLA_L = 300.0
VARILLA_RHO = 2.70e-3     # g/mm3 (aluminio)

# --- Finales de carrera (KW11-3Z)
SW_L, SW_W, SW_T = 20.0, 10.0, 6.4
SW_BARR_D = 2.5           # barrenos del switch
SW_BARR_SEP = 9.5
SW_PALANCA_DISP = 6.0     # el switch dispara cuando la bandera esta a esta distancia antes de su cara  <-- MEDIR

# --- Tablon y mesa
TABLON_X = 300.0
TABLON_Y = 100.0
TABLON_T = 18.0           # <-- MEDIR
MESA_T = 30.0

# ============================================================ 2. TOLERANCIAS FDM (PETG/PLA, boquilla 0.4, capa 0.2)
CAPA = 0.2
PARED = 2.4               # pared minima (6 x 0.4)
M3_PASO = 3.4             # barreno de paso M3
M3_ROSCA = 2.8            # barreno para rosca directa en plastico
TUERCA_AF = 5.7           # tuerca M3 entre caras
TUERCA_H = 2.6
TUERCA_PROF = 3.0         # bolsillo = altura + 0.4
M3_CAB_D = 6.2            # cabeza M3 (con holgura)
M3_CAB_PROF = 3.2
DESL = 0.2                # ajuste deslizante por lado
EJE_ENC_BORE = ENC_EJE_D + 0.1   # abrazadera al eje: nominal +0.1
VARILLA_BORE = VARILLA_D + 0.2
M5_RANURA = LOCA_BORE + 0.4
PIJA_D = 4.0              # pijas para madera
HW_EPS = 0.02             # se encoge el hardware cilindrico para no tener contactos coincidentes

# ============================================================ 3. LAYOUT (derivado)
PERFIL_H = PERFIL                    # z del perfil: 0..20
Z_RIEL0 = PERFIL_H                   # base del riel
Z_RIEL1 = Z_RIEL0 + RIEL_H
Z_PATIN0 = Z_RIEL0 + PATIN_BAJO
Z_PATIN1 = Z_RIEL0 + PATIN_H_TOT     # 33
Y_FRENTE = PERFIL / 2                # canto frontal del tablon = cara frontal del perfil (+10)
Y_ATRAS = -PERFIL / 2                # cara trasera del perfil

# correa: lazo vertical
CORREA_RI = POL_DIENTES_D / 2 + 0.1  # radio interior de la correa
CORREA_RO = CORREA_RI + CORREA_T
POL_Z = Z_PATIN1 - CORREA_RO         # eje de las poleas: la cara superior de la correa roza la placa del carro (25.4)
CORREA_ZSUP = POL_Z + CORREA_RI      # cara interior del ramal superior (31.5)
CORREA_ZSUP_TOP = POL_Z + CORREA_RO  # 33.0
CORREA_ZINF_BOT = POL_Z - CORREA_RO  # 17.8
CORREA_Y0 = Y_CORREA - CORREA_W / 2
CORREA_Y1 = Y_CORREA + CORREA_W / 2
CORREA_GAP = 3.5                     # semi-hueco entre puntas de la correa en el carro

# motor
XM = -145.5                          # el motor puede sobresalir del tablon (x<-150)
MP_T = 6.4                           # espesor de la placa del soporte de motor
MP_Y1 = -31.2                        # cara frontal de la placa del motor (~ -32)
MP_Y0 = MP_Y1 - MP_T                 # cara trasera = cara del motor
MOTOR_Y_CARA = MP_Y0
MOTOR_Z = POL_Z
MP_X0, MP_X1 = XM - 25.5, XM + 23.5
MP_ZTOP = 50.0

# polea loca (centro nominal; corre +-LOCA_CARRERA en la ranura)
LOCA_CARRERA = 5.0
IP_T = 11.2                          # placa trasera gruesa (ahi va el tornillo tensor M3)
IP_Y1 = -31.2
IP_Y0 = IP_Y1 - IP_T

# carro (marco local: x=0 centro del patin)
BASE_T = 5.6
Z_BASE1 = Z_PATIN1 + BASE_T          # 37.8
ENC_YF = 13.6                        # cara frontal del cuerpo del encoder (= cara trasera de la placa frontal)
FP_T = 4.8                           # placa frontal
ENC_ZC = Z_BASE1 + 2.4 + ENC_D / 2 + 0.4   # eje del encoder: 59.6
PL_HW = 12.0                         # semi-ancho pinza/bandera
PINZA_Z1 = CORREA_ZSUP               # tapa de la pinza = cara inferior de la correa
PINZA_T = 3.0
PINZA_Z0 = PINZA_Z1 - PINZA_T
PINZA_Y0, PINZA_Y1 = -33.2, -14.6
PINZA_TORN_X = 8.0
PINZA_TORN_Y = -25.0
BANDERA_Z0 = 10.2                    # parte baja de la bandera / pie
FC_PIE_Y1 = -19.0

# cubo
HUB_Y0 = ENC_YF + ENC_BOSS_H + 2.0
HUB_L = max(12.0, VARILLA_BORE + 1.0 + 2 * PARED)   # pared >= 2.4 junto a la varilla
CUBO_TORN_X = VARILLA_BORE / 2 + M3_CAB_D / 2 + 0.8  # tornillos de la abrazadera de la varilla
CUBO_HW = CUBO_TORN_X + M3_CAB_D / 2 + 1.9           # semi-ancho del alojamiento de la varilla
HUB_Y1 = HUB_Y0 + HUB_L
HUB_YC = (HUB_Y0 + HUB_Y1) / 2
HUB_R = 8.0
VARILLA_Z0 = -4.0                    # extremo superior de la varilla (marco del cubo, 0 = eje del encoder)

# finales de carrera / topes
FC_XW = 113.0                        # cara del tope (der) contra la que choca la bandera
SW_STOP_GAP = 0.5                    # luz entre bandera (en tope) y cara del switch
FC_SHELF_Z0 = 5.2
FC_SHELF_T = 3.2
SW_Y = -21.5                         # centro y del switch
X_STOP = FC_XW - PL_HW               # posicion del carro en el tope (+): 74
X_TRIG = X_STOP - (SW_PALANCA_DISP - SW_STOP_GAP)   # donde el switch dispara (+)
X_SW_CARA = FC_XW + SW_STOP_GAP      # cara interior del cuerpo del switch (der)
# polea loca: su soporte empieza justo despues del soporte de switch y puede sobresalir del tablon
IP_X0 = X_SW_CARA + SW_L + 0.5 + 2.5
XI = IP_X0 + 15.5                    # centro nominal de la loca
IP_X1 = IP_X0 + 34.7

ESCUADRA_X = (-50.0, 50.0)

# ============================================================ 4. ESTIMACION DE MASA
PETG_RHO = 1.27e-3                   # g/mm3
RELLENO = 0.30
CASCARON = 1.2                       # mm de cascaron macizo (perimetros + capas sup/inf)
TORNILLOS_CARRO = 9 * 0.8 + 2 * 0.3  # 9 tornillos M3 + 2 tuercas, g
TORNILLOS_CUBO = 3 * 0.8 + 3 * 0.3
