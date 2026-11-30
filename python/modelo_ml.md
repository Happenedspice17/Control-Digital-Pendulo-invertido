# Modelo de dinámica del péndulo (física + red neuronal)

Generado por `python/modelo_ml.py`. θ̈ = α·sin θ − β·cos θ·a − γ·θ̇ − c·sign(θ̇) + red(sin θ, cos θ, θ̇, a).

## Parámetros físicos (todos los datos)

| α [1/s²] | β [1/m] | γ [1/s] | c [rad/s²] | l = g/α [mm] |
|---|---|---|---|---|
| 88.76 | 8.543 | 0.358 | 1.432 | 110.5 |

En el firmware: `ALPHA_P` 84.46, `BETA_P` 8.61.

## Validación dejando cada tramo fuera

R² de θ̈ en un paso y error RMS de θ simulando 0.2 s en lazo abierto con la a medida.

| Tramo | Muestras | R² física | R² física+red | θ err física [°] | θ err física+red [°] |
|---|---|---|---|---|---|
| device-monitor-261129-181032.log#0 | 87 | 0.998 | 0.999 | 2.48 | 1.50 |
| device-monitor-261129-181032.log#1 | 88 | 0.998 | 0.999 | 2.81 | 1.84 |
| device-monitor-261129-181032.log#2 | 88 | 0.998 | 0.999 | 2.80 | 1.89 |
| device-monitor-261129-181032.log#3 | 88 | 0.998 | 0.999 | 2.71 | 2.23 |
| device-monitor-261129-181032.log#4 | 494 | 0.896 | 0.904 | 2.73 | 1.16 |
| device-monitor-261129-181032.log#5 | 373 | 0.899 | 0.909 | 2.63 | 0.88 |
| device-monitor-261129-181032.log#6 | 448 | 0.917 | 0.922 | 3.04 | 1.53 |
| device-monitor-261129-181032.log#7 | 3854 | 0.795 | 0.792 | 3.45 | 2.47 |
| **mediana** | | **0.958** | **0.960** | **2.76** | **1.68** |

## Conclusión

La red reduce el error de simulación 39 %: hay dinámica que la física no captura y vale la pena usar el modelo con red en el simulador.

Archivos: device-monitor-261129-181032.log. Tramos: 8.
