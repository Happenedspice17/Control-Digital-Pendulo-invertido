# Graph Report - Control-Digital-Pendulo-invertido  (2026-12-01)

## Corpus Check
- 48 files · ~67,956 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 26 file(s) not represented in the graph (top: .stl 11, .csv 5, (none) 3)
- WARNING: 26 of 102 files seen (25%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 385 nodes · 595 edges · 27 communities (22 shown, 5 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 40 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `536b342d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- firmware/src/main.cpp
- BOM — Opciones evaluadas (referencia)
- 1. Mecánica
- Salida
- Firmware — Creality 4.2.2 (STM32F103RET6)
- BOM_opciones.md
- sil.py
- diseno_lqr.py
- Estado
- ley.c
- Manual de ensamble
- CLAUDE.md
- .claude/CLAUDE.md
- steps
- Ponytail Help
- ponytail-audit/SKILL.md
- Ponytail Gain
- ponytail-review/SKILL.md
- Ponytail
- ponytail-debt/SKILL.md
- Cableado y firmware
- subprocess
- Puesta en marcha
- numpy
- data/README.md
- Modelo de dinámica del péndulo (física + red neuronal)
- vistas.sh

## God Nodes (most connected - your core abstractions)
1. `control()` - 30 edges
2. `comando()` - 21 edges
3. `principal()` - 19 edges
4. `Sim` - 15 edges
5. `Historial de cambios y revisiones` - 15 edges
6. `Manual de ensamble` - 15 edges
7. `Estado` - 11 edges
8. `swingup()` - 11 edges
9. `Puesta en marcha` - 11 edges
10. `bode_medido()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `Qué tiene` --references--> `control()`  [INFERRED]
  dashboard/README.md → firmware/src/main.cpp
- `Solo USB y salida serie que no frena el control` --references--> `control()`  [INFERRED]
  docs/CAMBIOS.md → firmware/src/main.cpp
- `Gobernador: tope de velocidad` --references--> `ley_ff_vpico()`  [INFERRED]
  docs/CAMBIOS.md → firmware/src/ley.c
- `Comandos serie` --references--> `control()`  [INFERRED]
  firmware/README.md → firmware/src/main.cpp
- `Protecciones` --references--> `control()`  [INFERRED]
  firmware/README.md → firmware/src/main.cpp

## Import Cycles
- None detected.

## Communities (27 total, 5 thin omitted)

### Community 0 - "firmware/src/main.cpp"
Cohesion: 0.09
Nodes (40): bode_acum(), bode_iniciar(), bode_resultado(), aBootloader(), ayuda(), bkpAcceso(), bodeTicks(), cajaDescargar() (+32 more)

### Community 1 - "BOM — Opciones evaluadas (referencia)"
Cohesion: 0.15
Nodes (13): 1. Selección de actuador, 2.1 Control y electrónica, 2.2 Mecánica, 2.3 Opción A+ (stepper de lazo cerrado), 2. BOM — Opción A: Stepper (recomendada), 3. BOM — Opción B: Motor DC con encoder (control por fuerza), 4. Herramientas / consumibles, 5. Asignación de pines (Arduino Mega, opción A) (+5 more)

### Community 2 - "1. Mecánica"
Cohesion: 0.22
Nodes (9): 1. Mecánica, 2. Eléctrica, Conexiones — Mecánicas y Eléctricas, Detalle de conectores, Idea clave, Reglas de montaje, Verificaciones antes de energizar, Vista frontal (todo el sistema) (+1 more)

### Community 3 - "Salida"
Cohesion: 0.40
Nodes (3): Salida, b, n

### Community 4 - "Firmware — Creality 4.2.2 (STM32F103RET6)"
Cohesion: 0.18
Nodes (11): Cableado, Comandos serie, Compilar y cargar, Código, Filtro RC de los conectores de final de carrera, Firmware — Creality 4.2.2 (STM32F103RCT6), Máquina de estados, Opciones en `config.h` (+3 more)

### Community 5 - "BOM_opciones.md"
Cohesion: 0.10
Nodes (16): Ajustar si no coincide, Cómo va, Piezas impresas, Revisado en el modelo, Calibrar varilla, Dashboard (USB), Qué tiene, Uso (+8 more)

### Community 6 - "sil.py"
Cohesion: 0.11
Nodes (26): baile(), fn(), bajar(), fn(), Bode, bode_medido(), bode_teorico(), compilar() (+18 more)

### Community 7 - "diseno_lqr.py"
Cohesion: 0.07
Nodes (6): entrar(), puerto(), regresores(), f(), _prueba(), simular()

### Community 8 - "Estado"
Cohesion: 0.20
Nodes (10): Estado, BAJAR, BALANCE, FALLA, HOMING, IDENT, INACTIVO, LISTO (+2 more)

### Community 9 - "ley.c"
Cohesion: 0.10
Nodes (24): Gobernador: tope de velocidad, Bode, Obs, Ref, hurwitz(), ley_amax(), ley_bajar(), ley_balance() (+16 more)

### Community 10 - "Manual de ensamble"
Cohesion: 0.09
Nodes (22): 0. Antes de empezar, 10. Riel elevado y finales de carrera, 11. Cableado, 12. Revisión final antes de energizar, 13. Medidas para el control, 1. Encoder θ en el carro, 2. Ruedas del carro, 3. Base del clamp (+14 more)

### Community 13 - "steps"
Cohesion: 0.18
Nodes (13): runs-on, steps, jobs, firmware, sil, name, on, runs-on (+5 more)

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
Cohesion: 0.07
Nodes (28): 5 V y GND compartidos por los dos encoders, Cableado y firmware, Conectores con su nombre real, Dashboard: modo proyector, Diseño mínimo (sin ejes, rodamientos ni acoples), Documentación final (reporte, manual, CAD), Documentación y herramientas, ESP32 alimentado desde la placa (+20 more)

### Community 22 - "Puesta en marcha"
Cohesion: 0.11
Nodes (19): 10. Después, 1. Qué necesitas, 2. Instalar el software, 3. Bajar el código, 4. Abrir y compilar el firmware, 5. Revisar la placa antes de conectar nada, 6. Cargar el firmware con la microSD, 7. Primer contacto (+11 more)

### Community 23 - "numpy"
Cohesion: 0.22
Nodes (8): ajustar(), dw_modelo(), feats(), fisica_X(), leer(), r2(), regresores(), rollout()

### Community 25 - "Modelo de dinámica del péndulo (física + red neuronal)"
Cohesion: 0.40
Nodes (4): Conclusión, Modelo de dinámica del péndulo (física + red neuronal), Parámetros físicos (todos los datos), Validación dejando cada tramo fuera

## Knowledge Gaps
- **13 isolated node(s):** `INACTIVO`, `HOMING`, `LISTO`, `BALANCE`, `FALLA` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 194 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `control()` connect `firmware/src/main.cpp` to `ley.c`, `Firmware — Creality 4.2.2 (STM32F103RET6)`, `Cableado y firmware`, `BOM_opciones.md`?**
  _High betweenness centrality (0.246) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `control()` (e.g. with `Qué tiene` and `Solo USB y salida serie que no frena el control`) actually correct?**
  _`control()` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `INACTIVO`, `HOMING`, `LISTO` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `firmware/src/main.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.09131205673758866 - nodes in this community are weakly interconnected._
- **Why does `Historial de cambios y revisiones` connect `Cableado y firmware` to `ley.c`, `BOM_opciones.md`?**
  _High betweenness centrality (0.242) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `comando()` (e.g. with `bode_iniciar()` and `ley_k_valido()`) actually correct?**
  _`comando()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `BOM_opciones.md` be split into smaller, more focused modules?**
  _Cohesion score 0.10461538461538461 - nodes in this community are weakly interconnected._