"""Ensamble completo. pose(xc, theta) -> dict nombre -> solido en coordenadas mundo."""
from params import *
from geo import *
import hardware as hw
import parts as pt

_cache = {}


def estaticos():
    if "est" not in _cache:
        d = dict(perfil=hw.perfil(), riel=hw.riel(), tablon=hw.tablon(), mesa=hw.mesa(),
                 motor=hw.motor(), pol_motriz=hw.pol_motriz(),
                 soporte_motor=pt.soporte_motor(), soporte_loca=pt.soporte_loca(),
                 fc_der=pt.soporte_fc(1), fc_izq=pt.soporte_fc(-1),
                 sw_der=hw.interruptor(1), sw_izq=hw.interruptor(-1),
                 escuadra_1=pt.escuadra(ESCUADRA_X[0]), escuadra_2=pt.escuadra(ESCUADRA_X[1]))
        d.update(hw.loca())
        _cache["est"] = d
    return _cache["est"]


def carro_local():
    """Solidos que viajan con el carro (marco local x=0)."""
    if "car" not in _cache:
        _cache["car"] = dict(patin=hw.patin(), carro=pt.carro(), pinza=pt.pinza_bandera(), encoder=hw.encoder(), enc_eje=hw.enc_eje())
    return _cache["car"]


def pendulo_local(theta):
    """Cubo y varilla girados theta grados alrededor del eje del encoder (marco local del carro)."""
    if "pen" not in _cache:
        _cache["pen"] = dict(cubo=pt.cubo(), varilla=hw.varilla())
    c = (0, 0, 0)
    return {k: move(rot(v, Y, theta, c), 0, 0, ENC_ZC) for k, v in _cache["pen"].items()}


def pose(xc=0.0, theta=0.0):
    d = dict(estaticos())
    d["correa"] = hw.correa(xc)
    for k, v in carro_local().items():
        d[k] = move(v, xc)
    for k, v in pendulo_local(theta).items():
        d[k] = move(v, xc)
    return d


# colores para renders / STEP (r,g,b)
COLOR = dict(perfil=(.7, .7, .72), riel=(.55, .55, .6), patin=(.35, .35, .4), tablon=(.8, .62, .38), mesa=(.55, .45, .35),
             motor=(.15, .15, .17), pol_motriz=(.85, .75, .3), correa=(.1, .1, .1), encoder=(.2, .35, .75), enc_eje=(.8, .8, .85),
             varilla=(.85, .85, .9), sw_der=(.9, .2, .2), sw_izq=(.9, .2, .2), loca_polea=(.85, .75, .3),
             loca_perno=(.5, .5, .5), loca_sep=(.5, .5, .5), loca_tuerca=(.5, .5, .5))
PRINTED = (.95, .55, .15)
