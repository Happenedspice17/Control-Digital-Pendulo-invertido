# Péndulo invertido — instrucciones para Claude

Péndulo sobre carro, Creality 4.2.2 (STM32F103**RCT6**, no RET6), motor a pasos, 2 encoders, LQR a 500 Hz. Detalle en `README.md`.

## Trabajo completo
Charles no revisa GitHub: lo que entregues es lo que queda. Por eso:
- **Termina, no te detengas en el primer paso.** Una tarea acaba cuando el resultado existe y lo verificaste: corre el script, la prueba, el render o el export, lee la salida y arregla lo que falle antes de reportar.
- **Si algo falla, busca otra vía** (otro comando, otro script, otra fuente) antes de decir que no se puede. Di qué probaste.
- **Decide tú lo reversible** (nombres, carpetas, formato, el valor por defecto razonable) y di en una línea qué elegiste. Pregunta solo lo que cuesta dinero, se publica o no se puede deshacer.
- **PRs:** rama → commit → PR → espera los checks → si están verdes, haz merge tú (squash) y borra la rama. Si un check falla, arréglalo en la misma rama; no lo desactives. Nunca push directo ni force-push a `main`.
- **Deja el repo mejor que como lo encontraste:** si falta una ruta, un script o una regla, o una está mal, arréglala en el mismo PR (tabla "Pide → Haz", `tools/README.md`, `MAPA.md`).
- **Cierra con el siguiente paso:** al reportar, di qué sigue; si es reversible y está dentro del repo, hazlo.

## Reglas del proyecto
- Cambio mínimo que resuelva todo. Nunca recortes validación, protecciones del firmware ni la calibración que el hardware necesita.
- `firmware/src/ley.c` es la misma ley que simula `python/sil.py`: si tocas una, corre `check`.
- Ganancias: `python/parametros.py` → `python/diseno_lqr.py` → `firmware/include/gains.h`. No edites `gains.h` a mano.
- Cada cambio de firmware, control o piezas va arriba en `docs/CAMBIOS.md` (qué, por qué, si afecta algo ya impreso o cableado).
- Si cambias un `.tex` de `docs/`, recompila su PDF (`pdflatex`) en la misma carpeta y súbelo junto.
- `data/` es telemetría cruda: no se edita ni se borra.

## Rutas: lee MAPA.md antes de explorar
`MAPA.md` es el mapa (una línea por carpeta). No recorras el repo con find/ls ni leas archivos completos que la ruta no pide:
- carpeta: `python3 tools/mapa.py <carpeta>` · archivo: `python3 tools/mapa.py <archivo>` (funciones o títulos con líneas) y lee solo ese rango
- dónde se define: `python3 tools/mapa.py def <nombre>` · quién lo usa: `python3 tools/mapa.py usa <texto>`

Tras crear, mover o borrar archivos corre `python3 tools/mapa.py` y sube `MAPA.md`. Si una tarea se repite y no tiene ruta, agrégala a la tabla.

## Ahorro de tokens
Script antes que subagente. Sin `graphify`, reportes de grafo ni Repomix. Contexto fijo bajo 15 KB: `python3 tools/mapa.py costo`.

## Datos: scripts primero
Todo dato que entra o sale (logs, parámetros, checks) va por `python3 tools/datos.py`. No leas logs grandes completos: usa `log`/`lista`. Si una operación se repite y no hay script, agrégala como subcomando de `tools/datos.py`, a la tabla y a `tools/README.md`. Estándar: repo `Happenedspice17/plantilla-proyectos` (su `ESTANDAR.md`).

| Pide | Haz |
|---|---|
| ¿Dónde está algo? | `MAPA.md` → `mapa.py <carpeta>` → `mapa.py <archivo>` |
| ¿Dónde se define / quién usa X? | `python3 tools/mapa.py def X` · `usa X` |
| ¿Cuánto contexto carga el repo? | `python3 tools/mapa.py costo` |
| ¿Cómo salió una corrida? | `python3 tools/datos.py log data/<archivo> [--ventana 8] [--json]` |
| ¿Qué datos hay? | `python3 tools/datos.py lista` |
| Parámetros vigentes | `python3 tools/datos.py params` |
| Verificar antes de un PR | `python3 tools/datos.py check` (parámetros + SIL + JS del dashboard; ~2–3 min) |
| Compilar firmware | `pio run -d firmware` (si no hay `pio` aquí, lo compila CI en el PR) |
| Regenerar ganancias | `cd python && python3 diseno_lqr.py --sin-anim` (necesita `pip install -r python/requirements.txt`) |
| Simular swing-up | `cd python && python3 swingup.py --sin-anim` |
| Identificar la planta | `python3 python/identificar.py` · física + red: `python3 python/modelo_ml.py data/<log>` |
| Regenerar STL y vistas de ensamble | `cad/vistas.sh` (necesita openscad) |
| Capturar telemetría nueva | `python3 python/telemetria.py <puerto> <segundos>` → `datos.py log python/telemetria.csv` |

## Terminado es
- **Firmware / ley de control:** `datos.py check` en OK, CI verde (compila con `pio run`), entrada en `docs/CAMBIOS.md`.
- **Parámetros o ganancias:** `diseno_lqr.py` corrido, `gains.h` regenerado, `check` en OK.
- **Análisis de una corrida:** números de `datos.py log` (θ rms, carro ±mm, rescates) comparados con la tabla "Resultados" del README.
- **Piezas CAD:** STL regenerados desde el `.scad`; `cad/README.md` al día si cambió una medida.
- **Docs:** PDF recompilado y enlaces del README funcionando.
