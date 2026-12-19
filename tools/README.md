# Herramientas de datos

Scripts de una sola entrada para leer los datos del péndulo y moverse por el repo sin abrir archivos a mano.

| Script | Qué hace |
|---|---|
| `datos.py` | `log` (métricas de una corrida), `lista` (archivos de `data/`), `params` (`python/parametros.py`), `check` (`verificar_parametros.py` + `sil.py --check` + sintaxis JS del dashboard) |
| `mapa.py` | Genera `MAPA.md`; `mapa.py <carpeta>` / `<archivo>` / `def <nombre>` / `usa <texto>` / `costo` (contexto fijo de Claude) |
