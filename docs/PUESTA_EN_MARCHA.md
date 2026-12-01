# Puesta en marcha

De cero a péndulo balanceando, en orden. Cada paso dice qué hacer, qué debes ver y qué cambiar si no sale. No te saltes pasos: cada uno prueba algo que el siguiente da por hecho.

> **Paro de emergencia:** en todas las pruebas con motor, ten la mano en el interruptor de la fuente de 24 V. El comando `d` también apaga el motor, pero el interruptor no depende del firmware.

---

## 1. Qué necesitas

- Una computadora con Windows, macOS o Linux.
- Un cable micro-USB **de datos**: muchos cables de cargador solo tienen los hilos de corriente y la placa no aparece.
- Una microSD de 32 GB o menos, formateada en FAT32, y un lector.
- Un multímetro.
- La fuente de 24 V del Chiron.

## 2. Instalar el software

1. **VS Code:** descárgalo de code.visualstudio.com e instálalo con las opciones por defecto.
2. **PlatformIO:** en VS Code abre *Extensions* (el ícono de los cuadritos, o `Ctrl+Shift+X`), busca **PlatformIO IDE** e instálalo. La primera vez tarda varios minutos bajando sus herramientas: espera a que termine y reinicia VS Code. Te aparece el ícono de una hormiga en la barra izquierda.
3. **Driver USB (CH340):**
   - Windows 10/11: casi siempre se instala solo. Si al conectar la placa no aparece un puerto `COM` nuevo en el *Administrador de dispositivos*, instala el driver **CH341SER** del fabricante (WCH).
   - macOS 11 o más nuevo y Linux: ya lo traen.
4. **Python (para después):** el diseño del LQR y la telemetría usan Python 3.10 o más nuevo.
   - Descárgalo de python.org. En Windows marca **"Add python.exe to PATH"** en el instalador.
   - Desde la carpeta del proyecto, instala las librerías: `pip install -r python/requirements.txt`.

No necesitas MATLAB, Arduino IDE ni ST-Link.

## 3. Bajar el código

El código está en la rama **`claude/bold-faraday-6yaf77`**, no en `main`.

- **Sin git:** en GitHub abre el repositorio, cambia la rama en el selector de arriba a la izquierda, luego *Code → Download ZIP* y descomprímelo.
- **Con git:** `git clone -b claude/bold-faraday-6yaf77 <url del repositorio>`

## 4. Abrir y compilar el firmware

1. En VS Code: *File → Open Folder* y elige la carpeta **`firmware`**, no la raíz del proyecto. PlatformIO solo reconoce el proyecto si `platformio.ini` está en la carpeta que abres.
2. Espera a que PlatformIO termine de configurar el proyecto (barra de abajo). La primera vez baja el soporte para STM32: tarda unos minutos.
3. Compila con la palomita **✓ (Build)** de la barra de abajo, o en la terminal: `pio run`.
4. Debe terminar en **`SUCCESS`**. El archivo queda en `firmware/.pio/build/creality422/firmware.bin`.

La primera compilación tarda varios minutos. Si sale un error, copia las líneas que dicen `error:` y mándamelas.

## 5. Revisar la placa antes de conectar nada

Con la placa **sin sensores ni motor conectados** y alimentada por USB:

1. En el conector `X-`, entre señal y GND, debe haber **≈ 3.3 V**. Lo mismo en `Y-`, `Z-` y la S de `J1` (el conector de 3 pines del sensor de filamento). Así identificas cuál pin es la señal y cuál GND: en esta placa, viendo los conectores de frente, **la señal es el pin de la derecha** y GND el de la izquierda. El cable en el pin equivocado no cuenta nada.
2. En `BL_T`, entre V y G, debe haber **≈ 5 V**. De ahí se alimentan los encoders: `J1` V da solo 3.3 V y con eso no arrancan.
   - En `BL_T` los nombres son desde el BLTouch: **IN = PB0** (ahí va el B del encoder x) y **OUT = PB1** (libre). Están al revés de lo que parece.
3. Encoders: con el encoder alimentado y suelto, sus cables A y B **no** deben tener 5 V propios (deben ser de colector abierto). Si marcan 5 V sin conectar a la placa, no los conectes: los pines PA4, PA6, PA7 y PB0 no toleran 5 V.
4. **Corriente del motor (Vref):** con 24 V conectados, mide entre el tornillito del potenciómetro del driver X y GND. Con TMC2208 deja **0.9–1.0 V** (≈ 1.1 A). Gira poco cada vez.

## 6. Cargar el firmware con la microSD

