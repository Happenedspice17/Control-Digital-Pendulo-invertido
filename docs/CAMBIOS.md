# Historial de cambios y revisiones

Lo más reciente va primero. Cada entrada dice qué cambió, por qué, y si afecta a algo ya impreso o cableado.

## Valores de fábrica de la varilla Ø6

parametros.py, parametros.m, config.h y gains.h con la calibración del 1-dic (α 57.693, β 5.8522, γ 0.067, c 0.0088, FC_A 0.009, SU_E0 0.1845, SU_KX 30, SU_KV 6, SU_CAP 0.08, M 7.2/6.4, RESC_E0 = SU_E0/3). diseno_lqr.py da K = [−43.3965, −24.1725, −70.8793, −9.1803] (igual a la del dashboard), L = [0.3002, 27.82, 1106.9], C_CAP 15 000. verificar_parametros: 39/39. SIL con la planta nueva: golpe máximo sin rescate 2.0 rad/s (β menor), rescate 8/8 en las cinco plantas, swing-up en las cinco, g4.5 atrapado en 0.79 s. BAJAR reusaba SU_KX/SU_KV y con 30/6 tardaba ~14 s en aquietarse: ahora tiene los suyos (BJ_KX 20, BJ_KV 4, BJ_KD 0.4) y queda quieto en 5.5 s. El looping simulado con 30/6 llega al riel: pendiente reajustarlo y probarlo en la placa.

## Corrida final y valores de fábrica (1-dic-2026)

Placa con fw d2f2322 y M7.2,6.4: 142.8 s, 135 s balanceando sin caídas; 4 rescates (ω hasta 4.6 rad/s), todos atrapados; mejor ventana de 8 s θ rms 0.076°, carro ±0.5 mm, a rms 0.65 m/s², a máx 7.15 m/s². En total 13 rescates en la placa, todos atrapados. La sesión corrió con la K de fábrica: al conectar, P, M y k llegaban seguidos y el búfer de entrada de 64 B mezclaba la k («formato»); ahora 256 B, envío espaciado, la K solo se guarda en el navegador si la placa la acepta y una K guardada que la placa rechaza se borra. El autoajuste eligió la K de fábrica por menor costo medido, pero la placa la rechaza con los α, β nuevos (Routh-Hurwitz ±20 %). Los valores calibrados de la varilla Ø6 mm (α 57.69, β 5.852, K −43.40, −24.17, −70.88, −9.18, M 7.2/6.4) pasan a ser los de fábrica.

## Rescate con histéresis

En la placa (fw 4ca4724, M7.2,6.4) el balance aguantó solo 8 empujones de ω 1.5–1.9 rad/s, con |x| hasta 121 mm. En el noveno, V pasó de C_CAP 10 ms, entró el rescate y en el mismo ciclo SUBIR lo volvió a «atrapar» (V seguía justo en la frontera): x_ref saltó de 0 a 36 mm (captura sin salto), el LQR dejó de jalar al centro, el carro se saturó en 0.6 m/s y llegó a 155 mm (límite de software, LISTO). Ahora, en el rescate, solo atrapa con V < 0.6·C_CAP (`RESC_FCAP`): entra con V > C_CAP y sale con V < 0.6·C_CAP. SIL: 39/40 golpes con la envolvente de fábrica y con M7.2,6.4.

## Prueba del motor: arranque en frío contra en movimiento

Con los encoders arriba del timer de pasos, a 0.6 m/s ya no hay cuentas ilegales (antes +15). Tabla completa en la placa: 5 y 6 m/s² OK a 0.2, 0.4 y 0.6 m/s; 7 m/s² pierde 0.80–0.81 mm a las tres velocidades, siempre y solo en el tramo 1 (los tramos 2–4, que también arrancan de v = 0 en cada vuelta, no pierden nada). Es el arranque desde el reposo, con la corriente de reposo del driver, no el par en movimiento. La prueba ahora separa «frío» (tramo 1) de «caliente» (tramos 2–4, mismo sentido para cancelar el juego de la correa), aprueba por lo caliente porque balanceando el motor nunca está quieto, marca ❄ los saltos en frío y prueba también 9 m/s².

