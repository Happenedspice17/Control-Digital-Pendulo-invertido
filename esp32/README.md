# ESP32 — Dashboard WiFi

El ESP32 (WROOM-32 DevKit) crea su propia red WiFi y sirve un dashboard web. Hace de **puente** entre el celular y la Creality: el control sigue corriendo en la Creality y el WiFi nunca entra al lazo.

```
Celular (navegador) ◄─ WiFi / WebSocket ─► ESP32 ◄─ UART 460800 ─► Creality 4.2.2 (LQR 500 Hz)
```

## Uso

1. Encender todo.
2. En el celular, conectarse a la red **`Pendulo-Invertido`** (contraseña **`pendulo123`**).
3. Abrir **http://192.168.4.1**
4. Si el celular avisa "sin internet", elegir **mantener conexión** (y, si hace falta, apagar datos móviles).

No requiere internet ni la red de la escuela; la página está embebida en el ESP32 (sin librerías externas).

**Sin ESP32 (por el cable USB):** con la Creality conectada a la PC, abrir `esp32/web/index.html` con doble clic en **Chrome o Edge**, tocar «toca aquí para conectar USB» y elegir el puerto de la Creality (cerrar antes el monitor serie de PlatformIO). Es el mismo dashboard, a 50 Hz; «Guardar» deja la calibración en ese navegador y la manda cada vez que se conecta o la Creality reinicia.

Si se usa el ESP32, alimentarlo con su propio cargador USB y no del pin 10 de EXP1: comparte los 5 V con el encoder θ y los picos del WiFi le hacen perder cuentas.

## Dashboard

- Estado, θ, x, a en grande
- «Qué está pasando»: explica el estado actual y, si hay FALLA, la causa
- Ley de control en vivo (cuánto pide cada término de K) y plano de fase θ–ω con la energía del swing-up
- «¿Cómo funciona?»: diagrama, modelo con los α y β actuales, LQR, swing-up, calibración y seguridad
- Checklist «Arranque desde cero» para el día de la demo
- Referencias: onda cuadrada (`w`), rampa ±8 cm con feedforward, ida y vuelta en ~5 s (`v`), centro y a mano
- «Habilitar / Subir» empieza a grabar y «DESHABILITAR» detiene; «Exportar» baja la corrida (CSV) con un script de Python o MATLAB: polos, θ/a, LQR continuo y discreto, lugar de las raíces, Bode, respuestas y real contra simulación
- Gráficas en vivo (10 s): θ, x vs x_ref, a — ~100 muestras/s
- Botones: **DESHABILITAR**, Homing, x = 0, Habilitar / Subir (con la varilla colgando hace el swing-up), Calibrar θ, Onda cuadrada, Info
- **Calibrar varilla** (ver abajo)
- Slider de referencia (±150 mm)
- Ganancias K editables en vivo
- Grabar y descargar CSV (para Python)
- Log de mensajes de la placa

> El paro de emergencia **físico** sigue siendo obligatorio. El WiFi puede cortarse.

## Calibrar varilla

Al cambiar la varilla o la masa de la punta: dejarla colgando quieta y tocar **Calibrar** (~1 min).

1. El dashboard pone el encoder en cero (`c`), hace homing (`h`) y espera a que la varilla quede quieta.
2. La Creality mece la varilla ±1 cm con un barrido de 0.5 a 3 Hz durante 10 s y la deja oscilar libre 6 s (comando `y`, estado IDENT).
3. El navegador identifica α, β y la fricción del pivote por mínimos cuadrados (igual que `python/identificar.py`), diseña el LQR (igual que `python/diseno_lqr.py`), escala `FC_A` y `SU_E0` con la fricción medida y busca las ganancias del swing-up simulando el firmware con el modelo identificado (96 combinaciones × 3 fricciones).
4. Muestra el resultado. **Probar** lo manda a la Creality hasta que se reinicie; **Guardar** además lo guarda en el ESP32, que lo vuelve a mandar cada vez que arrancan. **De fábrica** borra lo guardado y regresa a los valores compilados.

«Descargar CSV» después de calibrar baja los datos de la identificación.

## Latencia

| Tramo | Tiempo |
|---|---|
| Creality → ESP32 (460800 baud) | ~1.5 ms |
| Agrupación de muestras | 0–40 ms |
| WiFi (WebSocket, sin ahorro de energía) | 5–30 ms |
| Dibujo en el celular | ~16 ms |
| **Total** | **~30–90 ms** |

## Compilar y cargar

```bash
cd esp32
pio run -t upload
pio device monitor      # muestra la IP y los mensajes de la placa
```

`web/index.html` es la página; `web/generar.py` la convierte a `include/pagina.h` en cada compilación.
Para editar la interfaz sin el ESP32: abrir `web/index.html` en el navegador (mostrará "desconectado").

## Configuración (`src/main.cpp`)

| Constante | Valor | |
|---|---|---|
| `AP_SSID` / `AP_PASS` | Pendulo-Invertido / pendulo123 | Cambiar si hay varios equipos |
| `AP_CANAL` | 6 | Cambiar si hay interferencia |
| `PIN_RX2` / `PIN_TX2` | GPIO16 / GPIO17 | UART2 |
| `BAUD_LINK` | 460800 | Igual a `BAUD_ESP` en `firmware/include/config.h` |

## Protocolo

- Creality → ESP32: líneas CSV `t_ms,x,v,theta,omega,a,x_ref,estado` y mensajes que empiezan con `#`.
- ESP32 → celular: `T` + lote de líneas CSV cada 40 ms; `M` + mensaje.
- Celular → ESP32 → Creality: los mismos comandos del puerto USB (`h`, `e`, `d`, `r0.05`, `k-13.8,-11,-49.7,-8`, `P...`, `y`, ...).
- `*k...` / `*P...`: el ESP32 lo manda y además lo guarda (NVS); lo reenvía al arrancar y cuando la Creality reinicia. `!borrar` borra lo guardado y manda `Pd`.
- Si el ESP32 no recibe datos por 1 s, envía `t1` para activar la telemetría.
