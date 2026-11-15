"""Exporta cad/out/step/*.step (piezas + ensamble) y cad/out/stl/*.stl (piezas ya orientadas para imprimir)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import assembly as A
import parts as pt
from geo import bbox

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def main():
    for d in ("step", "stl"):
        os.makedirs(f"{OUT}/{d}", exist_ok=True)
    print("Piezas imprimibles (STEP en coordenadas de ensamble, STL orientado):")
    for n, (f, q, rots, desc) in pt.PARTS.items():
        s = f()
        assert s.isValid() and len(s.Solids()) == 1, n
        cq.exporters.export(cq.Workplane("XY").add(s), f"{OUT}/step/{n}.step")
        o = pt.orientar(s, rots)
        o.exportStl(f"{OUT}/stl/{n}.stl", 0.01, 0.1)
        x0, x1, y0, y1, z0, z1 = bbox(o)
        ok = "OK" if max(x1 - x0, y1 - y0) <= 220 else "EXCEDE CAMA 220"
        print(f"  {n:14s} x{q}  {x1 - x0:5.1f} x {y1 - y0:5.1f} x {z1 - z0:5.1f} mm  {ok}")
    pose = A.pose(0.0, 0.0)
    asm = cq.Assembly(name="pendulo_invertido")
    for k, v in pose.items():
        col = A.COLOR.get(k, A.PRINTED)
        asm.add(v, name=k, color=cq.Color(*col))
    asm.export(f"{OUT}/step/ensamble.step")
    print("  ensamble.step (xc=0, theta=0; %d solidos)" % len(pose))


if __name__ == "__main__":
    main()
