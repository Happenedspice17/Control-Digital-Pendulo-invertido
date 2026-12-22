<div align="center">

<img src="docs/assets/banner.svg" alt="Péndulo invertido con control digital" width="100%">

### Péndulo sobre carro con motor a pasos, controlado a 500 Hz en una Creality 4.2.2

![Estado](https://img.shields.io/badge/estado-terminado_%28dic_2026%29-2ea44f?style=for-the-badge)
[![CI](https://img.shields.io/github/actions/workflow/status/Happenedspice17/Control-Digital-Pendulo-invertido/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/Happenedspice17/Control-Digital-Pendulo-invertido/actions/workflows/ci.yml)
![Licencia](https://img.shields.io/badge/licencia-GPL--3.0-blue?style=for-the-badge)

![STM32](https://img.shields.io/badge/STM32-F103RCT6-03234B?logo=stmicroelectronics&logoColor=white)
![PlatformIO](https://img.shields.io/badge/PlatformIO-firmware-F5822A?logo=platformio&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![MATLAB](https://img.shields.io/badge/MATLAB%20%2F%20Octave-identificaci%C3%B3n-0076A8?logo=mathworks&logoColor=white)

</div>

Péndulo invertido sobre un carro con motor a pasos, controlado en una placa Creality 4.2.2 (STM32F103RCT6) a 500 Hz con LQR discreto, observador de Kalman, swing-up por energía y rescate por Lyapunov. Incluye identificación, simulación, firmware, dashboard web por USB y piezas de CAD. Proyecto universitario de control digital.

![Swing-up y balanceo medidos en la placa](docs/reporte/fig/experimental_nuevo.png)

*Izquierda: swing-up desde colgando (4 de 4). Derecha: onda cuadrada de ±40 mm con feedforward por salida plana.*

## 📑 Índice

[Resultados](#resultados-en-la-placa) · [Qué hace](#qué-hace) · [Arquitectura](#arquitectura) · [Inicio rápido](#inicio-rápido) ·
[Estructura](#estructura) · [Documentación](#documentación) · [Validación](#validación) · [Datos y scripts](#datos-y-scripts) ·
[Seguridad](#seguridad) · [Para Claude y otras IAs](#para-claude-y-otras-ias) · [Licencia](#licencia)

## Resultados en la placa

| Métrica | Antes | Ahora |
|---|---|---|
| Oscilación del péndulo, θ rms (mejor ventana de 8 s) | 0.9° | **0.076°** |
| Posición del carro en ventana quieta | 10–15 mm | **±0.5 mm** |
| Oscilación de 2.6 Hz por sobrecompensar la fricción | presente | **0.8 Hz lenta, y ±0.5 mm en reposo con la varilla nueva** |
| Balanceo continuo sin caídas | 77 s | **207 s** |
| Rescates tras golpes | — | **13 de 13 atrapados**, con golpes de hasta 7.6 rad/s |
| Envolvente del motor medida (a v = 0 / a v máx.) | — | **7.2 / 6.4 m/s²** |

## Qué hace

- **Balance LQR** a 500 Hz: el controlador pide aceleración al carro y el firmware la integra a velocidad y frecuencia de pasos.
- **Swing-up por energía**: levanta el péndulo desde colgando; opción de dar vueltas completas antes de atraparlo (`L2`).
- **Rescate por Lyapunov**: si el péndulo sale de la región de captura (V > C_CAP o |θ| > 30°), lo deja caer y lo vuelve a atrapar del lado que llegue.
- **Observador de Kalman**: estima la velocidad angular sin derivar el encoder.
- **Feedforward por salida plana**: referencias de posición (onda cuadrada, rampa, traslados) con un gobernador que las limita a lo que el motor puede seguir.
- **Rutinas**: looping, baile, traslado rápido, golpe programado y bajar el péndulo.
- **Diagnóstico**: Bode del lazo medido en vivo, caja negra de 3.5 s a 500 Hz, prueba del motor, retardo artificial en vivo, matrices del control, reto de empujones y prueba estadística.

## Arquitectura

```mermaid
flowchart LR
    subgraph Sensores
        T["Encoder θ<br/>(péndulo)"]
        X["Encoder x<br/>(carro)"]
        F["Final de carrera<br/>(homing)"]
    end

    subgraph Placa["Creality 4.2.2 · STM32F103RCT6"]
        C["Lazo de control<br/>500 Hz: observador + LQR<br/>+ swing-up + rescate"]
    end

    M["Driver y motor a pasos"]
    K["Carro + péndulo"]
    D["Dashboard web<br/>(Chrome / Edge, Web Serial)"]

    T --> C
    X --> C
    F --> C
    C --> M --> K
    C <-->|"USB 460800 baud<br/>telemetría 100 Hz"| D
```

El dashboard solo observa y manda comandos: el control corre completo en la placa.

## Inicio rápido

> **Antes de cualquier prueba, verifica que el paro de emergencia físico funcione.** Ver [Seguridad](#seguridad).

1. **Cargar el firmware** con PlatformIO. La primera carga va por microSD (ver [firmware/README.md](firmware/README.md)); después, por USB:

   ```bash
   platformio run -d firmware -t upload
   ```

2. **Abrir `dashboard/index.html`** con Chrome o Edge. Cierra antes el monitor serie de PlatformIO (el puerto solo lo usa uno), toca «toca aquí para conectar USB» y elige el puerto *USB-SERIAL CH340* de la Creality.
3. **Homing**: el carro busca el final de carrera izquierdo y se centra en x = 0.
4. **Calibrar** (solo si cambiaste la varilla o la masa de la punta): deja el péndulo colgando quieto y toca el botón (~1 min).
5. **Subir**: el swing-up lleva el péndulo arriba y lo atrapa con el balance LQR.

## Estructura

| Carpeta | Contenido |
|---|---|
| `firmware/` | Firmware para la Creality 4.2.2 (PlatformIO): ley de control en C puro (`src/ley.c`), máquina de estados, comandos serie |
| `dashboard/` | Dashboard web por USB (`index.html`, Web Serial, sin instalación) |
| `python/` | Diseño LQR (`diseno_lqr.py`, genera `gains.h`), simulación SIL (`sil.py`), identificación, swing-up, verificación de parámetros |
| `matlab/` | Identificación, diseño, simulación no lineal y figuras del reporte (MATLAB / Octave) |
| `cad/` | Piezas impresas en OpenSCAD (`pendulo.scad`) y STL listos para imprimir |
| `docs/` | Reporte, manual, mini manual, folleto, BOM, ensamble, conexiones y puesta en marcha |
| `data/` | Telemetría cruda de los experimentos |
| `tools/` | `datos.py` (datos en un comando) y `mapa.py` (genera `MAPA.md`) |

## Documentación

- [Reporte escrito (PDF)](docs/reporte/reporte.pdf)
- [Manual y resumen para entregar (PDF, 3 págs., blanco y negro)](docs/manual/manual.pdf)
- [Mini manual de operación (1 hoja)](docs/mini_manual/mini_manual.pdf)
- [Folleto](docs/folleto/folleto.pdf)
- [Puesta en marcha](docs/PUESTA_EN_MARCHA.md) · [Conexiones](docs/CONEXIONES.md) · [Ensamble](docs/ENSAMBLE.md)
- [BOM final](docs/BOM.md) · [Opciones evaluadas](docs/BOM_opciones.md)
- [Firmware](firmware/README.md) · [Dashboard](dashboard/README.md) · [Piezas impresas](cad/README.md)
- [Historial de cambios y revisiones](docs/CAMBIOS.md)

## Validación

- **Simulación SIL** (`python/sil.py`): simula el firmware con el mismo código de control de `firmware/src/ley.c`, compilado en Python, sobre la planta identificada.
- **Verificación de parámetros** (`python/verificar_parametros.py`): revisa la consistencia de los parámetros de la planta y las ganancias.
- **Integración continua** (GitHub Actions, en cada push y pull request): compila el firmware con `pio run` y ejecuta `verificar_parametros.py` y `sil.py --check`.

Dependencias de Python: `pip install -r python/requirements.txt`.

## Datos y scripts

`tools/datos.py` lee los datos sin abrir archivos a mano; `MAPA.md` (generado por `tools/mapa.py`) es el mapa del repo:

| Comando | Qué da |
|---|---|
| `python3 tools/datos.py log <archivo>` | Tiempo por estado, tramos de balance, swing-ups y rescates atrapados, mejor ventana de 8 s (θ rms, carro ±mm, a rms, a máx) |
| `python3 tools/datos.py lista` | Archivos de `data/` con filas y duración |
| `python3 tools/datos.py params` | Valores vigentes de `python/parametros.py` |
| `python3 tools/datos.py check` | `verificar_parametros.py` + `sil.py --check` (como en CI) + sintaxis JS del dashboard |
| `python3 tools/mapa.py [carpeta]` | Regenera `MAPA.md` o da el detalle de una carpeta |

Agrega `--json` a `log`, `lista` y `params` para salida de máquina.

## Seguridad

> **El paro de emergencia físico es obligatorio.** El firmware tiene protecciones (watchdog, límite de aceleración, estado FALLA por switch o pasos perdidos), pero no sustituyen un paro físico al alcance de la mano y una fuente que se pueda desconectar. Mantén el carro lejos de los extremos del riel durante las pruebas.

## Para Claude y otras IAs

Lee [`MAPA.md`](MAPA.md) y [`CLAUDE.md`](CLAUDE.md) antes de explorar. Usa `python3 tools/mapa.py <carpeta|archivo>` para ubicar código y `python3 tools/datos.py` para leer datos y verificar (`check`) en vez de abrir archivos grandes. Las ganancias salen de `python/diseno_lqr.py`; no edites `gains.h` a mano.

## Licencia

[GPL-3.0](LICENSE).
