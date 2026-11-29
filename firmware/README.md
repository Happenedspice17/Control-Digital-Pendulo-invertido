# Firmware — Creality 4.2.2 (STM32F103RCT6)

Esta placa trae el **RCT6** (48 KB de RAM), no el RET6. `platformio.ini` ya está en `genericSTM32F103RC`: si lo compilas como RE, la pila queda fuera de la RAM y la placa no arranca.

Control discreto (500 Hz, PID en cascada o LQR: `CONTROL_PID` en `gains.h`) del péndulo invertido sobre carro con motor a pasos.
Entrada de control = **aceleración del carro**; el firmware la integra a velocidad → frecuencia de pasos.

```
python/parametros.py ──► python/diseno_lqr.py ──► firmware/include/gains.h ──► placa
```

## Cableado

| Función | Conector placa | Pin MCU | Nota |
|---|---|---|---|
| Motor carro | **X** | PC2 STEP / PB9 DIR / PC3 EN | Driver integrado, 1/16 µpaso |
| Encoder θ A | **BL_T** OUT | PB1 — EXTI | `TH_EXTI 1` (por defecto): sin filtro RC |
| Encoder θ B | **EXP1** pin 5 | PB14 — EXTI | |
| *(alternativa)* Encoder θ A / B | **Y-** / **Z-** (señal) | PA6 / PA7 — TIM3 | `TH_EXTI 0`, solo si quitas C12 y C13 |
| Encoder x A | **J1** S (3 pines, atrás `VGS`) | PA4 — EXTI | Cuadratura x4 por interrupciones |
| Encoder x B | **BL_T** IN | PB0 — EXTI | En `BL_T`: IN = PB0, OUT = PB1 (nombres desde el BLTouch) |
| V+ de los 2 encoders | **BL_T** V (5 V) | — | `J1` V da 3.3 V: no alcanza |
| GND de los 2 encoders | **J1** G | — | Encoders NPN colector abierto |
| Final de carrera izq. | **X-** | PA5 | Switch NC a GND. Homing |
| Final de carrera der. *(opcional)* | **BL_T** IN | PB1 | Solo con `USAR_LIM_DER 1` |
| Hotend / cama / fan | — | PA1 / PA2 / PA0 | Forzados a LOW |
| USB | micro-USB | PA9/PA10 (CH340) | 115200 baud |
| ESP32 (dashboard) | **EXP1** pines 3 / 4 / 9 / 10 | PB10 TX / PB11 RX (USART3), GND, 5 V | 460800 baud, ver `esp32/README.md` |

> **No conectar la salida del encoder a 5 V con pull-up propio:** PA6/PA7/PA4/PB0 no toleran 5 V. Usar encoder de **colector abierto (NPN)**; la placa ya tiene pull-up a 3.3 V.
>
> Verificar con multímetro antes de conectar: el pin de señal de Y-STOP/Z-STOP sin nada conectado debe marcar ≈ 3.3 V.

### Filtro RC de los conectores de final de carrera
Según el esquemático, `X-`, `Y-` y `Z-` tienen pull-up de 10 kΩ, 10 kΩ en serie y 100 nF al MCU (C11, C12, C13): τ ≈ 1–2 ms, se comen los pulsos del encoder al girar rápido. Quitar **C12** (`Y-`) y **C13** (`Z-`). TB y TH no sirven: 4.7 kΩ y 10 µF.

## Opciones en `config.h`

| Opción | Valor | Qué hace |
|---|---|---|
| `USAR_ENC_X` | 1 | x sale del encoder x. Si difiere de los pasos en más de `X_DESVIO` (5 mm) → FALLA. 0 = x por pasos |
| `ENCX_DIENTES` | 20 | Dientes de la polea del encoder x |
| `ENCX_SIGNO` / `ENC_SIGNO` | 1 | Invertir si el encoder cuenta al revés |
| `TH_EXTI` | 1 | Encoder θ por interrupciones en PB1/PB14 (sin el filtro de `Y-`/`Z-`). 0 = TIM3 en PA6/PA7 |
| `USAR_LIM_DER` | 0 | 1 solo si conectas el switch derecho (sin switch, la entrada flota y se lee activa) |

## Compilar y cargar

Requiere [PlatformIO](https://platformio.org/) (VS Code o CLI).

```bash
cd firmware
pio run
```

**Opción A — microSD (conserva bootloader de Creality):**
1. Copiar `.pio/build/creality422/firmware.bin` a la raíz de la SD con **nombre nuevo cada vez** (ej. `pend01.bin`, `pend02.bin`).
2. Insertar SD, encender, esperar ~10 s.

**Opción B — USB (después de la primera carga por SD):** `pio run -t upload` o la flecha Upload, con el monitor cerrado. `subir.py` manda `B` (salto al cargador de fábrica por USART1) y `stm32flash -S 0x08007000` escribe sin tocar el bootloader de Creality.

Monitor serie: `pio device monitor`.

## Comandos serie

| Cmd | Acción |
|---|---|
| `h` | Homing con el switch izquierdo → x = 0 al centro |
| `z` | x = 0 en la posición actual (sin homing) |
| `e` | Habilitar motor → LISTO. Con la varilla colgando y el carro al centro → SUBIR (swing-up) y luego BALANCE |
| `d` | Deshabilitar motor (se pierde x = 0: repetir `h` o `z`) |
| `c` | Recalibrar encoder (péndulo colgando = abajo) |
| `w` | Onda cuadrada ±`REF_AMP` (como la demo de MathWorks) |
| `r0.05` | Referencia fija de posición en m |
| `t` / `t1` / `t0` | Telemetría CSV `t_ms,x,v,theta,omega,a,x_ref,estado` (por puerto) |
| `k-13.8,-11.0,-49.7,-8.0` | Ganancias LQR en vivo (responde `#K=...`) |
| `i` | Estado, ángulo, switches y ganancias |
| `m10` | Mover el carro 10 mm (en LISTO, a velocidad de homing) |
| `p` | Estado de los pines de los encoders y cuentas de interrupciones del encoder x |
| `B` | Salta al cargador de fábrica (lo usa Upload por USB) |

## Máquina de estados

```
INACTIVO ──e──► LISTO ──|θ|<5° por 300 ms──► BALANCE
   ▲  ▲           ▲                            │
   │  └──h──HOMING┘◄──────|θ|>30° o |x|>X_SUAVE┘
   └──d── (cualquiera)     final de carrera ──► FALLA (motor off)
```

## Puesta en marcha

Paso a paso, con lo que se encontró al armarlo: [`docs/PUESTA_EN_MARCHA.md`](../docs/PUESTA_EN_MARCHA.md).

## Sintonización

- Medir `m_var`, `L_var`, `m_tip`, `L_tip` → `python/parametros.py` → `python diseno_lqr.py` (regenera `gains.h`).
- Oscila rápido / vibra → subir `N_VEL` o `TAU_W`, o bajar `Q(4,4)`.
- Se va lejos del centro → subir `Q(1,1)`.
- Pierde pasos → bajar `A_MAX`, subir Vref o usar 24 V.