## Encoders por encima del timer de pasos

Prueba del motor en la placa (fw ea50693): 6 m/s² no pierde a 0.2 y 0.4 m/s; 7 m/s² salta exactamente 0.8 mm (un ciclo eléctrico, 4 pasos completos de 0.2 mm) solo al arrancar el primer tramo, y luego sigue igual. A 0.6 m/s con 5 m/s² la «pérdida» viene con +15 cuentas ilegales del encoder x: no es el motor, son flancos del encoder leídos tarde (a 0.6 m/s hay uno cada ~28 µs y la interrupción del encoder, con prioridad 6, quedaba debajo del timer de pasos de 100 kHz). Ahora los EXTI de los dos encoders tienen prioridad 0 y el timer de pasos 1. La envolvente que propone la prueba sigue siendo M4.8,4 (80 % de 6 m/s²).

## Prueba del motor: se traba a 8 m/s² desde parado

Caja negra de la placa (fw bb2f01a): a 8 m/s² y 0.2 m/s el encoder sigue a los pasos 1.5 mm y se queda ahí mientras los pasos llegan a 6.9 mm, con 0 cuentas ilegales: el motor pierde sincronía arrancando (el retraso crece de 0.5 a 1.8 mm en 20 ms, más de dos pasos completos de 0.2 mm). A 6 m/s² no pierde nada. La envolvente M4.8,4 era correcta, no un error de la prueba. Ahora, en PRUEBA, más de 2 mm de diferencia se reporta como «PIERDE se trabo», se resincronizan los pasos con el encoder y la prueba sigue con la siguiente velocidad en vez de entrar en FALLA; rejilla de 5, 6, 7, 8, 10 y 12 m/s². También se corrigió que la caja negra no guardaba θ medido ni el estado (un comentario se comía la línea) y se acortó el mensaje de FALLA por desvío, que no cabía en el búfer de 128 bytes.

## Prueba del motor: registro detallado

Cada tramo imprime `# tramo n: enc-pasos= pico= ileg_x=`; la FALLA por desvío imprime encoder, pasos, v, estado y cuentas ilegales del encoder x. El dashboard muestra ese registro debajo de la tabla y la causa real en el mensaje y en la celda (antes decía «perdió más de 5 mm» para cualquier FALLA). En PRUEBA la caja negra guarda en la columna xr la x según los pasos, para comparar contra el encoder a 500 Hz.

## Prueba del motor: se cortaba en la primera

En la placa la prueba solo llegó a 6 m/s² y propuso M4.8,4. No era el motor: al terminar cada tramo, PRUEBA → LISTO disparaba la caja negra, el dashboard mandaba `x` a los 0.3 s, ya dentro del siguiente tramo, y la respuesta «'x' no se acepta en PRUEBA» se tomaba como el fin de la prueba. Ahora la prueba del motor no dispara la caja negra, el dashboard descarga la caja solo con el motor quieto y fuera de la prueba, la estadística y el show, y la prueba solo se corta con un rechazo de `A`.

## Matrices del control en el dashboard

Tarjeta «Matrices del control»: A, B y su discretización ZOH a 2 ms, la K que tiene la placa, P de Riccati (la de V = xᵀPx del rescate), L del observador y la matriz de controlabilidad con su determinante, recalculadas con los α, β, γ actuales. Polos sin control (±√α, 0, 0) y de lazo cerrado de A_d − B_d·K como z, |z|, s = ln z / T, ω_n y ζ; coinciden con numpy (−18.11, −9.95, −3.79 ± 2.56j con el modelo de fábrica). Paso nuevo en la Presentación (21 pasos).

## Retardo en vivo

