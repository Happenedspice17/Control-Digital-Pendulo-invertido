# BOM final — Péndulo invertido sobre carro

Configuración elegida: **Creality 4.2.2 + NEMA 17 (Ender 42-34 o LDO Super Speedy) + encoder 600 PPR + MGN12 sobre 2020 + ESP32 (dashboard WiFi)**.
Precios aproximados en MXN (solo lo que hay que comprar). Comparativa de alternativas: [`BOM_opciones.md`](BOM_opciones.md).

## 1. Electrónica y control

| # | Componente | Especificación | Cant. | Estado | Precio aprox. |
|---|---|---|---|---|---|
| 1 | Placa Creality 4.2.2 | STM32F103RET6, drivers integrados (1/16) | 1 | ✅ Disponible | — |
| 2 | Motor a pasos NEMA 17 | 1.8°, ≥ 0.4 N·m | 1 | ✅ Disponible | — |
| 3 | Fuente 24 V | ≥ 5 A (la de la Ender 3 V2) | 1 | ✅ Disponible | — |
| 4 | Finales de carrera | Microswitch tipo KW11, cableado NC a GND | 2 | ✅ Disponible (confirmar) | — |
| 5 | **Encoder incremental** | **E38S6G5-600B-G24N**, 600 PPR, NPN colector abierto, 5–24 V, eje 6 mm | 1 | ✅ Disponible | — |
| 6 | ESP32 DevKit V1 | WROOM-32, 38 pines | 1 | ✅ Disponible | — |
| 7 | Convertidor buck | LM2596, 24 V → 5 V (alimenta ESP32) | 1 | 🛒 Comprar | $50 |
| 8 | Tarjeta microSD | ≤ 32 GB, FAT32 (flashear la Creality) | 1 | 🛒 Si no hay | $100 |
| 9 | ST-Link V2 *(opcional)* | Programar/depurar por SWD | 1 | 🛒 Opcional | $150 |

## 2. Mecánica

| # | Componente | Especificación | Cant. | Estado | Precio aprox. |
|---|---|---|---|---|---|
| 10 | Perfil 2020 V-slot | Travesaño X de la Ender 3 V2, desmontado (~330 mm) | 1 | ✅ Disponible | — |
| 11 | Riel lineal + patín | MGN12 300 mm + MGN12H, sobre la cara superior del 2020 | 1 | ✅ Disponible | — |
| 12 | Tuercas T M3 (2020) | 6 riel + 12 ranura trasera | 18 | ✅ Disponible (contar) | — |
| 13 | Correa GT2 6 mm | Abierta, ≈ 630 mm (la del eje X de la Ender) | 1 | ✅ Disponible | — |
| 14 | Polea motriz GT2 20T | Bore 5 mm (la del motor X; el LDO necesita una suelta) | 1 | ✅ / 🛒 $40 | — |
| 15 | Polea loca GT2 20T | La del tensor X de la Ender, sobre perno M5×35 | 1 | ✅ Disponible | — |
| 16 | Varilla del péndulo | Aluminio o carbono Ø6 × 300 mm, **directa al eje del encoder** | 1 | 🛒 Comprar | $60 |
| 17 | Piezas impresas | `cad/out/stl/`: carro, pinza_bandera, cubo, soporte_motor, soporte_loca, fc_izq, fc_der, 2× escuadra (PETG, ~80 g) | 1 juego | ✅ Imprimir | — |
| 18 | Tablón de madera | 300 × 100 mm, al borde de la mesa | 1 | ✅ Disponible | — |
| 19 | Sargentos / prensas C | Sujetan el tablón a la mesa (por los costados o atrás) | 2 | ✅ / 🛒 $120 | — |
| 20 | Tornillería | M3×6/8/10/20, tuercas M3, M5×35 + tuerca, M2×8, pijas Ø3.5×16 (detalle en [`cad/README.md`](../cad/README.md)) | kit | ✅ / 🛒 $80 | — |

## 3. Cableado y seguridad

| # | Componente | Especificación | Cant. | Estado | Precio aprox. |
|---|---|---|---|---|---|
| 21 | Paro de emergencia | Hongo NC, 22 mm, corta +24 V | 1 | 🛒 Comprar | $80 |
| 22 | Interruptor de entrada | Con fusible (IEC C14 o basculante) | 1 | 🛒 Si la fuente no trae | $50 |
| 23 | Conectores JST-XH 2.54 | 2 y 3 pines (endstops, encoder a la placa) | kit | 🛒 Comprar | $60 |
| 24 | Cables Dupont | H-H / H-M (ESP32 ↔ placa) | 10 | 🛒 Comprar | $30 |
| 25 | Cable | AWG 18 (24 V), AWG 24 (señales) | 2 m c/u | ✅ / 🛒 | $40 |
| 26 | Termofil y cinchos | Varios | — | ✅ / 🛒 | $30 |

## 4. Resumen de compra

Indispensable: varilla (16), buck (7), paro de emergencia (21), conectores y Dupont (23, 24) ≈ **$280 MXN**. El resto depende de lo que falte en casa (microSD, sargentos, tornillería, polea suelta para el LDO).

## 5. Herramientas

Multímetro, cautín y estaño, desarmadores, llaves Allen, calibrador, impresora 3D, Loctite 243 (prisioneros de poleas y acople).

## 6. Notas

- **Encoder:** verificar que la salida es colector abierto (A sin 5 V fijos con el encoder alimentado). Conexión en [`CONEXIONES.md`](CONEXIONES.md).
- **Pivote:** la varilla va directa al eje Ø6 del encoder con el `cubo` impreso (sin baleros ni acople): mínima fricción y sin juego torsional. Mantener el péndulo < 100 g.
- **Motor:** el soporte sirve para ambos NEMA 17. La placa 4.2.2 entrega ~1 A por fase, así que el LDO Super Speedy (2.8 A) no rinde más que el de la Ender en esta placa.
- **Recorrido:** ±95 mm entre switches; el firmware usa ±90 mm (`X_SUAVE`).
- Medir la varilla final (masa y largo) y actualizar `matlab/parametros.m`.
