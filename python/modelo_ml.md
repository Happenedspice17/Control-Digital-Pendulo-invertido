# Modelo de dinámica del péndulo (física + red neuronal)

Generado por `python/modelo_ml.py`. θ̈ = α·sin θ − β·cos θ·a − γ·θ̇ − c·sign(θ̇) + red(sin θ, cos θ, θ̇, a).

## Parámetros físicos (todos los datos)

| α [1/s²] | β [1/m] | γ [1/s] | c [rad/s²] | l = g/α [mm] |
|---|---|---|---|---|
| 84.47 | 8.575 | 0.281 | 2.128 | 116.1 |

En el firmware: `ALPHA_P` 84.46, `BETA_P` 8.61.

## Validación dejando cada tramo fuera

R² de θ̈ en un paso y error RMS de θ simulando 0.2 s en lazo abierto con la a medida.

| Tramo | Muestras | R² física | R² física+red | θ err física [°] | θ err física+red [°] |
|---|---|---|---|---|---|
| balance_lqr_sin_fc.csv#0 | 1009 | -1.057 | -1.055 | 2.50 | 2.65 |
| balance_pid_fc1.5.csv#0 | 164 | 0.942 | 0.943 | 1.22 | 1.22 |
| swingup_1.csv#0 | 96 | 0.999 | 0.999 | 1.53 | 1.85 |
| swingup_2.csv#0 | 95 | 0.998 | 0.998 | 1.62 | 2.23 |
| swingup_3.csv#0 | 95 | 0.999 | 0.997 | 1.65 | 2.53 |
| **mediana** | | **0.998** | **0.997** | **1.62** | **2.23** |

## Conclusión

La red cambia el error -37 % (negativo = peor): la física identificada ya explica los datos; con más datos variados (golpes, onda cuadrada, swing-ups) puede cambiar.

Archivos: balance_lqr_sin_fc.csv, balance_pid_fc1.5.csv, swingup_1.csv, swingup_2.csv, swingup_3.csv. Tramos: 5.
