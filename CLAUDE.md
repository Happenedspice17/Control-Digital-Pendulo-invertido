## Flujo de trabajo

- Activar ponytail al iniciar cada sesión (`/ponytail full`) y seguir `.claude/skills/ponytail/SKILL.md`: el cambio más pequeño que resuelva todo; nunca recortar validación, seguridad ni la calibración que el hardware necesita.
- Usar graphify para preguntas sobre el código (reglas abajo). Si `graphify` no está instalado: `pip install graphifyy`.
- Cambios por rama + PR; no empujar directo a `main`.

## Datos: usar los scripts primero

Para leer logs, datos o parámetros corre `python/datos.py` antes de abrir archivos (un comando gasta muchos menos tokens que leer un log de miles de líneas):

- Métricas de una corrida (log del monitor, `telemetria.csv` o CSV de `data/`): `python python/datos.py log <archivo> [--ventana 8] [--json]`
- Qué hay en `data/`: `python python/datos.py lista`
- Parámetros vigentes: `python python/datos.py params`
- Checks de CI antes de un PR: `python python/datos.py check`

Si una lectura o escritura se repite y el script no la cubre, agrégala como subcomando de `datos.py` en vez de un script suelto.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
