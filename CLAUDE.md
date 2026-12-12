## Flujo de trabajo

- Activar ponytail al iniciar cada sesión (`/ponytail full`) y seguir `.claude/skills/ponytail/SKILL.md`: el cambio más pequeño que resuelva todo; nunca recortar validación, seguridad ni la calibración que el hardware necesita.
- Usar graphify para preguntas sobre el código (reglas abajo). Si `graphify` no está instalado: `pip install graphifyy`.
- Cambios por rama + PR; no empujar directo a `main`.

## Rutas: lee MAPA.md antes de explorar
`MAPA.md` es el mapa del repo (una línea por carpeta). Detalle de una carpeta: `python3 tools/mapa.py <carpeta>`. No recorras el repo con find/ls ni leas archivos que la ruta no pide. Tras crear, mover o borrar archivos corre `python3 tools/mapa.py` y sube `MAPA.md`. Si una tarea se repite y no tiene ruta, agrégala a la tabla de abajo. Para preguntas de código sigue valiendo graphify (abajo).

## Datos: scripts primero
Todo dato que entra o sale (logs, parámetros, checks) va por `python3 tools/datos.py`. No leas logs grandes completos: usa `log`/`lista`. Si una operación de datos se repite y no hay script, agrégala como subcomando de `tools/datos.py`, a la tabla y a `tools/README.md`. Estándar: `plantilla-proyectos` (ESTANDAR.md).

| Pide | Haz |
|---|---|
| ¿Dónde está algo? | `MAPA.md` → `python3 tools/mapa.py <carpeta>` |
| ¿Cómo salió una corrida? (log del monitor, `telemetria.csv`, CSV de `data/`) | `python3 tools/datos.py log <archivo> [--ventana 8] [--json]` |
| ¿Qué datos hay? | `python3 tools/datos.py lista` |
| Parámetros vigentes | `python3 tools/datos.py params` |
| Checks de CI antes de un PR | `python3 tools/datos.py check` |
| Capturar telemetría nueva | `python python/telemetria.py <puerto> <segundos>` → luego `datos.py log telemetria.csv` |

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
