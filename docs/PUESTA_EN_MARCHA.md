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

1. En el conector `X-`, entre señal y GND, debe haber **≈ 3.3 V**. Lo mismo en `Y-`, `Z-` y la S de `J1`. Así identificas cuál pin es la señal y cuál GND (el orden sale de Marlin y no se ve en las fotos).
2. En `BL_T`, entre V y G, debe haber **≈ 5 V**. De ahí se alimentan los encoders (`J1` V da solo 3.3 V).
3. Encoders: con el encoder alimentado y suelto, sus cables A y B **no** deben tener 5 V propios (deben ser de colector abierto). Si marcan 5 V sin conectar a la placa, no los conectes: los pines PA4, PA6, PA7 y PB14 no toleran 5 V.
4. **Corriente del motor (Vref):** con 24 V conectados, mide entre el tornillito del potenciómetro del driver X y GND. Con TMC2208 deja **0.9–1.0 V** (≈ 1.1 A). Gira poco cada vez.

## 6. Cargar el firmware con la microSD

1. Copia `firmware.bin` a la raíz de la microSD **con un nombre nuevo cada vez**: `pend01.bin`, `pend02.bin`… El cargador de Creality ignora un archivo con el mismo nombre que el último que cargó.
2. Con la placa apagada, mete la microSD.
3. Enciende con los 24 V y espera unos 15 s.
4. Apaga y saca la microSD.

Esto borra Marlin. Para regresar a la impresora, carga el `.bin` de Marlin de la misma forma.

**Desde la segunda vez, por USB:** con el firmware del péndulo ya cargado, cierra el monitor serie y usa la flecha **→ (Upload)**. `subir.py` le manda `B` a la placa, que salta al cargador de fábrica del STM32, y `stm32flash` escribe desde 0x08007000 sin tocar el bootloader de Creality. Si la carga falla a la mitad, la placa no arranca: vuelve a cargar por SD.

## 7. Primer contacto

1. Conecta el USB y prende los 24 V.
2. En VS Code abre el **monitor serie**: el ícono del enchufe en la barra de abajo, o `pio device monitor`. La velocidad (115200) ya está en `platformio.ini`.
3. Escribe `?` y Enter: debe aparecer la lista de comandos.
4. Escribe `i`: debe mostrar `est=INACTIVO`, `x`, `th`, `limI`, `limD` y las ganancias K.

Si no aparece nada, revisa el cable USB y que el puerto `COM` o `/dev/tty…` sea el de la placa. Si no aparece ninguno, revisa el driver del paso 2.

## 8. Pruebas, una por una

Después de cambiar algo en `firmware/include/config.h`: compila (✓), copia a la SD con nombre nuevo y vuelve a cargar.

### 8.1 Switch de home (sin motor)
- [ ] Switch suelto → `i` muestra `limI=0`.
- [ ] Switch presionado con el dedo → `limI=1`.
- [ ] `limD=0` siempre.

Si sale al revés, el switch sigue cableado a NO: pásalo a **C + NC**.

### 8.2 Encoder θ (péndulo quitado o colgando)
- [ ] Gira el eje un cuarto de vuelta a mano → `th` cambia unos 90°.
- [ ] Da 10 vueltas y regresa al punto de inicio → `th` vuelve al mismo valor (±1°).

Si se pierden cuentas, ve *Filtro RC* en `firmware/README.md`.

### 8.3 Encoder x (carro a mano, motor apagado)
- [ ] `z` (x = 0 aquí). Empuja el carro hacia la derecha (lado del encoder x) → `x_enc` crece.
- [ ] Una vuelta completa de la polea ≈ 0.040 m.

Si decrece, pon `ENCX_SIGNO -1`.

### 8.4 Homing (primera vez con motor)
Carro cerca del centro, mano en el interruptor.
- [ ] `h` → el carro va **despacio hacia el motor**, toca el switch y regresa al centro.
- [ ] `i` → `x_enc` ≈ `x_pasos` (±1 mm), `cero=1`.

Si arranca hacia la derecha: apaga y pon `MOTOR_SIGNO -1`. Si el motor zumba sin moverse, revisa la Vref y el cable del motor.

### 8.5 Recorrido
El firmware solo mueve el carro en el homing y en BALANCE, así que el homing es la prueba de movimiento.
- [ ] Después de `h`, el centro del carro queda a la mitad entre las poleas (±2 mm). Si no, mide la distancia real del centro al punto donde se activa el switch y ponla en `X_SWITCH_IZQ`.
- [ ] Repite `h` 3 veces: termina en el mismo punto.

### 8.6 Signo del ángulo
- [ ] Monta la varilla. Déjala colgar quieta y manda `c` (cero abajo).
- [ ] Inclínala hacia la derecha (+x) → `th` crece.

Si decrece, pon `ENC_SIGNO -1`.

### 8.7 Balanceo
1. Mide la varilla y actualiza `python/parametros.py` (`m_var`, `L_var`), luego `python python/diseno_lqr.py`. Esto regenera `gains.h`: compila y carga.
2. `h`, luego `e`.
3. Sube la varilla a mano hasta vertical y suéltala con cuidado: a los 0.3 s entra en BALANCE.
4. Si se cae o se va al límite, regresa solo a LISTO. `d` para apagar.

- [ ] Se sostiene 10 s.
- [ ] `w` (onda cuadrada ±100 mm) → sigue la referencia sin caerse.

## 9. Si algo falla

| Síntoma | Qué revisar |
|---|---|
| No compila | Mándame el error completo |
| No aparece el puerto | Cable de datos, driver CH340 |
| No responde a `?` | El `.bin` no cargó: nombre nuevo en la SD, FAT32, raíz |
| `h` termina al instante o `e` dice "final de carrera activo" | Switch en NO en vez de NC |
| "encoder x y pasos no coinciden" | `ENCX_SIGNO`, correa floja, pasos perdidos |
| Pierde pasos | Bajar `A_MAX`, subir Vref un poco |
| Oscila rápido / vibra | Subir `N_VEL` o `TAU_W` |
| Se va lejos del centro | Subir el peso de x en el LQR (`python/diseno_lqr.py`) |

## 10. Después

- **Telemetría:** `t` activa el CSV por el puerto. `python python/telemetria.py` lo guarda en archivo (cierra antes el monitor serie de VS Code: el puerto solo lo puede usar uno).
- **Dashboard WiFi (ESP32):** abre la carpeta `esp32` en VS Code, conecta el ESP32 por USB y usa la flecha **→ (Upload)**. Ver `esp32/README.md`.
