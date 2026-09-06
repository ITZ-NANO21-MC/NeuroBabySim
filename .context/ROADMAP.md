# ROADMAP.md — NeuroBabySim

> **Fuente Única de la Verdad de la ruta del proyecto.**
> Los archivos `.md` bajo `doc/` se conservan en el repositorio como **referencias históricas y locales** (detalle, análisis, planes de origen), pero **no definen la ruta del proyecto**. Ante cualquier discrepancia, manda este documento.

---

## Principio Unificador (Fase 5)

La hipótesis del ciclo `0 + 1 = 1 - 1` es el **qué** (la estructura de aprendizaje y transformación).
La metaprogramación es el **cómo** (el mecanismo que permite que el agente genere su propio comportamiento).

**No son dos aplicaciones aisladas ni dos caminos separados. No hay un agente "del ciclo" y otro "de la metaprogramación": hay UN solo agente que usa la metaprogramación para implementar el ciclo.** Se integran y se potencian mutuamente:

- El **ciclo** es el motor de decisión: la energía interna (`1`) y el conocimiento (`0`) determinan qué acción o secuencia elegir.
- La **metaprogramación** es el mecanismo de creación: cuando el repertorio no basta, el agente genera una nueva secuencia encadenando primitivas, el ciclo la evalúa, conserva las útiles y descarta las ineficientes, expandiendo su propio potencial (`0`).

| Componente del ciclo | En el ciclo (qué) | En la metaprogramación (cómo) |
| :--- | :--- | :--- |
| `0` — Potencial | Q-table + grafo semántico + episodios | Espacio de búsqueda de secuencias generables |
| `1` — Energía | Hambre, fatiga, curiosidad, urgencia social, error | La fuerza que impulsa a probar secuencias nuevas y evaluar su utilidad |
| `+` — Activación | `compute_activation`: selección de acción por potencial × energía | Generación de una nueva secuencia combinando primitivas |
| `=` — Manifestación | La acción ejecutada en el entorno | La secuencia completa se ejecuta en el entorno |
| `-` — Disipación | `dissipate`: actualizar conocimiento según el resultado | Evaluar la secuencia, guardar las útiles, descartar las ineficientes |
| `0'` — Nuevo potencial | Q-table y grafo actualizados | Nuevo repertorio de secuencias disponibles |

---

## Progreso General

| Fase | Estado | Descripción |
| :--- | :--- | :--- |
| Fase 1–2 | ✅ Completada | Base del mundo + agente reactivo + sistemas cognitivos centrales. |
| Fase 3 | ✅ Completada | Interacción social, desarrollo y evolución (multi-agente). |
| Fase 4 | ✅ Completada | Plataforma de investigación cognitiva (metacog, ToM, lenguaje, experimentos, escalabilidad). |
| Fase 5 | 🚧 En curso | Cerebro Cíclico V4 (`0+1=1-1`) con metaprogramación integrada — un solo agente. |

---

## Fase 5 — Cerebro Cíclico V4 (EN CURSO)

**Hipótesis central:** `0 + 1 = 1 - 1` — el potencial (`0`) y la energía (`1`) se integran (`+`) en una acción que se manifiesta (`=`) y se disipa (`-`) en aprendizaje, renovando el potencial (`0'`). La cognición emerge de esta interacción, no de acciones predefinidas.

### Etapas (capas que se integran en el mismo agente)

1. **Motor Cíclico de acciones** *(en curso, Mes 1)* — estructura matemática del ciclo a nivel de acción. Tareas 1.1–1.4 del plan V4 Cíclico.
2. **Metaprogramación (mecanismo del ciclo)** *(siguiente etapa)* — primitivas, composición de secuencias, evaluación cíclica de secuencias y consolidación en el potencial.
3. **Integración y validación experimental** *(cierre)* — autonomía, emergencia y arena comparativa V3 vs V4 del mismo agente.

### Checklist de la Fase 5