Comando `T<ms>`: en BALANCE la aceleración se aplica N ms tarde (búfer circular de 40 muestras, hasta 78 ms). El observador usa la aceleración realmente aplicada, así que solo el control «llega tarde». SIL: hasta 20 ms θ rms pasa de 0.90° a 1.08°; con 36 ms, 1.48° y a rms 1.62 m/s²; se cae entre 42 y 48 ms, en línea con el margen de retardo calculado (~35 ms más el retardo propio del lazo). Al salir de BALANCE vuelve a 0 ms para que el rescate pueda atraparlo. Tarjeta «Retardo en vivo» y paso nuevo en la Presentación (20 pasos).

## Reto de empujones y prueba estadística

Dashboard: «Reto de empujones» detecta cada empujón en BALANCE (|ω| > 0.8 rad/s o |θ| > 3°), mide ω pico, θ máx, recorrido del carro y tiempo hasta quedar quieto (|θ| < 0.7°, |ω| < 0.2 por 0.3 s), da 100·ω puntos (+100 si lo atrapa el rescate) y guarda los 10 mejores en el navegador. «Prueba estadística» repite N veces swing-up → 3 s de balance (θ rms, a rms) → golpe g2 (tiempo de recuperación, θ y x máx) → traslado de 8 cm ida y vuelta (θ máx) → bajarlo, y da tasa de éxito, promedio ± desviación estándar y CSV.

## Explicación fuera del dashboard

«¿Cómo funciona?» (≈165 líneas de diagramas y texto) se movió a una página aparte para compartir con el equipo: https://claude.ai/artifact/5sUAgEh1iDtpwA9E1yMZru. El dashboard deja solo el enlace y la ▶ Presentación.

## Rescate: si un golpe lo tumba, lo vuelve a atrapar

En BALANCE se calcula cada ciclo V = eᵀPe (Lyapunov del LQR). Si pasa de C_CAP 10 ms seguidos (o |θ| > 30°), el LQR ya no lo recupera (en la SIL el golpe límite es ~3.3 rad/s, justo V ≈ C_CAP). En vez de perseguirlo con el carro hasta el límite, pasa a SUBIR: lo deja caer, el control de energía lo regresa a E = 0 con el carro más amarrado (RESC_KX 40, RESC_KV 8, RESC_E0 10) y lo atrapa arriba del lado que llegue, solo si V(x, v, θ, ω) < C_CAP (cerca del centro). 0.3 s de gracia tras atrapar para no oscilar entre estados; durante el golpe programado no se revisa V. SIL: 39/40 golpes de 3.5 a 10 rad/s en 5 plantas se vuelven a atrapar en ~1.2 s con |x| ≤ 124 mm; el que no, termina en LISTO como antes. Comando `R1`/`R0`, botón en Rutinas, paso nuevo en la Presentación, `GOLPE_MAX` 2 → 5 para demostrarlo con `g4.5`.

## Gobernador: tope de velocidad

En la placa (fw 7584e99) un traslado rápido de +10 a −10 cm duró 0.78 s: la referencia pedía más de 0.6 m/s, el carro se saturó en V_MAX y se pasó a −165 mm (cayó). El gobernador ahora también alarga T para que la velocidad pico de vr no pase de VFF_MAX = 0.45 m/s (`ley_ff_vpico`) y limita el feedforward a 0.8·aV1 (lo que da el motor a toda velocidad). El mismo traslado dura 1.44 s con v máx 0.35 m/s; la SIL lo verifica.

## Dashboard: modo proyector

Botones ☀ (fondo claro, invierte colores incluyendo gráficas) y A+ (letra 100/125/150 %, gráficas nítidas). Se guarda en el navegador.

## Estado actual

