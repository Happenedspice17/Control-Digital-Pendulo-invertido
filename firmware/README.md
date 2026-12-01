# Firmware — Creality 4.2.2 (STM32F103RCT6)

[← Volver al README principal](../README.md) · [Dashboard](../dashboard/README.md) · [Puesta en marcha](../docs/PUESTA_EN_MARCHA.md) · [Conexiones](../docs/CONEXIONES.md)

**Índice:** [Cableado](#cableado) · [Opciones en `config.h`](#opciones-en-configh) · [Compilar y cargar](#compilar-y-cargar) · [Código](#código) · [Comandos serie](#comandos-serie) · [Protecciones](#protecciones) · [Máquina de estados](#máquina-de-estados) · [Sintonización](#sintonización)

> Esta placa trae el **RCT6** (48 KB de RAM), no el RET6. `platformio.ini` ya está en `genericSTM32F103RC`: si lo compilas como RE, la pila queda fuera de la RAM y la placa no arranca.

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
| USB | micro-USB | PA9/PA10 (CH340) | 460800 baud |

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

**Opción B — USB (después de la primera carga por SD):** `pio run -t upload` o la flecha Upload, con el monitor cerrado. `subir.py` pregunta con `i` a 460800 (firmware nuevo) o 115200 (anterior) y manda `B`: el nuevo se reinicia (el watchdog no se puede apagar) y salta al cargador de fábrica por USART1; `stm32flash -S 0x08007000` escribe sin tocar el bootloader de Creality.

Monitor serie: `pio device monitor` (460800). `version.py` mete el commit y la fecha en el firmware: salen al arrancar (`# firmware 0be2eb3 2026-12-01`) y con `i`; «+» al final = se compiló con cambios sin commit.

## Código

- `src/ley.c` + `include/ley.h`: la ley de control en C puro (observador, balance, energía, feedforward plano con gobernador, validación de K, Bode). `python/sil.py` la compila y la simula tal cual.
- `src/main.cpp`: tiempos, encoders, motor, máquina de estados, comandos, caja negra, watchdog.

## Comandos serie

Cada comando solo se acepta en ciertos estados; si no, responde `# 'c' no se acepta en BALANCE`.

| Cmd | Estado | Acción |
|---|---|---|
| `h` | INACTIVO, LISTO | Homing con el switch izquierdo → x = 0 al centro |
| `z` | INACTIVO, LISTO | x = 0 en la posición actual (sin homing) |
| `e` | INACTIVO, LISTO | Habilitar motor → LISTO. Con la varilla colgando y el carro al centro → SUBIR (swing-up) y luego BALANCE |
| `L2` | INACTIVO, LISTO | Swing-up con 2 vueltas completas (looping) antes de atraparlo (1–3) |
| `d` | todos | Deshabilitar motor (se pierde x = 0: repetir `h` o `z`) |
| `c` | motor quieto | Recalibrar encoder (péndulo colgando = abajo) |
| `w` / `v` | BALANCE | Onda cuadrada ±`REF_AMP` / rampa ±`RAMPA_AMP` con feedforward |
| `r0.05` / `f0.08` | BALANCE | Referencia en m (máx. ±0.10) / la misma, lo más rápido que permita el gobernador |
| `b` / `b8,1.2` / `b0` | BALANCE | Baile: θ ±8° a 1.2 Hz / grados y Hz / terminar suave |
| `g1` | BALANCE | Golpe programado de Δω = 1 rad/s (máx. ±5; más de ~3.3 ya no lo recupera el balance) |
| `T<ms>` | todos | Retardo artificial de la salida (0–78 ms) para demostrar el margen de retardo; vuelve a 0 si se cae |
| `R1` / `R0` | todos | Rescate on/off (de fábrica on): si V = eᵀPe > C_CAP 10 ms o |θ| > 30°, en vez de salir a LISTO pasa a SUBIR, lo deja caer y lo vuelve a atrapar del lado que llegue |
| `D` | BALANCE | Bajarlo: cae y lo frena hasta colgar quieto (estado BAJAR) |
| `n` | BALANCE | Mide el lazo L(jω) de 1 a 14 Hz (`# bode f=… mag=… fase=…`) |
| `k-43.2,-22.6,-62.4,-6.63` | motor quieto o BALANCE | Ganancias; se rechazan si el lazo cerrado no es estable con α, β ±20 % |
| `P…` / `P` / `Pd` | motor quieto | Parámetros de la varilla / mostrarlos / de fábrica |
| `M10,7` | motor quieto | Aceleración máxima del motor a v = 0 y a v = V_MAX |
| `A10,0.4` | LISTO | Prueba del motor: va y viene ±6 cm y reporta el desvío encoder contra pasos |
| `y` | INACTIVO, LISTO | Identificación de la varilla (estado IDENT) |
| `m10` | LISTO | Mover el carro 10 mm |
| `x` | motor quieto | Descargar la caja negra (3.5 s a 500 Hz, líneas `c,…`) |
| `o1` / `o0` | todos | ω del observador / por derivada (lo de antes) |
| `t` / `t1` / `t0` | todos | Telemetría a 100 Hz `t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm,inov_mrad,d` |
| `i` | todos | Estado, tiempos de `control()`, ciclos y líneas perdidas, cuentas ilegales, ganancias y parámetros |
| `p` | todos | Pines de los encoders y cuentas de interrupciones del encoder x |
| `B` | INACTIVO, FALLA | Reinicia y salta al cargador de fábrica (lo usa Upload por USB) |

## Protecciones

- BALANCE → LISTO si |θ| > 30° o |x| > `X_SUAVE`. Con el rescate (`R1`, de fábrica) BALANCE → SUBIR si V > C_CAP 10 ms o |θ| > 30° (y |x| < `SU_XMAX`): lo deja caer y lo vuelve a atrapar; si se sale o tarda, SUBIR aborta a LISTO como siempre. FALLA si se pisa el switch, si encoder x y pasos difieren `X_DESVIO`, o si el homing no encuentra el switch.
- Si `control()` no corre en 10 ms, la interrupción de pasos frena sola a `A_MAX` y pasa a FALLA. Watchdog (IWDG) de 250 ms.
- Con el motor activo, la salida serie nunca bloquea: una línea que no cabe en el búfer se descarta y se cuenta (`i`).

## Máquina de estados

```
INACTIVO ──e──► LISTO ──|θ|<5° por 3 s──► BALANCE ──D──► BAJAR ──colgando quieto──► LISTO
   ▲  ▲           ▲  │  └──e / L──► SUBIR ──|θ|<20° y V<C_CAP──┘
   │  └──h──HOMING┘  ├──y──► IDENT    ▲
   │                 └──A──► PRUEBA   ├──|θ|>30° o |x|>X_SUAVE: regresa a LISTO
   │                                  └──rescate (V>C_CAP 10 ms o |θ|>30°) ──► SUBIR ──atrapa──► BALANCE
   └──d── (cualquiera)     switch, pasos perdidos o control detenido ──► FALLA (motor off)
```

## Puesta en marcha

Paso a paso, con lo que se encontró al armarlo: [`docs/PUESTA_EN_MARCHA.md`](../docs/PUESTA_EN_MARCHA.md).

## Sintonización

- Medir `m_var`, `L_var`, `m_tip`, `L_tip` → `python/parametros.py` → `python diseno_lqr.py` (regenera `gains.h`).
- Antes de cambiar algo: `python python/sil.py` simula el firmware con la planta identificada.
- Oscila rápido / vibra → revisar `FC_A` (1.5 sobrecompensa) o bajar `Q(4,4)`; comparar `o1` y `o0`.
- Se va lejos del centro → subir `Q(1,1)`.
- Pierde pasos → botón «Probar el motor» del dashboard (comando `A`) y ajustar la envolvente con `M`.
