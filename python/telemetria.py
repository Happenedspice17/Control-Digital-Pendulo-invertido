"""Captura de telemetría desde la placa (comando 't') y gráfica.

    python telemetria.py /dev/ttyUSB0 20     # puerto, segundos  (Windows: COM5)
Guarda telemetria.csv: t_ms, x, v, theta, omega, a, x_ref, estado, dpasos_mm
"""
import sys, time
from pathlib import Path
import numpy as np
import serial
import matplotlib.pyplot as plt

puerto = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 20

d = []
with serial.Serial(puerto, 460800, timeout=0.5) as sp:
    sp.reset_input_buffer()
    sp.write(b"t1\n")
    t0 = time.time()
    while time.time() - t0 < dur:
        l = sp.readline().decode(errors="ignore").strip()
        if not l or l.startswith("#"):
            continue
        try:
            v = [float(c) for c in l.split(",")]
        except ValueError:
            continue
        if len(v) >= 9:
            v = v[:9]
            d.append(v)
    sp.write(b"t0\n")

d = np.array(d)
if d.size == 0:
    sys.exit("No llegó telemetría. Revisa el puerto y que la placa esté encendida.")
out = Path(__file__).resolve().parent / "telemetria.csv"
np.savetxt(out, d, delimiter=",", header="t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm", comments="")
print(f"{len(d)} muestras en {out}")

t = (d[:, 0] - d[0, 0]) / 1000
fig, ax = plt.subplots(3, 1, sharex=True, figsize=(8, 7), num="Telemetría")
ax[0].plot(t, d[:, 1], label="x"); ax[0].plot(t, d[:, 6], "--", label="x_ref"); ax[0].set_ylabel("x [m]"); ax[0].legend()
ax[1].plot(t, np.rad2deg(d[:, 3])); ax[1].set_ylabel("θ [°]")
ax[2].step(t, d[:, 5], where="post"); ax[2].set_ylabel("a [m/s²]"); ax[2].set_xlabel("t [s]")
for a in ax: a.grid(True)
fig.tight_layout()
plt.show()