- **Mecánica:** versión mínima sin ejes, rodamientos ni acoples. La varilla (plumón de 150 mm, 8 g) va directo al eje del encoder θ y el encoder x es la polea loca. Perfil 2020 con ruedas V del Chiron y M5×40. Extremos de una pieza con base a la mesa (`soporte_motor_home`, `soporte_encoder_pata`). Recorrido útil **388.1 mm**.
- **Electrónica:** Creality V4.2.2 con **STM32F103RCT6**. Dos encoders de 600 PPR alimentados desde `BL_T` V (5 V), un solo final de carrera (NC). Sin ESP32: el dashboard corre en la PC por el USB de la placa.
- **Logrado:** swing-up desde abajo en 1.8 s (4 de 4), balanceo de 77 s con golpes sin perder pasos (`A_MAX` 10), onda cuadrada ±40 mm y rampa ±80 mm con feedforward por salida plana, identificación de la varilla desde el dashboard (`y`).
- **Software:** firmware PlatformIO (`genericSTM32F103RC`) con la ley de control en C puro (`firmware/src/ley.c`) que también simula `python/sil.py`. Observador de estado, watchdog, comandos por estado, gobernador de referencia, caja negra y rutinas (looping, baile, traslado rápido, golpe, bajarlo). Diseño y simulación en MATLAB/Octave y Python. Modelo física + red neuronal (`python/modelo_ml.py`). CI en GitHub Actions.
- **Pendiente:** probar en la placa todo lo de «Mejoras de software y firmware» (orden sugerido en el reporte, sección 8.8).
- **Documentos:** [reporte](reporte/reporte.pdf) y [manual para entregar](manual/manual.pdf), regenerados con el prototipo final.

---

## Presentación guiada y prueba del motor corregida

- **▶ Presentación** (dashboard): panel de 18 pasos en tres partes — calibraciones (cero de θ, homing, identificar la varilla, motor, tiempo real), el control (swing-up, LQR, observador, feedforward, Bode, seguridad con demostraciones que la placa rechaza) y los modos divertidos (baile, traslado, golpe, bajarlo, looping, show). Cada paso explica con números en vivo, tiene botones, marca ✓ cuando se cumple y lleva la página a su tarjeta. Recuerda en qué paso ibas.
- **Prueba del motor:** ahora mide lo que queda corrido ya parado. Con 207 s de balanceo se midió que el encoder x va ~3.2 ms detrás de los pasos (3.2 mm por m/s) sin perder pasos; el criterio anterior (pico < 0.5 mm) fallaba todo desde 0.2 m/s y proponía `M0.8,1`. El dashboard ya no propone ni guarda envolventes inválidas y borra la que se haya guardado.
- **Prototipo (firmware 0be2eb3 y ea8173f):** swing-up y 85 s y 207 s de balanceo sin huecos de telemetría; θ rms 0.41–0.56°, a rms 0.47 m/s², x ±10 mm, ciclo de 0.8 Hz (antes 0.9°, 0.8 m/s², 10–15 mm y 2.6 Hz). El autoajuste confirmó que la K actual es la mejor de 10.

---

## Versión del firmware y botón Desconectar

- `firmware/version.py` mete el commit y la fecha de compilación (`FW_VER`); la placa lo imprime al arrancar y con `i`. El dashboard lo muestra arriba y lo pone en el nombre de los CSV, de la caja negra y de los scripts exportados (`fw-0be2eb3_…`).
- Botón **Desconectar** en el dashboard: suelta el COM para cargar firmware o abrir el monitor sin cerrar la página (antes Upload daba «Acceso denegado»).

---

## Varilla de 6 mm y gobernador sin trabas

- **Cubo para la varilla nueva de Ø6:** `d_var` 8 → 6 en `cad/pendulo.scad`, `stl/cubo.stl` regenerado (barreno de 6.2 mm; el del eje del encoder no cambia). Al cambiar la varilla: «Calibrar varilla» en el dashboard (α, β y la fricción cambian).
- **FALLA al atrapar el swing-up (primera prueba en la placa):** la grabación muestra un hueco de 29 ms justo en SUBIR → BALANCE. El gobernador evaluaba el polinomio del feedforward ~200 veces en un STM32 sin FPU (~10 ms) y disparaba el freno de «control detenido». Ahora usa tablas de 33 puntos calculadas al arrancar y una bisección acotada (≤ 7 evaluaciones, < 1 ms). Mismos tiempos de trayectoria que antes (±5 %) y la aceleración pico sigue ≤ 6 m/s².

---

## Mejoras de software y firmware (sin hardware nuevo)

