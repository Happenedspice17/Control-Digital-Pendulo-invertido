"""Un solo punto de entrada para leer los datos del péndulo sin abrir archivos a mano.

Cada comando hace la lectura completa en una llamada y imprime un resumen corto (o JSON con --json),
para que Claude corra un comando en vez de cargar logs de miles de líneas.

    python3 tools/datos.py log data/device-monitor-261129-181032.log   # métricas de una corrida
    python3 tools/datos.py log captura.log --ventana 8                   # mejor ventana de N s balanceando
    python3 tools/datos.py lista                                          # qué hay en data/ (filas, duración)
    python3 tools/datos.py params                                         # valores vigentes de parametros.py
    python3 tools/datos.py check                                          # verificar_parametros + sil --check (CI) + JS del dashboard

Formatos que entiende: telemetría del firmware (t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm[,inov,d]),
telemetria.csv de telemetria.py y los CSV viejos con encabezado (swingup_*.csv, balance_*.csv). Las líneas `#`
y las de debug `s,` del swing-up se ignoran. θ = 0 arriba.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
AQUI = RAIZ / "python"
DATA = RAIZ / "data"
ESTADOS = ["INACTIVO", "HOMING", "LISTO", "BALANCE", "FALLA", "SUBIR", "IDENT", "BAJAR", "PRUEBA"]
BALANCE, SUBIR = 3, 5
TELEM = ["t_ms", "x", "v", "theta", "omega", "a", "x_ref", "estado", "dpasos_mm", "inov_mrad", "d"]
ALIAS = {"x_m": "x", "v_m_s": "v", "theta_deg": "theta", "omega_rad_s": "omega", "a_m_s2": "a", "th": "theta",
         "w": "omega", "theta_rad": "theta", "x_ref_m": "x_ref"}


def leer(ruta):
    """Devuelve dict columna -> np.array. θ siempre en rad, envuelto a [-π, π]."""
    cols, filas, grados = TELEM, [], False
    for linea in Path(ruta).read_text(errors="ignore").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("s,"):
            continue
        if linea.startswith("#") or linea[0].isalpha():
            nombres = [c.strip() for c in linea.lstrip("#").split(",")]
            if "t_ms" in nombres and nombres[0] != "s" and not filas:
                grados = "theta_deg" in nombres
                cols = [ALIAS.get(c, c) for c in nombres]
            continue
        try:
            v = [float(c) for c in linea.split(",")]
        except ValueError:
            continue
        if len(v) >= min(len(cols), 7):
            filas.append(v[:len(cols)])
    if not filas:
        raise SystemExit(f"{ruta}: sin filas de datos reconocibles")
    n = min(len(f) for f in filas)
    m = np.array([f[:n] for f in filas])
    d = {c: m[:, i] for i, c in enumerate(cols[:n])}
    if grados:
        d["theta"] = np.radians(d["theta"])
    d["theta"] = (d["theta"] + np.pi) % (2 * np.pi) - np.pi
    return d


def tramos(est, valor):
    """Índices [inicio, fin) de los tramos contiguos con est == valor."""
    b = np.concatenate([[0], (est == valor).astype(int), [0]])
    cambios = np.flatnonzero(np.diff(b))
    return list(zip(cambios[::2], cambios[1::2]))


def mejor_ventana(d, idx, seg):
    """Ventana de `seg` s dentro de idx (muestras en BALANCE) con el menor θ rms."""
    t = d["t_ms"][idx] / 1000
    mejor = None
    for i0 in range(len(idx)):
        i1 = np.searchsorted(t, t[i0] + seg)
        if i1 > len(idx) or t[min(i1, len(idx)) - 1] - t[i0] < 0.95 * seg:
            break
        w = idx[i0:i1]
        th = math.degrees(float(np.std(d["theta"][w])))
        if mejor is None or th < mejor["th_rms_deg"]:
            x = d["x"][w] * 1e3
            mejor = {"seg": round(seg, 1), "t0_s": round(float(t[i0]), 1), "th_rms_deg": round(th, 3),
                     "x_pm_mm": round(float(np.ptp(x)) / 2, 1), "a_rms": round(float(np.std(d["a"][w])), 2),
                     "a_max": round(float(np.max(np.abs(d["a"][w]))), 2)}
    return mejor


def resumen(ruta, seg=8.0):
    d = leer(ruta)
    t = d["t_ms"] / 1000
    r = {"archivo": str(ruta), "muestras": len(t), "duracion_s": round(float(t[-1] - t[0]), 1),
         "hz": round((len(t) - 1) / max(float(t[-1] - t[0]), 1e-9), 1),
         "omega_max": round(float(np.max(np.abs(d["omega"]))), 2), "x_rango_mm": [
             round(float(d["x"].min()) * 1e3, 1), round(float(d["x"].max()) * 1e3, 1)]}
    if "estado" not in d:
        r["nota"] = "sin columna estado: métricas sobre todo el archivo"
        r["ventana"] = mejor_ventana(d, np.arange(len(t)), min(seg, r["duracion_s"]))
        return r
    est = d["estado"].astype(int)
    dt = np.diff(t, append=t[-1])
    r["tiempo_por_estado_s"] = {ESTADOS[e] if e < len(ESTADOS) else str(e): round(float(dt[est == e].sum()), 1)
                                for e in np.unique(est)}
    bal = tramos(est, BALANCE)
    durs = [float(t[b - 1] - t[a]) for a, b in bal]
    r["balance"] = {"tramos": len(bal), "mas_largo_s": round(max(durs, default=0), 1),
                    "total_s": round(sum(durs), 1)}
    sig = [int(est[b]) for _, b in bal if b < len(est)]
    rescates = sum(1 for (_, b), (a2, _) in zip(bal, bal[1:]) if set(est[b:a2]) <= {SUBIR})
    r["balance"]["rescates_atrapados"] = rescates
    r["balance"]["salidas"] = {ESTADOS[s] if s < len(ESTADOS) else str(s): sig.count(s) for s in set(sig)}
    r["swingups_atrapados"] = sum(1 for a, _ in bal if a > 0 and est[a - 1] == SUBIR)
    idx = np.flatnonzero(est == BALANCE)
    r["ventana"] = mejor_ventana(d, idx, seg) if len(idx) else None
    return r


def imprimir(r, seg):
    print(f"{Path(r['archivo']).name}: {r['muestras']} muestras, {r['duracion_s']} s a {r['hz']} Hz; "
          f"|ω| máx {r['omega_max']} rad/s; x {r['x_rango_mm'][0]}..{r['x_rango_mm'][1]} mm")
    if "tiempo_por_estado_s" in r:
        print("estados (s): " + ", ".join(f"{k} {v}" for k, v in r["tiempo_por_estado_s"].items()))
        b = r["balance"]
        print(f"balance: {b['tramos']} tramos, más largo {b['mas_largo_s']} s, total {b['total_s']} s; "
              f"swing-ups atrapados {r['swingups_atrapados']}; rescates atrapados {b['rescates_atrapados']}; "
              f"salidas {b['salidas']}")
    w = r.get("ventana")
    if w:
        print(f"mejor ventana de {w['seg']:g} s (t={w['t0_s']} s): θ rms {w['th_rms_deg']}°, carro ±{w['x_pm_mm']} mm, "
              f"a rms {w['a_rms']} m/s², a máx {w['a_max']} m/s²")
    else:
        print(f"sin ventana de {seg:g} s balanceando")
    if "nota" in r:
        print(r["nota"])


def cmd_log(a):
    r = resumen(a.archivo, a.ventana)
    print(json.dumps(r, ensure_ascii=False)) if a.json else imprimir(r, a.ventana)


def cmd_lista(a):
    filas = []
    for f in sorted(DATA.glob("*")):
        if f.suffix not in {".csv", ".log"}:
            continue
        try:
            d = leer(f)
            t = d["t_ms"]
            filas.append({"archivo": f.name, "filas": len(t), "duracion_s": round(float(t[-1] - t[0]) / 1000, 1),
                          "estado": "estado" in d})
        except SystemExit as e:
            filas.append({"archivo": f.name, "error": str(e)})
    if a.json:
        print(json.dumps(filas, ensure_ascii=False))
    else:
        for f in filas:
            print(" | ".join(f"{k}: {v}" for k, v in f.items()))


def cmd_params(a):
    sys.path.insert(0, str(AQUI))
    import parametros as p
    vals = {k: round(v, 6) if isinstance(v, float) else v for k, v in vars(p).items()
            if not k.startswith("_") and isinstance(v, (int, float)) and not isinstance(v, bool)}
    if a.json:
        print(json.dumps(vals))
    else:
        print(", ".join(f"{k}={v}" for k, v in vals.items()))


def cmd_check(a):
    ok = True
    for cmd in (["verificar_parametros.py"], ["sil.py", "--check"]):
        res = subprocess.run([sys.executable, *cmd], cwd=AQUI, capture_output=True, text=True)
        print(f"[{'OK' if res.returncode == 0 else 'FALLA'}] {' '.join(cmd)}")
        if res.returncode:
            print((res.stdout + res.stderr).strip()[-1500:])
            ok = False
    ok = check_dashboard() and ok
    sys.exit(0 if ok else 1)


def check_dashboard():
    """Sintaxis del JS de dashboard/index.html con `node --check` (se salta si no hay node)."""
    import re, shutil, tempfile
    if not shutil.which("node"):
        print("[--] dashboard: sin node, no se revisó")
        return True
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", (RAIZ / "dashboard/index.html").read_text(), re.S))
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(js)
    res = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    Path(f.name).unlink()
    print(f"[{'OK' if res.returncode == 0 else 'FALLA'}] dashboard/index.html (node --check)")
    if res.returncode:
        print(res.stderr.strip()[-1500:])
    return res.returncode == 0


def main():
    p = argparse.ArgumentParser(prog="datos.py", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("log", help="métricas de una corrida (log del monitor o CSV)")
    s.add_argument("archivo")
    s.add_argument("--ventana", type=float, default=8.0, help="segundos de la mejor ventana (8 por defecto)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_log)
    s = sub.add_parser("lista", help="archivos de data/ con filas y duración")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_lista)
    s = sub.add_parser("params", help="valores numéricos vigentes de parametros.py")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_params)
    s = sub.add_parser("check", help="verificar_parametros.py + sil.py --check + JS del dashboard")
    s.set_defaults(fn=cmd_check)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
