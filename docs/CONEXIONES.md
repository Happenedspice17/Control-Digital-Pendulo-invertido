# Conexiones — Mecánicas y Eléctricas

## Idea clave

- **Motor a pasos (NEMA 17):** fijo en un **extremo del riel**; mueve el carro con la correa. Es el **actuador**.
- **Encoder:** montado **sobre el carro**; su eje **es el pivote del péndulo**. Solo **mide** el ángulo θ. No mueve nada.
- La placa lee θ (encoder) → calcula LQR → mueve el carro (stepper) para mantener el péndulo arriba.

---

## 1. Mecánica

### Vista frontal (todo el sistema)

```
                              péndulo (varilla)
                                   │
                                   │  θ
                                   │
                              ┌────●────┐  ● = eje encoder = pivote
                              │  CARRO  │
  [SW-IZQ]                    └─┬─────┬─┘                    [SW-DER]
 ══╪════════════════════════════╧═════╧═══════════════════════╪══ riel
   │                               ║ clamp                    │
 ┌─┴──┐  ═══════════════════════════╩══════════════════════ ┌─┴──┐
 │NEMA│◄──────────── correa GT2 (lazo cerrado) ───────────► │POLEA│
 │ 17 │  ══════════════════════════════════════════════════ │LOCA │
 └────┘  polea GT2 20T                                      └─────┘
 extremo izq.                                               extremo der.
```

### Vista lateral del carro (cómo va el encoder)

```
        atrás (perfil)                 frente
                    ┌──────────┐ ┌─┐
       [ENCODER θ]──┤  CARRO   ├─┤C├══ varilla (sube y baja por delante del eje)
        cuerpo atrás│  placa   │ │U│
        del carro   │          │ │B│   C/U/B = cubo impreso, abraza el eje Ø6
                    │          │ └─┘           del encoder y la varilla
     ruedas V ──────┤          │
   ═══ perfil 2020 ═╧══════════╧═══
        correa y clamp bajo el perfil
```

Sin ejes, rodamientos ni acoples: el encoder θ se atornilla por su cara al carro y la varilla va sujeta a su eje con el cubo. El rodamiento del encoder carga el péndulo (bien hasta ~150 g, incluye la varilla de husillo Z).

El encoder x es la polea loca: soporte en el extremo derecho, cuerpo atrás, polea GT2 20T en su eje de 6 mm.

### Reglas de montaje
1. El eje del péndulo debe ser **perpendicular al riel** (el péndulo oscila en el plano del movimiento).
2. Varilla **perpendicular** al eje del encoder.
3. El péndulo debe girar **libre 360°** sin chocar con la correa ni el riel.
4. Correa tensa, sin juego, pero sin exagerar: la tensión la carga el rodamiento del encoder x.
5. Switches a unos cm antes de los topes físicos.

---

## 2. Eléctrica

```
  220/110 VAC
      │
 [Interruptor + fusible]
      │
 ┌────┴─────┐        [PARO EMERGENCIA NC]
 │ FUENTE   │ +24V ───────────o o──────────┐
 │ 24V 5A   │ GND ─────────────────────┐   │
 └──────────┘                          │   │
                            ┌──────────┴───┴───────────────────────────┐
                            │   PLACA CREALITY 4.2.2   (entrada 24V)   │
                            │                                          │
  NEMA 17 ◄═══ 4 hilos ═════╡ X  (motor)                               │
                            │                                          │
  SW izq (NC) ── 2 hilos ───╡ X-STOP   señal + GND           (PA5)     │
                            │                                          │
  ENCODER  blanco A ────────╡ Y-STOP   señal                 (PA6)     │
           negro GND ───────╡ Y-STOP   GND                             │
           verde  B ────────╡ Z-STOP   señal                 (PA7)     │
           rojo  Vcc ───────╡ BLTouch  5V                              │
           malla ───────────╡ GND (solo en este extremo)               │
                            │                                          │
  SW der (NC) ── 2 hilos ───╡ BLTouch  IN + GND              (PB1)     │
                            │                                          │
  ENCODER X blanco A ───────╡ Filamento señal               (PA4)     │
            verde  B ───────╡ BL_T IN                      (PB0)     │
            rojo  Vcc ──────╡ Filamento 5V                            │
            negro GND ──────╡ Filamento GND                           │
                            │                                          │
  PC / Python ◄── USB ──────╡ micro-USB                                │
                            └──────────────────────────────────────────┘
       No usar: HOTEND, CAMA, termistores, pantalla.
```

### Detalle de conectores