- **Ley de control en C puro** (`firmware/src/ley.c`): el firmware la compila y `python/sil.py` la simula tal cual con la planta identificada. Reproduce sin ajustes la captura (19.8°, ω −4.3 rad/s) y el ciclo de 2.6 Hz medidos. `verificar_parametros.py` revisa que Python, firmware y MATLAB coincidan. GitHub Actions corre las dos cosas y compila el firmware.
- **Fricción:** `FC_A` 1.5 → 1.0 con `tanh(ω/0.1)` en vez de signo. 1.5 era nueve veces la fricción identificada y causaba el ciclo de 2.6 Hz. En simulación θ rms −39 %, a rms −42 %.
- **Observador** de [θ, ω, d] (Kalman estacionario) con la aceleración aplicada: margen de fase medido 39° → 69°, margen de retardo 16 → 35 ms; looping y bajarlo solo funcionan con él. Con la fricción real θ rms sube 0.71° → 0.89°: `o0` regresa a la derivada.
- **Seguridad:** watchdog IWDG 250 ms (`B` se reinicia y salta al cargador antes de encenderlo), comandos permitidos por estado, K validada con Routh-Hurwitz para α, β ±20 %, gobernador de referencia (`r` máx. ±10 cm, xr nunca pasa de ±12 cm, feedforward ≤ 6 m/s²), integral condicional, envolvente a(v) del motor (`M`, por defecto 10 y 7 m/s²).
- **Captura sin salto:** la referencia sale de donde está el carro y vuelve al centro con feedforward; guarda V = eᵀPe < 15 000.
- **Diagnóstico:** `n` mide L(jω) por inyección; `A` prueba el motor; `x` descarga la caja negra (3.5 s a 500 Hz); `i` muestra tiempos, ciclos y líneas perdidas y cuentas ilegales; aviso de golpes por la innovación del observador.
- **Rutinas:** `L2` looping, `b` baile, `f` traslado rápido, `g` golpe programado, `D` bajarlo.
- **Telemetría:** 460800 baud, 100 Hz, dos columnas nuevas (`inov_mrad`, `d`). `subir.py` detecta si la placa tiene el firmware anterior (115200).
- **Dashboard:** tarjetas de rutinas y show, diagnóstico, Bode, motor, autoajuste, caja negra y gemelo digital; «¿Cómo funciona?» explica cada mejora.
- **Documentos:** sección 8 nueva en el reporte, manual actualizado y mini manual de una hoja (`docs/mini_manual/`).
- **Afecta:** recompilar y cargar el firmware (RAM 66 %, flash 23.5 %). No se ha probado en la placa.

---

## Solo USB y salida serie que no frena el control

- Se quitó el ESP32 de todos lados (firmware, `esp32/`, BOM, conexiones, ensamble, reporte y manual). El dashboard pasa a `dashboard/` y solo usa Web Serial.
- Firmware: con el motor activo, cada línea por el puerto se manda solo si cabe en el búfer de TX; si no, se descarta y se cuenta. Antes un `?` o `i` en BALANCE podía detener el lazo decenas de ms. Búfer de TX de 256 a 1024 B.
- Hombre muerto: si `control()` no corre en 10 ms, la interrupción de pasos frena el carro sola a `A_MAX` y el estado pasa a FALLA.
- `i` muestra el tiempo de `control()` (máx. y promedio en µs, contador de ciclos DWT), los ciclos de control perdidos y las líneas descartadas; se reinician cada vez que se pide.
- **Afecta:** recompilar el firmware. Compilado: RAM 8.8 %, flash 19.4 %.

---

## Documentación final (reporte, manual, CAD)

