# 🤖 Tareas Asignadas de OpenCode

**Contexto del Proyecto:** `NeuroBabySim` (Python/Pygame). Un simulador cognitivo donde un agente bebé aprende mediante Q-learning, grafos semánticos e interacción con un Cuidador impulsado por un SLM/Gemini API.
**Reglas Obligatorias:**
- NO elimines archivos existentes.
- Mantén el formato Markdown estándar.
- Usa codificación UTF-8.
- **IMPORTANTE:** Cuando termines cada subtarea, debes editar este mismo archivo y cambiar la casilla de `[ ]` a `[x]`.

---

## 🎯 Sprint Anterior: Fase 1 - Robustez y Refactorización (Semana 1) ✅
- [x] **Tarea 1: Tests para el módulo DataManager**
- [x] **Tarea 2: Tests para HeadlessSimulator**
- [x] **Tarea 3: Tests de Integración de Persistencia**
- [x] **Tarea 4: Automatización de Tests**

---

## 🎯 Sprint Actual: Fase 1 - Semana 2: Experimentación Base + Logging Mínimo
**Meta:** Obtener datos de referencia de V3 y asegurar que los logs permitan entender qué pasa internamente.

### 📝 Tareas Pendientes:

- [x] **Tarea 1: Logging Estructurado**
  - **Instrucción:** Reemplazar los `print()` más importantes por `logging.info()` y `logging.error()` en `agents/baby_agent_v3.py` y `main_v3.py`. Ver detalles en `instrucciones_gemini.md`.
  - **Entregable:** Logs con niveles (INFO, ERROR, WARNING) en la salida estándar con timestamps.
  - **Criterio de éxito:** Al ejecutar una simulación, se ven logs estructurados (timestamp, nivel, mensaje).

- [x] **Tarea 2: Experimento de Referencia V3**
  - **Instrucción:** Crear un script `test_scripts/run_baseline_v3.py` que ejecute un experimento: agente V3 en un mundo con comida y fuego, 1000 ticks, 10 repeticiones. Ver detalles en `instrucciones_gemini.md`.
  - **Entregable:** Datos guardados en `logs/experiments/` (archivo JSON).
  - **Criterio de éxito:** Los datos se generan sin errores y contienen métricas básicas (hambre, energía, acciones).

- [x] **Tarea 3: Análisis Rápido de Resultados**
  - **Instrucción:** Crear un script `test_scripts/analyze_baseline.py` que cargue el JSON generado y calcule un resumen de las acciones y estadísticas, guardándolo en `logs/experiments/baseline_summary.csv`.
  - **Entregable:** Script de análisis y archivo `.csv` con la tabla resumen.
  - **Criterio de éxito:** El archivo CSV existe y contiene los promedios correctos de la línea base.

- [x] **Tarea 4: Limpieza y Preparación para V4**
  - **Instrucción:** Crear el documento `doc/linea_base_v3.md` con los resultados, asegurar el `requirements.txt`, y dejar los comentarios `# V4` en `main_v3.py` y `agents/baby_agent_v3.py`.
  - **Entregable:** Repositorio limpio y listo para el siguiente paso (V4).
  - **Criterio de éxito:** La documentación es clara y los puntos de entrada para la nueva arquitectura (motor cíclico) están marcados.
---

## 🎯 Fase 5: Cerebro Cíclico V4 — Tareas para DeepSeek (Generador de Código)

**Contexto:** Implementar el modelo cognitivo `0 + 1 = 1 - 1` (Cerebro V4) en paralelo al cerebro V3. DeepSeek genera el código; OpenCode integra, prueba y audita.

**Requisitos de código (obligatorios, ver `.context/PATTERNS.md`):**
- Código en inglés; comentarios y docstrings en **español** (triple-quoted).
- Imports absolutos desde la raíz (`from core.config import Config`); **prohibido imports relativos**.
- Type hints en código nuevo; clase `PascalCase`, métodos `snake_case`.
- Sin módulo `logging` (usar `print()`).

**Referencias:** `.context/ROADMAP.md`, `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`, scaffolding existente `agents/cyclic_baby_agent.py`.