| Dispositivo | Cable | Conector placa | Pin |
|---|---|---|---|
| NEMA 17 | 4 hilos (2 bobinas) | X | — |
| Encoder | Rojo (Vcc) | BL_T V, 5 V (unido con el encoder x) | — |
| Encoder | Negro (GND) | J1 G (unido con el encoder x) | — |
| Encoder | Blanco (A) | BL_T OUT (`TH_EXTI 1`) · Y-STOP señal (`TH_EXTI 0`) | PB1 · PA6 |
| Encoder | Verde (B) | EXP1 pin 5 (`TH_EXTI 1`) · Z-STOP señal (`TH_EXTI 0`) | PB14 · PA7 |
| Encoder | Malla | GND placa | — |
| Encoder x | Rojo (Vcc) | BL_T V (unido con el encoder θ) | — |
| Encoder x | Negro (GND) | J1 G | — |
| Encoder x | Blanco (A) | J1 S | PA4 |
| Encoder x | Verde (B) | BL_T IN | PB0 |
| Encoder x | Malla | GND placa | — |
| Switch izq. | NC + COM | X-STOP señal + GND | PA5 |
| Switch der. | *(opcional)* NC + COM | BLTouch IN + GND | PB1 — `USAR_LIM_DER 1` |
| Paro emergencia | NC en serie | +24 V de fuente | — |

Los rojos de los dos encoders se unen y van a `BL_T` V (5 V). Los negros se unen y van a `J1` G. **`J1` V da 3.3 V, no 5 V: no sirve para los encoders.** En `BL_T` (G V IN G OUT) van V → rojos, IN → B del encoder x y G → malla. Según el esquemático (J8): pin 1 OUT = PB1, 2 G, 3 IN = PB0, 4 V = 5 V, 5 G, todos directos al MCU. IN y OUT llevan el nombre desde el lado del BLTouch: IN es la entrada del servo (PB0) y OUT su salida (PB1). OUT queda libre para un switch derecho.

### Verificaciones antes de energizar
1. Encoder alimentado, **A y B desconectados**: medir A→GND girando el eje. No debe haber 5 V fijos (colector abierto). Si hay 5 V fijos → divisor 10k/20k.
2. Señal Y-STOP / Z-STOP sin nada conectado ≈ 3.3 V.
   Encoder x: PB0 **no tolera 5 V**; repetir la prueba 1 con este encoder antes de conectarlo.
3. Motor: medir continuidad para identificar pares de bobina (≈ 1–3 Ω).
4. Polaridad de 24 V en la placa.

---

## 3. ESP32 (dashboard WiFi)

Se conecta al **conector de la pantalla** (EXP1, 10 pines, USART3). La pantalla de la Ender 3 V2 se desconecta. Es opcional: el mismo dashboard corre en la PC por el cable USB (ver `esp32/README.md`).

> **No alimentar el ESP32 del pin 10.** Probado: con el ESP32 en el 5 V de la placa el encoder θ perdió ~13° al columpiar el péndulo a mano (los picos de corriente del WiFi bajan el 5 V que comparten). Alimentarlo con su propio cargador USB y conectar solo GND, pin 3 y pin 4.

```
 EXP1 pin 9  (GND) ────────────────► ESP32 GND
 EXP1 pin 3  (TX placa, PB10) ─────► ESP32 GPIO16 (RX2)
 EXP1 pin 4  (RX placa, PB11) ◄───── ESP32 GPIO17 (TX2)
```

| ESP32 DevKit | EXP1 | Nota |
|---|---|---|
| GPIO16 (RX2) | pin 3 — TX PB10 | Cruzado: TX → RX |
| GPIO17 (TX2) | pin 4 — RX PB11 | |
| GND | pin 9 | Tierra común |
| USB | — | Cargador propio; **no** el pin 10 (ver aviso) |

- Ambos trabajan a 3.3 V: conexión directa, sin adaptador de nivel.
- El 5 V de la placa sale de un regulador conmutado (la bobina "100" cerca de la entrada de 24 V). Alimentaba la pantalla DWIN, que consume parecido a un ESP32, así que aguanta el ESP32 y los dos encoders.
- Ese 5 V solo existe con los 24 V encendidos: al presionar el paro también se apaga el dashboard. Si lo quieres encendido con el paro presionado, alimenta el ESP32 con un buck desde la fuente, antes del paro.
- Pin 1 de EXP1: ▲ en la carcasa / isla cuadrada por detrás. Con 24 V encendidos verifica que el pin 10 dé ≈ 5 V y que el pin 9 tenga continuidad con el − de 24 V antes de conectar.
