# Datos de los experimentos

Telemetría cruda del firmware (puerto serie, 50 Hz), tal como salió de la placa.

| Archivo | Experimento | Firmware |
|---|---|---|
| `swingup_1.csv`, `swingup_2.csv`, `swingup_3.csv` | Swing-up desde colgando (`h`, `e`). Línea de debug `s,` del estado SUBIR | Ley de energía `SU_KE 3, SU_AMAX 3, SU_KX 40, SU_KV 2` |
| `balance_lqr_sin_fc.csv` | Balanceo ~20 s, sin compensación de fricción | LQR `Q=[500,20,100,1]` |
| `balance_pid_fc1.5.csv` | Balanceo ~3.4 s tras el swing-up | PID en cascada (ganancias del LQR anterior), `FC_A 1.5` |

En `swingup_*.csv` θ va en grados con 0 arriba; en `balance_*.csv` va en radianes. `a` es la aceleración comandada; en la identificación se usa la aceleración real del carro, derivando `v` (el carro sigue la velocidad comandada salvo en la saturación de 0.6 m/s).

`python python/identificar.py` estima α, β, γ y la fricción seca con estos archivos.