---

### 📝 Tarea 1.2: Motor Cíclico `0` y `1` (3 horas)
**Meta:** Exponer el estado interno (Energía) y el conocimiento previo (Potencial) de forma unificada y legible.

**Paso 1 — Crear el archivo `cognition/learning/cyclic_engine.py`.**
- Crear la clase `CyclicEngine` con el constructor que recibe la instancia del agente (Potencial + Energía).
- Respetar la estructura de carpetas e imports del proyecto (ver `cognition/learning/`).

**Paso 2 — Exponer la Energía (1).**
- Método `total_energy()`: devuelve la suma ponderada `Σ energía[k] × peso[k]` (hunger, fatigue, curiosity, social_urge, error_arousal).
- Método `energy_breakdown()`: devuelve un dict con cada energía y su valor ponderado.

**Paso 3 — Exponer el Potencial (0).**
- Método `potential(estado, acción)`: devuelve el valor Q de la tabla (`q_table`) para ese estado-acción; si no existe, retorna `0.0`.
- Método `potential_summary()`: resume tamaño de Q-table y nodos del grafo semántico.

**Paso 4 — Añadir tests `tests/test_cyclic_engine.py`.**
- Usar `unittest` (stdlib), `sys.path.insert(0, ...)` al inicio.
- Test total_energy con pesos conocidos; test potential para estado-acción existente e inexistente.

**Paso 5 — Integrar en `main_v3.py`.**
- Sustituir la llamada reactiva en `main_v3.py:236-240` (comentario `# V4 PREPARATION`) por una instanciación del `CyclicEngine` que registre/exponga el estado interno del agente V4.
- **Entregable:** El agente V4 puede leer su estado interno (Energía) y su conocimiento previo (Potencial).
- **Criterio de éxito:** `python3 -m unittest tests/test_cyclic_engine.py -v` pasa.

---

### 📝 Tarea 1.3: Ecuación de Activación `0 + 1` (3 horas)
**Meta:** Que el agente V4 tome decisiones multiplicando el Potencial por la Energía.

**Paso 1 — Implementar la ecuación en `agents/cyclic_baby_agent.py` → `compute_activation`.**
- Para cada acción posible: `activación[acción] = potential(estado, acción) × total_energy`.
- Mantener el factor de caos/curiosidad existente en `select_action`.

**Paso 2 — Verificar el comportamiento dirigido.**
- Test que, con hambre alta y Q-table que asocia `comer` con valor positivo, el agente elige la acción de comida frente a otras de activación menor.
- **Entregable:** El agente V4 decide moverse hacia la comida cuando la Energía de hambre interactúa con el Potencial de saber dónde está la comida.
- **Criterio de éxito:** El test de comportamiento dirigido pasa.

---

### 📝 Tarea 1.4: Disipación y Aprendizaje `1 - 1` (2 horas)
**Meta:** Actualizar el estado tras cada acción (reducir energía + aprender) hasta lograr supervivencia básica.

**Paso 1 — Implementar `dissipate` en `agents/cyclic_baby_agent.py`.**
- `eat`: reducir `energy['hunger']` (ya existe `*= 0.5`, revisar y ajustar).
- `sleep`: reducir `energy['fatigue']` (ya existe `*= 0.2`, revisar y ajustar).
- Añadir protección de rangos: mantener cada energía en `[0.0, 1.0]`.

**Paso 2 — Actualizar el Potencial (aprendizaje).**
- Actualizar `q_table[estado][acción]` con una regla simple de refuerzo según el resultado (p. ej. Q-learning o incremento/reducción proporcional).
- Vincular al `semantic_graph` (guardar la asociación concepto→acción observada).

**Paso 3 — Verificar supervivencia básica.**
- Test que, alternando `comer` y `descansar`, la energía de hambre/fatiga se mantiene en rango y el agente no se "agota".
- **Entregable:** El agente V4 sobrevive de forma básica en el entorno.
- **Criterio de éxito:** Test de ciclo sobrevive sin que ninguna energía salga de `[0,1]`.

---
*Fin de las instrucciones. OpenCode, por favor procede.*