- Vistas de ensamble regeneradas del CAD actual (extremos con base, M5×40, switch) con `cad/vistas.sh` + `cad/ensamble.scad`; STL regenerados.
- `matlab/parametros.m` y `python/parametros.py`: masas pesadas (8 g, 17 g), `a_max` 10, `x_lim` 0.15, `ff_T` 1.
- `simulacion_nolineal.m` simula el feedforward del firmware: ciclo 9.2 mm, error 0.2 mm, pico de a 3.8 m/s² (6.9 con escalón).
- `resultados_exp.m` grafica el log del carro nuevo (`experimental_nuevo.png`).
- Reporte actualizado (feedforward, swing-up nuevo, re-identificación, resultados del prototipo final) y manual de 3 páginas en blanco y negro (`docs/manual/`).
- Merge de `inspiring-cray` (`matlab/ejemplo_4_9.m`). `funny-bardeen` (diseño CadQuery anterior) se mergeó sin traer sus archivos: está reemplazado.

---

## Cableado y firmware

### Primeras pruebas en la placa
- `J1` V da **3.3 V**, no 5 V: con eso los encoders no arrancan (ninguno contaba). Los rojos pasan a `BL_T` V (5 V, medido); los negros se quedan en `J1` G.
- Carga: `board_build.offset` no existe en este core; la opción correcta es `board_build.flash_offset = 0x7000`. Sin ella el firmware quedaba enlazado en 0x08000000 y no arrancaba desde el bootloader de Creality.
- `platform = ststm32@19.7.1`: la 20.x trae el core 3.0, que rompe `HardwareSerial(rx, tx)`.
- Carga por USB después de la primera vez: comando `B` (salta al cargador de fábrica del STM32) + `subir.py` con `stm32flash -S 0x08007000`.
- Homing: no arranca si el switch ya está activo, y entra a FALLA si recorre `HOMING_MAX` sin tocarlo. El primer homing chocó del lado contrario.
- Switch de home verificado: NC, `limI=0` suelto y `1` apretado.
- Recorrido útil medido con el encoder x: **259.4 mm** (del clic del switch al tope). `X_SWITCH_IZQ = -0.1297`, `X_SUAVE = 0.09` (más 34 mm de frenado), `HOMING_MAX = 0.32`, `REF_AMP = 0.04`. Encoder x: 100 mm reales leen 100.3 mm; `ENCX_SIGNO -1`.
- Comando `m<mm>` para mover el carro en LISTO, y `p` para ver pines y cuentas de interrupciones del encoder x.
- La revisión encoder contra pasos ya no se hace con el motor apagado (mover el carro a mano daba FALLA); `e` y `h` igualan los pasos al encoder antes de arrancar.
- Señal de los conectores de 2 pines: viéndolos de frente, la derecha es S y la izquierda G.
- B del encoder x: el esquemático de la 4.2.2 muestra `BL_T` (J8) como 1 OUT = PB1, 2 G, 3 IN = PB0, 4 5 V, 5 G, directos al MCU. Los nombres son desde el BLTouch, así que estaban al revés de lo que suponíamos: con el cable en OUT el firmware leía PB0, y con el cable en IN leía PB1. Queda en IN con `PIN_ENCX_B PB0`.
- Filtro de `Y-` y `Z-` (encoder θ): 10 kΩ en serie + **100 nF** (C12 y C13) → τ ≈ 1–2 ms, se comía las cuentas al girar rápido (12° leídos en un cuarto de vuelta). Con las 5 vueltas rápidas se corrieron ~20°. C12 y C13 son difíciles de alcanzar con cautín, así que el encoder θ pasa a interrupciones (`TH_EXTI 1`) en `BL_T` OUT (PB1) y `EXP1` pin 5 (PB14), directos al MCU; TB y TH no sirven (4.7 kΩ + 10 µF). `X-` (switch) conserva C11. El runout (PA4, encoder x A) no tiene capacitor.

### Un solo final de carrera
- El switch derecho ahora es opcional: `USAR_LIM_DER` en `config.h`, en 0 por defecto. Sin switch, la entrada PB1 flotaba, se leía como activada y la placa entraba a FALLA al arrancar.
- Ese extremo lo cuidan el límite por software (`X_SUAVE`), el encoder x y un tope de hule.
- **Afecta:** recompilar el firmware.

