# Graph Report - Control-Digital-Pendulo-invertido  (2026-11-28)

## Corpus Check
- 26 files · ~17,109 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: .stl 7, (none) 3, .ini 2)

## Summary
- 216 nodes · 254 edges · 22 communities (17 shown, 5 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7482cb3e`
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

## God Nodes (most connected - your core abstractions)
1. `Manual de ensamble` - 15 edges
2. `comando()` - 13 edges
3. `control()` - 11 edges
4. `BOM — Opciones evaluadas (referencia)` - 11 edges
5. `Firmware — Creality 4.2.2 (STM32F103RCT6)` - 8 edges
6. `Ponytail Help` - 8 edges
7. `Estado` - 7 edges
8. `Puerto` - 7 edges
9. `BOM final — Péndulo invertido sobre carro` - 7 edges
10. `Historial de cambios y revisiones` - 7 edges

## Surprising Connections (you probably didn't know these)
- `cambiar()` --references--> `Estado`  [EXTRACTED]
  firmware/src/main.cpp → firmware/src/main.cpp  _Bridges community 8 → community 0_
- `comando()` --references--> `Puerto`  [EXTRACTED]
  firmware/src/main.cpp → firmware/src/main.cpp  _Bridges community 9 → community 0_

## Import Cycles
- None detected.

## Communities (22 total, 5 thin omitted)

### Community 0 - "firmware/src/main.cpp"
Cohesion: 0.13
Nodes (23): Ambos, ayuda(), cambiar(), comando(), control(), encCero(), encInit(), encLeer() (+15 more)

### Community 1 - "BOM — Opciones evaluadas (referencia)"
Cohesion: 0.14
Nodes (14): 10. Dashboard WiFi (ESP32), 1. Selección de actuador, 2.1 Control y electrónica, 2.2 Mecánica, 2.3 Opción A+ (stepper de lazo cerrado), 2. BOM — Opción A: Stepper (recomendada), 3. BOM — Opción B: Motor DC con encoder (control por fuerza), 4. Herramientas / consumibles (+6 more)

### Community 3 - "Conexiones — Mecánicas y Eléctricas"
Cohesion: 0.20
Nodes (10): 1. Mecánica, 2. Eléctrica, 3. ESP32 (dashboard WiFi), Conexiones — Mecánicas y Eléctricas, Detalle de conectores, Idea clave, Reglas de montaje, Verificaciones antes de energizar (+2 more)

### Community 4 - "Firmware — Creality 4.2.2 (STM32F103RET6)"
Cohesion: 0.22
Nodes (9): Cableado, Comandos serie, Compilar y cargar, Filtro RC de los conectores de final de carrera, Firmware — Creality 4.2.2 (STM32F103RCT6), Máquina de estados, Opciones en `config.h`, Puesta en marcha (+1 more)

### Community 5 - "BOM_opciones.md"
Cohesion: 0.25
Nodes (5): Ajustar si no coincide, Cómo va, Piezas impresas, Revisado en el modelo, Control-Digital-Pendulo-invertido

### Community 6 - "BOM final — Péndulo invertido sobre carro"
Cohesion: 0.29
Nodes (7): 1. Electrónica y control, 2. Mecánica, 3. Cableado y seguridad, 4. Resumen de compra, 5. Herramientas, 6. Notas, BOM final — Péndulo invertido sobre carro

### Community 8 - "Estado"
Cohesion: 0.33
Nodes (6): Estado, BALANCE, FALLA, HOMING, INACTIVO, LISTO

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
Cohesion: 0.11
Nodes (19): 5 V y GND compartidos por los dos encoders, Cableado y firmware, Conectores con su nombre real, Diseño mínimo (sin ejes, rodamientos ni acoples), Documentación y herramientas, ESP32 alimentado desde la placa, Estado actual, Historial de cambios y revisiones (+11 more)

### Community 21 - "ESP32 — Dashboard WiFi"
Cohesion: 0.29
Nodes (7): Compilar y cargar, Configuración (`src/main.cpp`), Dashboard, ESP32 — Dashboard WiFi, Latencia, Protocolo, Uso

## Knowledge Gaps
- **9 isolated node(s):** `INACTIVO`, `HOMING`, `LISTO`, `BALANCE`, `FALLA` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 145 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manual de ensamble` connect `Manual de ensamble` to `BOM_opciones.md`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **What connects `INACTIVO`, `HOMING`, `LISTO` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `firmware/src/main.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.1310483870967742 - nodes in this community are weakly interconnected._
- **Why does `Historial de cambios y revisiones` connect `Cableado y firmware` to `BOM_opciones.md`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Should `BOM — Opciones evaluadas (referencia)` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `BOM — Opciones evaluadas (referencia)` connect `BOM — Opciones evaluadas (referencia)` to `BOM_opciones.md`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Should `diseno_lqr.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11578947368421053 - nodes in this community are weakly interconnected._