1. Copia `firmware.bin` a la raíz de la microSD **con un nombre nuevo cada vez**: `pend01.bin`, `pend02.bin`… El cargador de Creality ignora un archivo con el mismo nombre que el último que cargó.
2. Con la placa apagada, mete la microSD.
3. Enciende con los 24 V y espera unos 15 s.
4. Apaga y saca la microSD.

Esto borra Marlin. Para regresar a la impresora, carga el `.bin` de Marlin de la misma forma.

**Desde la segunda vez, por USB:** con el firmware del péndulo ya cargado, cierra el monitor serie y usa la flecha **→ (Upload)**. `subir.py` detecta si la placa habla a 460800 (firmware nuevo) o 115200 (anterior) y le manda `B`; la placa salta al cargador de fábrica del STM32, y `stm32flash` escribe desde 0x08007000 sin tocar el bootloader de Creality. Si la carga falla a la mitad, la placa no arranca: vuelve a cargar por SD.

## 7. Primer contacto

1. Conecta el USB y prende los 24 V.
2. Abre el **monitor serie** desde la terminal de VS Code, dentro de la carpeta `firmware` (cambia `COM6` por tu puerto):
   ```
   C:\Users\<tú>\.platformio\penv\Scripts\platformio.exe device monitor -p COM6 -b 460800 --echo -f send_on_enter
   ```
   Para salir, `Ctrl+C`. Si dice "Acceso denegado", otro programa (u otro monitor) tiene el puerto abierto: ciérralo.
3. Escribe `?` y Enter: debe aparecer la lista de comandos.
4. Escribe `i`: debe mostrar `est=INACTIVO`, `x`, `th`, `limI`, `limD` y las ganancias K.

Si no aparece nada, revisa el cable USB y que el puerto `COM` o `/dev/tty…` sea el de la placa. Si no aparece ninguno, revisa el driver del paso 2.

## 8. Pruebas, una por una

Después de cambiar algo en `firmware/include/config.h`: cierra el monitor y sube con la flecha **→ (Upload)**. Asegúrate de que abajo esté seleccionado **env:creality422** (o "Default", que es lo mismo ahora que solo hay uno).

El comando `p` muestra el estado de cada pin de los encoders y cuántas interrupciones lleva cada canal del encoder x: sirve para encontrar un cable en el pin equivocado.

### 8.1 Switch de home (sin motor)
- [ ] Switch suelto → `i` muestra `limI=0`.
- [ ] Switch presionado con el dedo → `limI=1`.
- [ ] `limD=0` siempre.

Si sale al revés, el switch sigue cableado a NO: pásalo a **C + NC**.

### 8.2 Encoder θ (péndulo quitado o colgando)
- [ ] Gira el eje un cuarto de vuelta a mano → `th` cambia unos 90°.
- [ ] Da 10 vueltas y regresa al punto de inicio → `th` vuelve al mismo valor (±1°).

Si se pierden cuentas (por ejemplo, un cuarto de vuelta lee 12°), es el filtro de los conectores: `Y-` y `Z-` tienen 10 kΩ en serie y un capacitor de 100 nF (**C12** y **C13**) que se come los pulsos rápidos. Por eso el firmware usa por defecto `TH_EXTI 1`: el encoder θ va a `BL_T` OUT (PB1) y `EXP1` pin 5 (PB14), sin filtro. Si prefieres `Y-`/`Z-`, desuelda C12 y C13 (no C11, el del switch) y pon `TH_EXTI 0`.

### 8.3 Encoder x (carro a mano, motor apagado)
- [ ] `z` (x = 0 aquí). Empuja el carro 100 mm medidos con regla hacia el encoder x → `x_enc` ≈ +0.100.
- [ ] Regresa a la marca → `x_enc` ≈ 0.000.

Si da negativo, invierte `ENCX_SIGNO` (en este armado quedó en `-1`). Si `p` muestra que solo sube `irqA` o solo `irqB`, ese canal está en el pin equivocado.

### 8.4 Homing (primera vez con motor)
Carro cerca del centro, mano en el interruptor.
- [ ] `h` → el carro va **despacio hacia el motor**, toca el switch y regresa al centro.
- [ ] `i` → `x_enc` ≈ `x_pasos` (±1 mm), `cero=1`.

Si arranca hacia la derecha: apaga y pon `MOTOR_SIGNO -1`. Si el motor zumba sin moverse, revisa la Vref y el cable del motor.

