# Graph Report - Control-Digital-Pendulo-invertido  (2026-11-30)

## Corpus Check
- 44 files · ~50,980 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 26 file(s) not represented in the graph (top: .stl 11, .csv 5, (none) 3)
- WARNING: 26 of 94 files seen (28%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 289 nodes · 367 edges · 27 communities (22 shown, 5 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c0796e7a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- firmware/src/main.cpp
- BOM — Opciones evaluadas (referencia)
- esp32/src/main.cpp
- Conexiones — Mecánicas y Eléctricas
- Firmware — Creality 4.2.2 (STM32F103RET6)
- BOM_opciones.md
- BOM final — Péndulo invertido sobre carro
- diseno_lqr.py
- Estado
- Puerto
- Manual de ensamble
- CLAUDE.md
- .claude/CLAUDE.md
- Ponytail Help
- ponytail-audit/SKILL.md
- Ponytail Gain
- ponytail-review/SKILL.md
- Ponytail
- ponytail-debt/SKILL.md
- Cableado y firmware
- ESP32 — Dashboard WiFi
- Puesta en marcha
- numpy
- data/README.md
- Modelo de dinámica del péndulo (física + red neuronal)
- vistas.sh

## God Nodes (most connected - your core abstractions)
1. `comando()` - 17 edges
2. `Manual de ensamble` - 15 edges
3. `Puesta en marcha` - 11 edges
4. `control()` - 11 edges
5. `BOM — Opciones evaluadas (referencia)` - 11 edges
6. `8. Pruebas, una por una` - 9 edges
7. `Estado` - 9 edges
8. `Historial de cambios y revisiones` - 8 edges
9. `Cableado y firmware` - 8 edges
10. `Ponytail Help` - 8 edges

## Surprising Connections (you probably didn't know these)
- `comando()` --references--> `Puerto`  [EXTRACTED]
  firmware/src/main.cpp → firmware/src/main.cpp  _Bridges community 9 → community 0_
- `cambiar()` --references--> `Estado`  [EXTRACTED]
  firmware/src/main.cpp → firmware/src/main.cpp  _Bridges community 8 → community 0_

## Import Cycles
- None detected.

## Communities (27 total, 5 thin omitted)

### Community 0 - "firmware/src/main.cpp"
Cohesion: 0.12
Nodes (28): aBootloader(), Ambos, ayuda(), cambiar(), comando(), control(), encCero(), encInit() (+20 more)

### Community 1 - "BOM — Opciones evaluadas (referencia)"
Cohesion: 0.14
Nodes (14): 10. Dashboard WiFi (ESP32), 1. Selección de actuador, 2.1 Control y electrónica, 2.2 Mecánica, 2.3 Opción A+ (stepper de lazo cerrado), 2. BOM — Opción A: Stepper (recomendada), 3. BOM — Opción B: Motor DC con encoder (control por fuerza), 4. Herramientas / consumibles (+6 more)

### Community 2 - "esp32/src/main.cpp"
Cohesion: 0.20
Nodes (4): loop(), mandarGuardados(), onWs(), setup()

### Community 3 - "Conexiones — Mecánicas y Eléctricas"
Cohesion: 0.20
Nodes (10): 1. Mecánica, 2. Eléctrica, 3. ESP32 (dashboard WiFi), Conexiones — Mecánicas y Eléctricas, Detalle de conectores, Idea clave, Reglas de montaje, Verificaciones antes de energizar (+2 more)

### Community 4 - "Firmware — Creality 4.2.2 (STM32F103RET6)"
Cohesion: 0.22
Nodes (9): Cableado, Comandos serie, Compilar y cargar, Filtro RC de los conectores de final de carrera, Firmware — Creality 4.2.2 (STM32F103RCT6), Máquina de estados, Opciones en `config.h`, Puesta en marcha (+1 more)

### Community 5 - "BOM_opciones.md"
Cohesion: 0.24
Nodes (5): Ajustar si no coincide, Cómo va, Piezas impresas, Revisado en el modelo, Control-Digital-Pendulo-invertido

### Community 6 - "BOM final — Péndulo invertido sobre carro"
Cohesion: 0.29
Nodes (7): 1. Electrónica y control, 2. Mecánica, 3. Cableado y seguridad, 4. Resumen de compra, 5. Herramientas, 6. Notas, BOM final — Péndulo invertido sobre carro

### Community 7 - "diseno_lqr.py"
Cohesion: 0.10
Nodes (5): entrar(), puerto(), f(), _prueba(), simular()

### Community 8 - "Estado"
Cohesion: 0.25
Nodes (8): Estado, BALANCE, FALLA, HOMING, IDENT, INACTIVO, LISTO, SUBIR

### Community 9 - "Puerto"
Cohesion: 0.33
Nodes (5): Puerto, buf, div, n, telem

### Community 10 - "Manual de ensamble"
Cohesion: 0.09
Nodes (22): 0. Antes de empezar, 10. Riel elevado y finales de carrera, 11. Cableado, 12. Revisión final antes de energizar, 13. Medidas para el control, 1. Encoder θ en el carro, 2. Ruedas del carro, 3. Base del clamp (+14 more)

### Community 14 - "Ponytail Help"
Cohesion: 0.22
Nodes (8): Band (Claude Code), Configure Default Mode, Deactivate, Levels, More, Ponytail Help, Skills, Update

### Community 15 - "ponytail-audit/SKILL.md"
Cohesion: 0.40
Nodes (4): 1. Map first, 2. Look for, 3. Check before you report, 4. Output

### Community 16 - "Ponytail Gain"
Cohesion: 0.40
Nodes (4): Boundaries, Honesty boundary, Ponytail Gain, Scoreboard

### Community 17 - "ponytail-review/SKILL.md"
Cohesion: 0.40
Nodes (4): 1. Understand first, 2. Look for, 3. Check before you report, 4. Output

### Community 18 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 19 - "ponytail-debt/SKILL.md"
Cohesion: 0.50
Nodes (3): Boundaries, Output, Scan

### Community 20 - "Cableado y firmware"
Cohesion: 0.09
Nodes (22): 5 V y GND compartidos por los dos encoders, Cableado y firmware, Conectores con su nombre real, Diseño mínimo (sin ejes, rodamientos ni acoples), Documentación final (reporte, manual, CAD), Documentación y herramientas, ESP32 alimentado desde la placa, Estado actual (+14 more)

### Community 21 - "ESP32 — Dashboard WiFi"
Cohesion: 0.25
Nodes (8): Calibrar varilla, Compilar y cargar, Configuración (`src/main.cpp`), Dashboard, ESP32 — Dashboard WiFi, Latencia, Protocolo, Uso

### Community 22 - "Puesta en marcha"
Cohesion: 0.11
Nodes (19): 10. Después, 1. Qué necesitas, 2. Instalar el software, 3. Bajar el código, 4. Abrir y compilar el firmware, 5. Revisar la placa antes de conectar nada, 6. Cargar el firmware con la microSD, 7. Primer contacto (+11 more)

### Community 23 - "numpy"
Cohesion: 0.17
Nodes (9): regresores(), ajustar(), dw_modelo(), feats(), fisica_X(), leer(), r2(), regresores() (+1 more)

### Community 25 - "Modelo de dinámica del péndulo (física + red neuronal)"
Cohesion: 0.40
Nodes (4): Conclusión, Modelo de dinámica del péndulo (física + red neuronal), Parámetros físicos (todos los datos), Validación dejando cada tramo fuera

## Knowledge Gaps
- **11 isolated node(s):** `BALANCE`, `FALLA`, `HOMING`, `IDENT`, `INACTIVO` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 180 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manual de ensamble` connect `Manual de ensamble` to `BOM_opciones.md`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **What connects `BALANCE`, `FALLA`, `HOMING` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `firmware/src/main.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.11861861861861862 - nodes in this community are weakly interconnected._
- **Why does `Historial de cambios y revisiones` connect `Cableado y firmware` to `BOM_opciones.md`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `BOM — Opciones evaluadas (referencia)` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `Puesta en marcha` connect `Puesta en marcha` to `BOM_opciones.md`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `diseno_lqr.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._