### 5 V y GND compartidos por los dos encoders
- Los rojos y los negros de los dos encoders van unidos a `J1` V / G. `BL_T` queda solo con OUT (B del encoder x) y G (malla).
- **Afecta:** cableado. Se sueldan a un hilo común; no van dos cables en el mismo pin.

### ESP32 alimentado desde la placa
- VIN del ESP32 al pin 10 de `EXP1` (5 V del regulador conmutado de la placa, el que alimentaba la pantalla DWIN). Se quitó el buck LM2596 de la BOM.
- Contra: el dashboard se apaga con el paro de emergencia.

### La placa trae STM32F103**RCT6**
- Visto en la foto del chip: 256 KB de flash y 48 KB de RAM, no el RET6 (64 KB) que se suponía.
- `platformio.ini` pasa de `genericSTM32F103RE` a `genericSTM32F103RC`. Compilado como RE, la pila quedaba fuera de la RAM y la placa no arrancaba.
- **Afecta:** recompilar el firmware.

### Conectores con su nombre real
- Con las fotos de la placa: el encoder x va al conector de 3 pines `J1` (atrás dice `V G S`, PA4) y el ESP32 a `EXP1` (pines 3, 4, 9 y 10).
- El orden S/G de los conectores de 2 y 3 pines sale de Marlin y no se ve en las fotos: hay que confirmarlo con multímetro antes de conectar.

### Segundo encoder (x) en el firmware
- Cuadratura x4 por interrupciones en PA4/PB0, porque ya no quedan timers con pines accesibles.
- `x` sale del encoder. Si difiere de los pasos en más de 5 mm → FALLA (pasos perdidos o correa floja). `USAR_ENC_X 0` vuelve a usar los pasos.
- El comando `i` muestra `x_enc` y `x_pasos`.
- **Compilado** localmente: RAM 6.3 %, flash 15.2 %. Requiere `platform = ststm32@19.7.1`: la 20.x trae el core Arduino 3.0, que cambió `HardwareSerial(rx, tx)`.

---

## Simulación

### MATLAB → Python
- `python/parametros.py`, `python/diseno_lqr.py` (LQR discreto, simulación no lineal con cuantización y saturación, animación, escribe `gains.h`) y `python/telemetria.py` (captura por serial a CSV).
- **Verificado:** con los parámetros viejos da exactamente las mismas K que MATLAB: `[-13.8752, -11.0687, -49.7174, -7.9815]`.
- El modelo ahora incluye `a_var`, los 12 mm de varilla que quedan debajo del eje con el cubo nuevo. `gains.h` se regeneró: `K = [-13.8725, -11.0099, -49.2675, -7.7849]`.
- Simulación con el aluminio y con el husillo Z (≈ 130 g): |x| máx ≈ 0.11 m, |θ| máx ≈ 3.4°, la aceleración se satura 0.1 % del tiempo. Con el husillo las K casi no cambian.

---

## Mecánica

### Patas para la mesa y soporte del switch de home
- `pata` y `pata_home`: se atornillan a la ranura trasera del perfil junto a cada soporte, sin reimprimir nada. El perfil queda a 80 mm de la mesa, con el frente fuera del borde para que el péndulo cuelgue por fuera.
- La `pata_home` lleva una viga bajo el recorrido y el respaldo del switch. La placa del carro lo pisa con el carro en −250 mm (revisado en el modelo: sin choques en todo el recorrido; a −256 aplastaría el switch, así que el firmware tiene que parar antes).
- El switch se cablea C + NC (estaba en NO).
- Polea GT2: la de 0.2 mm de holgura salió floja; se mandaron variantes de Ø6.1 y Ø6.0 para probar.

### Revisión de choques del diseño mínimo
- Choque real: al girar, la esquina superior del cubo rozaba las tuercas de las ruedas de arriba. **Corregido:** el cubo baja a 31 mm sobre el eje.
- Choque real: al final del recorrido (−256 mm), los tornillos del clamp pegaban con las cabezas de los tornillos del motor. **Corregido:** avellanados en el `soporte_motor` y tornillos M3 × 8.
- Revisado sin choques: carro al centro y en ±256 mm, péndulo girando 360°, contra el perfil, las ruedas, los soportes, el motor, las poleas, la correa, los encoders y toda la tornillería.
- **Afecta:** reimprimir `cubo` y `soporte_motor` (o avellanar este último a mano: broca de 6 mm, 3 mm de profundidad).

