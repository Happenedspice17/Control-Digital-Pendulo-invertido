# Graph Report - Control-Digital-Pendulo-invertido  (2026-11-15)

## Corpus Check
- 33 files · ~21,697 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: .step 9, .stl 8, (none) 3)
- WARNING: 22 of 65 files seen (34%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 245 nodes · 444 edges · 16 communities (13 shown, 3 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `10c90d8e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- firmware/src/main.cpp
- BOM — Opciones evaluadas (referencia)
- esp32/src/main.cpp
- BOM final — Péndulo invertido sobre carro
- Firmware — Creality 4.2.2 (STM32F103RET6)
- cyl
- pendulo.py
- Ponytail Help
- ponytail-audit/SKILL.md
- Ponytail Gain
- ponytail-review/SKILL.md
- CLAUDE.md
- .claude/CLAUDE.md
- geo.py
- Ponytail
- ponytail-debt/SKILL.md

## God Nodes (most connected - your core abstractions)
1. `cyl()` - 20 edges
2. `box()` - 18 edges
3. `estaticos()` - 14 edges
4. `fuse()` - 14 edges
5. `cut()` - 14 edges
6. `carro()` - 13 edges
7. `comando()` - 13 edges
8. `soporte_motor()` - 12 edges
9. `soporte_loca()` - 12 edges
10. `cubo()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `Medidas que el usuario DEBE verificar con calibrador (cambiar en `params.py`)` --references--> `carro()`  [INFERRED]
  cad/README.md → cad/parts.py
- `Orden de armado` --references--> `carro()`  [INFERRED]
  cad/README.md → cad/parts.py
- `Piezas impresas (STL en `out/stl/`)` --references--> `carro()`  [INFERRED]
  cad/README.md → cad/parts.py
- `Tornillería por pieza` --references--> `carro()`  [INFERRED]
  cad/README.md → cad/parts.py
- `Orden de armado` --references--> `pinza_bandera()`  [INFERRED]
  cad/README.md → cad/parts.py

## Import Cycles
- None detected.

## Communities (16 total, 3 thin omitted)

### Community 0 - "firmware/src/main.cpp"
Cohesion: 0.09
Nodes (33): Ambos, ayuda(), cambiar(), comando(), control(), encCero(), encInit(), encLeer() (+25 more)

### Community 1 - "BOM — Opciones evaluadas (referencia)"
Cohesion: 0.14
Nodes (14): 10. Dashboard WiFi (ESP32), 1. Selección de actuador, 2.1 Control y electrónica, 2.2 Mecánica, 2.3 Opción A+ (stepper de lazo cerrado), 2. BOM — Opción A: Stepper (recomendada), 3. BOM — Opción B: Motor DC con encoder (control por fuerza), 4. Herramientas / consumibles (+6 more)

### Community 3 - "BOM final — Péndulo invertido sobre carro"
Cohesion: 0.08
Nodes (23): 1. Electrónica y control, 2. Mecánica, 3. Cableado y seguridad, 4. Resumen de compra, 5. Herramientas, 6. Notas, BOM final — Péndulo invertido sobre carro, 1. Mecánica (+15 more)

### Community 4 - "Firmware — Creality 4.2.2 (STM32F103RET6)"
Cohesion: 0.25
Nodes (8): Cableado, Comandos serie, Compilar y cargar, Filtro RC de los conectores de final de carrera, Firmware — Creality 4.2.2 (STM32F103RET6), Máquina de estados, Puesta en marcha, Sintonización

### Community 5 - "cyl"
Cohesion: 0.12
Nodes (35): carro_local(), estaticos(), box(), cut(), cyl(), fuse(), slot_x(), correa() (+27 more)

### Community 6 - "pendulo.py"
Cohesion: 0.24
Nodes (4): c2d(), disenar(), env(), simular()

### Community 7 - "Ponytail Help"
Cohesion: 0.22
Nodes (8): Band (Claude Code), Configure Default Mode, Deactivate, Levels, More, Ponytail Help, Skills, Update

### Community 8 - "ponytail-audit/SKILL.md"
Cohesion: 0.40
Nodes (4): 1. Map first, 2. Look for, 3. Check before you report, 4. Output

### Community 9 - "Ponytail Gain"
Cohesion: 0.40
Nodes (4): Boundaries, Honesty boundary, Ponytail Gain, Scoreboard

### Community 10 - "ponytail-review/SKILL.md"
Cohesion: 0.40
Nodes (4): 1. Understand first, 2. Look for, 3. Check before you report, 4. Output

### Community 13 - "geo.py"
Cohesion: 0.09
Nodes (20): pendulo_local(), pose(), main(), par(), solapa(), todos(), main(), bbox() (+12 more)

### Community 14 - "Ponytail"
Cohesion: 0.40
Nodes (4): Before you write, Levels, Ponytail, The smallest complete change

### Community 15 - "ponytail-debt/SKILL.md"
Cohesion: 0.50
Nodes (3): Boundaries, Output, Scan

## Knowledge Gaps
- **10 isolated node(s):** `INACTIVO`, `HOMING`, `LISTO`, `BALANCE`, `FALLA` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 121 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CAD del péndulo invertido (CadQuery)` connect `cyl` to `BOM final — Péndulo invertido sobre carro`?**
  _High betweenness centrality (0.182) - this node is a cross-community bridge._
- **What connects `INACTIVO`, `HOMING`, `LISTO` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `firmware/src/main.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.0859465737514518 - nodes in this community are weakly interconnected._
- **Should `BOM — Opciones evaluadas (referencia)` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Should `BOM final — Péndulo invertido sobre carro` be split into smaller, more focused modules?**
  _Cohesion score 0.08275862068965517 - nodes in this community are weakly interconnected._
- **Should `cyl` be split into smaller, more focused modules?**
  _Cohesion score 0.1211840888066605 - nodes in this community are weakly interconnected._
- **Should `geo.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08599033816425121 - nodes in this community are weakly interconnected._