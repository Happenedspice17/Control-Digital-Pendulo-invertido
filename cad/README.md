# CAD del péndulo invertido (CadQuery)

Todo paramétrico en `params.py`. Ejes: x a lo largo del riel, y al frente (operador), z arriba; z=0 es la cara superior del tablón, y=+10 su canto frontal (al ras de la cara frontal del 2020).

```bash
pip install cadquery matplotlib pillow
python cad/check.py    # interferencias + recorrido + holguras + masas (sale con código 1 si hay choques)
python cad/export.py   # cad/out/step/*.step y cad/out/stl/*.stl (ya orientados para imprimir)
python cad/render.py   # cad/out/img/*.png (sin GPU)
```

Archivos: `params.py` (números), `geo.py` (primitivas), `hardware.py` (lo comprado, simplificado), `parts.py` (piezas impresas), `assembly.py` (arma todo), `check.py`, `export.py`, `render.py`.

## Piezas impresas (STL en `out/stl/`)

| Pieza | Cant. | Orientación en la cama | Notas |
|---|---|---|---|
| `carro` | 1 | plana, cara inferior (la del patín) abajo | placa + sillín/soporte del encoder + placa frontal Ø20.2 |
| `pinza_bandera` | 1 | de lado (una cara en x abajo) | mordaza dentada GT2 inferior + pierna + pie que acciona el switch |
| `cubo` | 1 | de pie, extremo del alojamiento de varilla abajo | abrazadera al eje Ø6 + abrazadera a la varilla |
| `soporte_motor` | 1 | plano, base abajo | placa Ø22.4 + barrenos a 31 mm; sirve motor de 34 y de 48 mm; va en el extremo izquierdo y SOBRESALE del tablón (solo 2 pijas donde hay madera, el resto lo sostienen 2 tuercas T al 2020) |
| `soporte_loca` | 1 | plano, base abajo | ranura M5 + tensor M3; extremo derecho, también sobresale del tablón |
| `fc_der`, `fc_izq` | 1+1 | planos, repisa abajo | soporte de switch + tope mecánico (espejo uno del otro) |
| `escuadra` | 2 | plana, base abajo | patas bajas al tablón y a la ranura trasera |

Ajustes: PETG (o PLA), boquilla 0.4, capa 0.2, 3–4 perímetros (≥ 1.2 mm), relleno 30–40 % gyroid, sin soportes (los barrenos grandes horizontales llevan remate en gota; hay puentes de < 16 mm). Cama máxima usada: 54 × 49 mm. Recorrido (valores por defecto): 191 mm entre disparos de switch (±95.5) y 202 mm entre topes (±101); `check.py` falla si el recorrido entre switches es < 190 mm. Con `PERFIL_L=310` el recorrido es el mismo. Imprimir primero el `cubo` y probar que entra en el eje Ø6 y en la varilla; si queda apretado/flojo, cambiar `EJE_ENC_BORE`/`VARILLA_BORE` en `params.py`.

## Tornillería por pieza

| Pieza | Tornillería |
|---|---|
| `carro` | 4× M3×6 al patín (verificar profundidad de rosca del patín); 3× M3×8 al encoder (cabezas ahogadas) |
| `pinza_bandera` + `carro` | 2× M3×10 desde abajo + 2 tuercas M3 (en el bolsillo hexagonal de arriba) |
| `cubo` | 1× M3×8 + tuerca (eje), 2× M3×8 + 2 tuercas (varilla) |
| `soporte_motor` | 4× M3×8 al motor, 2× M3×10 + 2 tuercas T (ranura trasera), 3 pijas Ø3.5×16 al tablón |
| `soporte_loca` | 2× M3×10 + 2 tuercas T (cerca del extremo del perfil), 2 pijas, perno M5×35 + tuerca M5 (mejor autofrenante) + separador de 7.2 mm (arandelas M5), tensor M3×20 + tuerca M3 |
| `fc_der` / `fc_izq` | 2× M3×10 + 2 tuercas T c/u; 2× M2×8 autorroscante (switch) c/u |
| `escuadra` (×2) | 2× M3×10 + 2 tuercas T, 2 pijas c/u |
| Riel MGN12 al 2020 | M3×8 + tuercas T en la ranura superior (mínimo 6, a pasos de 50 mm) |

Opción por abajo del tablón: taladrar Ø3.4 en el tablón y fijar el 2020 a la ranura inferior con M3 + tuerca T (avellanar abajo); sirve en lugar de, o además de, las escuadras.