### Diseño mínimo (sin ejes, rodamientos ni acoples)
- Motivo: no comprar nada más. La referencia fue el péndulo de la foto (varilla directo al encoder).
- La varilla se sujeta al eje de 6 mm del encoder θ con el `cubo` nuevo. El encoder se atornilla por su cara al carro.
- El encoder x es la polea loca: polea GT2 20T en su eje, que puede ser la del motor Y del Chiron con barreno agrandado a 6 mm, o la `polea_gt2` impresa. El `soporte_encoder_x` sigue siendo el tensor.
- El plano de la correa se movió a y = −8 mm para alinearse con las poleas metálicas.
- Se eliminan `soporte_u`, los 4 × 608ZZ, los 2 ejes Ø8 y los 2 acoples.
- El encoder x carga la tensión de la correa: tensarla moderado (4–5 mm de flecha).
- **Afecta:** reimprimir `carro`, `cubo`, `soporte_encoder_x` y `base_clamp`.

### Tornillería modelada (diseño anterior)
- Choques encontrados y corregidos: el tornillo de la varilla atravesaba la varilla en el cubo, y la punta de los M5 de las ruedas pegaba con los soportes de los extremos. Desde entonces los M5 de las ruedas entran por atrás, con cabeza botón y la tuerca al frente.

### Rediseño para perfil 2020
- Ruedas V Ø24 con separación de 39.6 mm entre centros, y ranuras abajo para ajustar la precarga.
- La base del clamp se recortó para no salir detrás del perfil: chocaba con los soportes de los extremos.
- Recorrido revisado: ±256 mm. Con una correa cerrada, `C = (L_correa − 40) / 2` debe ser ≥ 550 mm.

### Primer diseño paramétrico
- `cad/pendulo.scad` (OpenSCAD) con STL exportados y orientados para imprimir sin soportes. Antes no existían piezas 3D en el repositorio.

---

## Documentación y herramientas

- [`docs/ENSAMBLE.md`](ENSAMBLE.md): manual paso a paso con vistas generadas del modelo.
- [`docs/CONEXIONES.md`](CONEXIONES.md): mecánica y cableado con los nombres reales de los conectores.
- [`cad/README.md`](../cad/README.md): piezas, tornillería y parámetros.
- [`docs/BOM.md`](BOM.md): actualizada (2 encoders, sin ejes, rodamientos, acoples ni buck).
- Páginas publicadas (privadas, en claude.ai): manual de ensamble, visor 3D del ensamble y diagrama de cableado.

## Pendiente de verificar en físico

- [ ] Medidas del encoder: escalón Ø20 × 5 mm, eje de ≈ 13 mm, círculo de los tornillos M3.
- [ ] Separación de las ruedas del Chiron (39.6 mm entre centros).
- [x] Recorrido útil: 259.4 mm, medido con el encoder x.
- [x] Orden S/G de `X-`, `Y-`, `Z-` y `J1` (S a la derecha). `BL_T`: IN = PB0, OUT = PB1.
- [x] Los dos encoders cuentan con 5 V de `BL_T` V.
- [x] Compilar el firmware (`pio run`).
- [x] `x_enc` contra `x_pasos`: coinciden tras el homing (±0.4 mm).
- [ ] Encoder θ a `BL_T` OUT + `EXP1` pin 5 (`TH_EXTI 1`) y repetir la prueba de 5 vueltas rápidas.
- [x] Signo de θ: inclinar hacia el encoder x bajaba de 180 a 152 → `ENC_SIGNO -1`.
- [x] Encoder θ por EXTI: 10 vueltas rápidas → 1.5° (antes ~20°).
- [ ] Masa y largo de la varilla → `python/parametros.py` → ganancias.
