"""Primitivas minimas sobre CadQuery (todo en mm, devuelven cq.Shape)."""
import math
import cadquery as cq

V = cq.Vector
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p0, d, L):
    """Cilindro de radio r desde p0, direccion d, largo L."""
    return cq.Solid.makeCylinder(r, L, V(*p0), V(*d))


def hexp(af, p0, d, L):
    """Prisma hexagonal (af = entre caras) desde p0, direccion d, largo L."""
    xd = (1, 0, 0) if abs(d[0]) < 0.5 else (0, 1, 0)
    pl = cq.Plane(origin=p0, xDir=xd, normal=d)
    return cq.Workplane(pl).polygon(6, af / math.cos(math.pi / 6)).extrude(L).val()


def poly_yz(pts, x0, x1):
    """Poligono en (y,z) extruido de x0 a x1."""
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0).val()


def fuse(*s):
    r = s[0]
    for o in s[1:]:
        r = r.fuse(o)
    return r.clean()


def cut(a, *s):
    for o in s:
        a = a.cut(o)
    return a.clean()


def slot_x(w, xa, xb, y, z, ylen):
    """Ranura (obround) con eje largo en x, extruida en y desde y, largo ylen."""
    r = w / 2
    return fuse(box(xa, xb, y, y + ylen, z - r, z + r),
                cyl(r, (xa, y, z), Y, ylen), cyl(r, (xb, y, z), Y, ylen))


def move(s, x=0, y=0, z=0):
    return s.translate(V(x, y, z))


def rot(s, axis, ang, c=(0, 0, 0)):
    a = V(*c) + V(*axis)
    return s.rotate(V(*c), a, ang)


def bbox(s):
    b = s.BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax


def tear_y(r, cx, cz, y0, L):
    """Remate en gota (45 grados) para un barreno de radio r con eje y: evita el voladizo del arco superior."""
    a = r / math.sqrt(2)
    pl = cq.Plane(origin=(cx, y0, cz), xDir=(1, 0, 0), normal=(0, 1, 0))   # v local = -z
    return cq.Workplane(pl).polyline([(0, 0), (-a, -a), (0, -r * math.sqrt(2)), (a, -a)]).close().extrude(L).val()