## Orden de armado

1. Deslizar las tuercas T en las ranuras del 2020 (trasera: 12, superior: 6) **antes** de montar nada en los extremos.
2. Atornillar riel (arriba) y, sueltos, escuadras, `soporte_motor`, `soporte_loca` y `fc_*` (ranura trasera). Colocar el 2020 sobre el tablón con su cara frontal al ras del canto frontal (y=+10), marcar y fijar pijas, apretar tuercas T.
3. Patín sobre el riel (por el extremo), `carro` al patín con 4× M3×6. **Antes** de instalar el encoder.
4. Motor + polea motriz en `soporte_motor`; perno M5 + polea loca + separador en `soporte_loca` (ranura al centro).
5. Correa abierta (≈ 630 mm (línea de paso; 314 dientes); medir con la real): por los dos lados de la polea, puntas en la `pinza_bandera` (dientes hacia arriba) apretada contra la lengüeta del `carro`; tensar con el M3 de la loca.
6. Encoder al `carro` (3× M3), cubo en el eje (tornillo M3), varilla en el cubo.
7. Switches (NC) en `fc_*`; ajustar la posición de cada soporte en x deslizándolo en la ranura.

## Medidas que el usuario DEBE verificar con calibrador (cambiar en `params.py`)

| Medida | Parámetro (defecto) |
|---|---|
| Largo del perfil 2020 (debe ser ≥ 300) | `PERFIL_L` (330) |
| Abertura/labio de la ranura y alto de la tuerca T | `RANURA_ABERT` (6.2), `RANURA_LABIO` (1.8) |
| Riel: largo; patín: largo, ancho, altura total y luz inferior | `RIEL_L`, `PATIN_L`, `PATIN_W`, `PATIN_H_TOT` (13), `PATIN_BAJO` (3.0) |
| Motor: cuerpo (34 / 48), resalte Ø22×2, eje Ø5×24 | `MOTOR_L`, `MOTOR_BOSS_D/H`, `MOTOR_EJE_D/L` |
| Polea GT2: Ø dientes, ancho de bridas/cubo (posición del diente respecto al borde) | `POL_DIENTES_D` (12.2), `POL_BRIDA_D`, `Y_CORREA` |
| Correa: espesor (define la altura del eje de poleas) y ancho | `CORREA_T` (1.4), `CORREA_W` (6) |
| Polea loca: diámetro del eje (perno) y ancho total | `LOCA_BORE` (5), `LOCA_ANCHO` (9) |
| Encoder: Ø, largo, resalte Ø20×5, eje Ø6×13, círculo de barrenos Ø30 y su ángulo | `ENC_D`, `ENC_L`, `ENC_BOSS_D/H`, `ENC_EJE_D/L`, `ENC_BARR_D` (ángulos en `parts.carro`: 90/210/330°) |
| Varilla: Ø y largo | `VARILLA_D` (6), `VARILLA_L` (300) |
| Switch: cuerpo, barrenos y **cuánto antes de su cara dispara la palanca** | `SW_L/W/T`, `SW_BARR_D/SEP`, `SW_PALANCA_DISP` (6) |
| Tablón: espesor y largo (≥ 300 para esta disposición) | `TABLON_T` (18), `TABLON_X` |
| Tuerca M3 (entre caras/alto), cabeza M3 | `TUERCA_AF`, `TUERCA_H`, `M3_CAB_D` |

**Sargentos:** colocarlos en los costados o por detrás del tablón (nunca en el canto frontal), fuera de la franja y ≈ 14–33 mm delante del canto donde gira el péndulo; el brazo del sargento no debe invadir ese plano en ningún punto de los 360°. Además los soportes de motor y de polea loca sobresalen del tablón en x (el motor hasta x≈-167): dejar libre el espacio, y no apoyar nada bajo esa parte del tablón que los toque.

## Limitaciones conocidas

- Tornillos, tuercas T y cables no se modelan (el chequeo de choques es de piezas sólidas; las cabezas M3 sobresalen ≤ 0.6 mm).
- La palanca del switch no está modelada: se asume que dispara `SW_PALANCA_DISP` mm antes de su cara y que tolera el sobrerrecorrido hasta el tope.
- La masa es una estimación (piel de 1.2 mm + 30 % de relleno); no hay análisis de rigidez/FEM.
- Sin cajas para la Creality ni el ESP32 (opcional, no hecho).
