# Conexiones — Mecánicas y Eléctricas

## Idea clave

- **Motor a pasos (NEMA 17):** fijo en un **extremo del perfil**; mueve el carro con la correa. Es el **actuador**.
- **Encoder:** montado **sobre el carro**; su eje **es el pivote del péndulo**. Solo **mide** el ángulo θ. No mueve nada.
- La placa lee θ (encoder) → levanta el péndulo (swing-up) → lo mantiene arriba (LQR / polos / PID) moviendo el carro.

---

## 1. Mecánica

Modelo paramétrico, STL/STEP, tornillería y orden de armado en [`cad/README.md`](../cad/README.md).

![Ensamble](../cad/out/img/iso.png)
![Carro](../cad/out/img/carro_iso.png)

- Perfil 2020 acostado sobre el tablón, al ras del canto frontal; riel MGN12 encima.
- Correa en un plano vertical **detrás** del perfil; motor en el extremo izquierdo, polea loca con tensor en el derecho (ambos sobresalen del tablón).
- El encoder va sobre el carro con el eje hacia el frente; el péndulo gira por delante del canto del tablón/mesa y cuelga libre.
- Tablón sujeto al borde de la mesa con sargentos por los costados o atrás.

### Reglas de montaje
1. Eje del encoder **perpendicular al riel**.
2. El péndulo debe girar **libre 360°** en todo el recorrido (verificado en `cad/check.py`; comprobar a mano antes de energizar).
3. Correa tensa, sin juego: el juego entre correa y carro = error en x.
4. Ajustar cada soporte de switch para que dispare unos mm antes del tope.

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
  PC / MATLAB ◄── USB ──────╡ micro-USB                                │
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
| Switch izq. | NC + COM | X-STOP señal + GND | PA5 |
| Switch der. | NC + COM | BLTouch IN + GND | PB1 |
| Paro emergencia | NC en serie | +24 V de fuente | — |

### Verificaciones antes de energizar
1. Encoder alimentado, **A y B desconectados**: medir A→GND girando el eje. No debe haber 5 V fijos (colector abierto). Si hay 5 V fijos → divisor 10k/20k.
2. Señal Y-STOP / Z-STOP sin nada conectado ≈ 3.3 V.
3. Motor: medir continuidad para identificar pares de bobina (≈ 1–3 Ω).
4. Polaridad de 24 V en la placa.

---

## 3. ESP32 (dashboard WiFi)

Se conecta al **conector de la pantalla** de la placa (USART3). La pantalla de la Ender 3 V2 se desconecta.

```
 Fuente 24V ──► [Buck LM2596 → 5V] ──► ESP32 VIN (5V)
                                       ESP32 GND ──────────► GND placa (común)

 ESP32 GPIO16 (RX2) ◄───────────── TX placa  (PB10)  ┐
 ESP32 GPIO17 (TX2) ──────────────► RX placa (PB11)  ┘ conector de pantalla
```

| ESP32 DevKit | Placa 4.2.2 (conector pantalla) | Nota |
|---|---|---|
| GPIO16 (RX2) | TX — PB10 | Cruzado: TX → RX |
| GPIO17 (TX2) | RX — PB11 | |
| GND | GND | Obligatorio, tierra común |
| VIN | — | 5 V del buck, **no** del conector de la placa |

- Ambos trabajan a 3.3 V: conexión directa, sin adaptador de nivel.
- **No** conectar el pin de 5 V del conector de pantalla al ESP32 (el regulador de la placa no está pensado para los picos de WiFi).
- Alimentar el buck desde la misma fuente de 24 V, **antes** del paro de emergencia: así el dashboard sigue encendido al presionar el paro.
- **Verificar** el orden de pines del conector de pantalla contra el esquemático de la 4.2.2 / Marlin (`pins_CREALITY_V4.h`, `LCD_SERIAL_PORT 3`). Con el firmware corriendo y la telemetría activa, el pin TX (PB10) mide ≈ 3.3 V en reposo.