### 8.5 Recorrido
Mídelo con el encoder x, con el motor apagado (`d`):
1. Empuja el carro hacia el motor hasta que el switch haga clic (`i` → `limI=1`) y manda `z`.
2. Empújalo hasta el otro tope, sin forzar, y manda `i`. `x_enc` es el recorrido útil **L** (prototipo final: 388.1 mm; primer carro: 259.4 mm).
3. En `config.h`: `X_SWITCH_IZQ = -L/2`, `X_SUAVE` ≈ L/2 − 40 mm (el carro frena en ~34 mm), `HOMING_MAX` un poco más que L.

- [ ] Después de `h`, el carro queda a la mitad (±2 mm).
- [ ] `m50`, `m-100`, `m50` → va a +50 mm, a −50 mm y regresa al centro. `m<mm>` mueve el carro en LISTO a velocidad de homing.
- [ ] Repite `h` 3 veces: termina en el mismo punto.

### 8.6 Signo del ángulo
- [ ] Monta la varilla. Déjala colgar quieta y manda `c` (cero abajo).
- [ ] Mueve la punta de la varilla hacia +x → `th` pasa de ±180 a ~170 (positivo). Si da ~−170, invierte `ENC_SIGNO`.

Si decrece, invierte `ENC_SIGNO`. Comprobación con el swing-up: con la varilla colgando, mover el carro hacia +x debe hacer que θ aumente (≈ +9 mrad por mm, ver el log `s,`).

### 8.7 Balanceo
1. Mide la varilla y actualiza `python/parametros.py` (`m_var`, `L_var`), luego `python python/diseno_lqr.py`. Esto regenera `gains.h`: compila y carga.
2. `h`, luego `e`.
3. Sube la varilla a mano hasta vertical y suéltala con cuidado: con el carro al centro, a los 3 s entra en BALANCE.
4. Si se cae o se va al límite, regresa solo a LISTO. `d` para apagar.

- [ ] Se sostiene 10 s.
- [ ] `w` (onda cuadrada ±40 mm) → sigue la referencia sin caerse.

### 8.8 Swing-up (sube solo desde abajo)
Solo después de que 8.7 funcione. Usa A_MAX 15 m/s² y V_MAX 0.6 m/s: el carro pega fuerte.
1. `h`. Deja la varilla colgando quieta.
2. `e` → entra en SUBIR: el carro bombea energía y el LQR la atrapa arriba (en simulación, ~1.8 s y ±113 mm de carro).
3. Si se pasa de ±120 mm o no sube en 20 s, aborta y regresa al centro.

- [ ] Sube y se queda arriba.

Si no llega arriba, el pivote tiene más fricción que la simulada: sube `SU_KE` o `SU_AMAX`. Si aborta por recorrido, baja `SU_AMAX` o sube `SU_KX`. Si pierde pasos ("no coinciden"), sube la Vref o baja `A_MAX`. Para simular cambios: `python python/swingup.py` (fricción en `parametros.py`: `T_c`, `b_su`).

## 9. Si algo falla

| Síntoma | Qué revisar |
|---|---|
| No compila | Mándame el error completo |
| No aparece el puerto | Cable de datos, driver CH340 |
| No responde a `?` | El `.bin` no cargó: nombre nuevo en la SD, FAT32, raíz |
| `h` termina al instante o `e` dice "final de carrera activo" | Switch en NO en vez de NC |
| "encoder x y pasos no coinciden" | `ENCX_SIGNO`, correa floja, pasos perdidos |
| Un encoder no cuenta nada | Alimentación (5 V de `BL_T` V, no `J1` V); señal en el pin de GND |
| Un encoder solo va y viene una cuenta | Un canal muerto o en el pin equivocado: revisa con `p` |
| "Acceso denegado" al abrir el puerto | Cierra el otro monitor o programa que lo usa |
| Upload falla ("Failed to init device") | Monitor abierto, o la placa tiene un firmware sin el comando `B`: carga por SD |
| Pierde pasos | Bajar `A_MAX`, subir Vref un poco |
| Oscila rápido / vibra | Subir `N_VEL` o `TAU_W` |
| Se va lejos del centro | Subir el peso de x en el LQR (`python/diseno_lqr.py`) |

## 10. Después

- **Después de cargar el firmware nuevo:** en el dashboard, «Diagnóstico» → Leer (tiempos), «Medir el lazo» y «Probar el motor» → Aplicar. Resumen de una hoja: [`docs/mini_manual/mini_manual.pdf`](mini_manual/mini_manual.pdf).
- **Telemetría:** `t` activa el CSV por el puerto (100 Hz). `python python/telemetria.py` lo guarda en archivo (cierra antes el monitor serie de VS Code: el puerto solo lo puede usar uno).
- **Dashboard:** abre `dashboard/index.html` en Chrome o Edge y conecta el puerto USB de la Creality. Ver `dashboard/README.md`.
