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
            verde  B ───────╡ BLTouch  servo                (PB0)     │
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
| Encoder | Rojo (Vcc) | BLTouch 5V | — |
| Encoder | Negro (GND) | Y-STOP GND | — |
| Encoder | Blanco (A) | Y-STOP señal | PA6 |
| Encoder | Verde (B) | Z-STOP señal | PA7 |
| Encoder | Malla | GND placa | — |
| Encoder x | Rojo (Vcc) | VGS V (3 pines junto a X-) | — |
| Encoder x | Negro (GND) | VGS G | — |
| Encoder x | Blanco (A) | VGS S | PA4 |
| Encoder x | Verde (B) | BLTouch servo | PB0 |
| Encoder x | Malla | GND placa | — |
| Switch izq. | NC + COM | X-STOP señal + GND | PA5 |
| Switch der. | NC + COM | BLTouch IN + GND | PB1 |
| Paro emergencia | NC en serie | +24 V de fuente | — |

El conector `BL_T` (G V IN G OUT) lo comparten 3 dispositivos: V → encoder θ, IN + G → switch der., OUT → encoder x B, G → malla del encoder x. Arma una sola carcasa JST-XH de 5 pines con esos hilos.

### Verificaciones antes de energizar
1. Encoder alimentado, **A y B desconectados**: medir A→GND girando el eje. No debe haber 5 V fijos (colector abierto). Si hay 5 V fijos → divisor 10k/20k.
2. Señal Y-STOP / Z-STOP sin nada conectado ≈ 3.3 V.
   Encoder x: PB0 **no tolera 5 V**; repetir la prueba 1 con este encoder antes de conectarlo.
3. Motor: medir continuidad para identificar pares de bobina (≈ 1–3 Ω).
4. Polaridad de 24 V en la placa.

---

## 3. ESP32 (dashboard WiFi)

Se conecta al **conector de la pantalla** (EXP1, 10 pines, USART3). La pantalla de la Ender 3 V2 se desconecta. El ESP32 se alimenta del mismo conector: no hace falta buck.

```
 EXP1 pin 10 (5 V) ────────────────► ESP32 VIN
 EXP1 pin 9  (GND) ────────────────► ESP32 GND
 EXP1 pin 3  (TX placa, PB10) ─────► ESP32 GPIO16 (RX2)
 EXP1 pin 4  (RX placa, PB11) ◄───── ESP32 GPIO17 (TX2)
```

| ESP32 DevKit | EXP1 | Nota |
|---|---|---|
| GPIO16 (RX2) | pin 3 — TX PB10 | Cruzado: TX → RX |
| GPIO17 (TX2) | pin 4 — RX PB11 | |
| GND | pin 9 | Tierra común |
| VIN | pin 10 — 5 V | El mismo pin que alimentaba la pantalla DWIN |

- Ambos trabajan a 3.3 V: conexión directa, sin adaptador de nivel.
- El 5 V de la placa sale de un regulador conmutado (la bobina "100" cerca de la entrada de 24 V). Alimentaba la pantalla DWIN, que consume parecido a un ESP32, así que aguanta el ESP32 y los dos encoders.
- Ese 5 V solo existe con los 24 V encendidos: al presionar el paro también se apaga el dashboard. Si lo quieres encendido con el paro presionado, alimenta el ESP32 con un buck desde la fuente, antes del paro.
- Pin 1 de EXP1: ▲ en la carcasa / isla cuadrada por detrás. Con 24 V encendidos verifica que el pin 10 dé ≈ 5 V y que el pin 9 tenga continuidad con el − de 24 V antes de conectar.