**Etapa 1 — Motor Cíclico de acciones (Mes 1)**
- [x] **Tarea 1.1 — Estructura Base** — `agents/cyclic_baby_agent.py` (clase `CyclicBabyAgent`), scaffolding y tests base.
- [x] **Tarea 1.2 — El Motor Cíclico `0` y `1`** — `cognition/learning/cyclic_engine.py` (clase `CyclicEngine`: `total_energy`, `potential`, energía del agente), suite `tests/test_cyclic_engine.py`, integración en `main_v3.py`.
- [ ] **Tarea 1.3 — Ecuación de Activación `0+1`** — `compute_activation` (potencial × energía) en `agents/cyclic_baby_agent.py`.
- [ ] **Tarea 1.4 — Disipación y Aprendizaje `1-1`** — `dissipate` (reducir energía tras comer/dormir, actualizar potencial) en `agents/cyclic_baby_agent.py`.

**Etapa 2 — Metaprogramación (mecanismo del ciclo)**
- [ ] **Primitivas** — catálogo de acciones atómicas (`doc/primitivas.md`).
- [ ] **Motor de composición de secuencias** — generar secuencias candidatas encadenando primitivas.
- [ ] **Evaluación cíclica de secuencias** — el ciclo puntúa, conserva y descarta secuencias.

**Etapa 3 — Integración y validación experimental**
- [ ] **Integración** — acción y secuencia bajo el mismo `CyclicBabyAgent`.
- [ ] **Validación** — autonomía (supervivencia sin reset), emergencia de comportamientos no programados, y arena comparativa V3 vs V4 (línea base en `doc/linea_base_v3.md`).

### Dependencias
- Línea base V3 registrada (referencia de comparación). ✅
- Scaffolding V4 creado. ✅
- Motor Cíclico (Tarea 1.2) implementado, probado (7/7) e integrado en `main_v3.py`. ✅

---

## Fases Completadas

### Fase 4 — Sistema Cognitivo Completo + Plataforma de Investigación (✅)
- **Sistemas:** memoria (episódica, semántica, trabajo), percepción (Visión FOV, Interocepción), aprendizaje (Q-learning, Curiosidad), social (SocialSensor, ImitationLearner, EmotionalEngine, DevelopmentalStages, CommunicationSystem), metacognición, Teoría de la Mente, lenguaje (Vocabulary, Grammar, WordLearning, Production), motor (Pathfinding).
- **Framework experimental:** ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator, pruebas psicológicas (Piaget, Bandura, Sally-Anne, Malvavisco).
- **Escalabilidad:** HeadlessSimulator, ParallelSimulationRunner (universos independientes), pathfinding A*.

### Fase 3 — Interacción Social y Desarrollo (✅)
- Multi-agente (cuidador, par, extraño), población gestionada, etapas de Piaget, contagio emocional, imitación.

### Fase 1–2 — Base (✅)
- Mundo 2D con objetos y día/noche, agente reactivo con memoria, percepción, Q-learning y curiosidad.

---

## Referencias Documentales (históricas / locales — NO definen la ruta)

| Archivo | Contenido |
| :--- | :--- |
| `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md` | Detalle de tareas de la Etapa 1 (Mes 1). |
| `doc/Sprint_agosto/NeuroBaby_V4_con_Metaprogramación.md` | Detalle de la Etapa 2 (metaprogramación como mecanismo del ciclo). |
| `doc/Sprint_junio/ROADMAP_PHASE4.md` | Sprints 7–13 de la Fase 4 (cerrada). |
| `doc/Sprint_junio/PLAN_DE_IMPLEMENTACION_10H_MES.md` | Cierre F4 + planificación mensual histórica. |
| `doc/Sprint_junio/PLAN_PULIR_ANALIZAR_COMUNICAR.md` | Robustez/logging históricos. |
| `doc/Sprint_junio/ANALISIS_CICLO_01.md` | Diseño experimental del ciclo `0+1=1-1`. |
| `doc/primitivas.md` | Catálogo de primitivas físicas (insumo de la Etapa 2). |
| `doc/linea_base_v3.md` | Línea base de comparación V3. |