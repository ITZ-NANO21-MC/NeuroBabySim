# NeuroBabySim — Sprint 4: Developmental Stages (Documentación Técnica)

> Implementación de etapas de desarrollo cognitivo basadas en la teoría de Piaget.
> Abril 2026 — Commits `720a644` y `5c528a0`

---

## Resumen

El Sprint 4 implementa un sistema de **etapas de desarrollo cognitivo** donde el
BabyAgentV3 evoluciona a través de 3 etapas inspiradas en la teoría de Piaget,
con capacidades que se desbloquean al alcanzar hitos cuantificables.

**Resultado**: El agente completa 2 transiciones en ~200 ticks, alcanzando la
etapa Preoperacional con todas las capacidades cognitivas activas.

---

## Arquitectura

### Módulo Principal: `DevelopmentalStageTracker`

**Ubicación**: `cognition/social/developmental_stages.py` (398 líneas)

```
DevelopmentalStageTracker
├── current_stage: DevelopmentalStage (REFLEX → SENSORIMOTOR → PREOPERATIONAL)
├── stage_config: StageConfig (capacidades habilitadas)
├── Milestones
│   ├── apples_eaten (0→10)         → Sensorimotor
│   └── imitated_actions (0→5)     → Preoperacional
├── Transitions: List[StageTransition]
└── Capability checks
    ├── is_capability_enabled(capability)
    └── is_action_allowed(action)
```

### Clases y Enums

| Clase/Tipo | Propósito |
|------------|-----------|
| `DevelopmentalStage` (Enum) | 3 etapas: REFLEX=0, SENSORIMOTOR=1, PREOPERATIONAL=2 |
| `StageConfig` (dataclass) | Configuración de capacidades por etapa |
| `StageTransition` (dataclass) | Registro de transición (from, to, tick, milestone) |
| `DevelopmentalStageTracker` | Tracker principal con milestone checking y capability gating |
| `STAGE_CONFIGS` (dict) | Mapa stage → configuración |

---

## Etapas Detalladas

### Etapa 0: Reflex

**Descripción**: Acciones innatas únicamente. El agente responde a estímulos
básicos sin aprendizaje ni memoria.

| Capacidad | Estado |
|-----------|--------|
| Memoria episódica | ❌ Deshabilitada |
| Memoria semántica | ❌ Deshabilitada |
| Q-Learning | ❌ Deshabilitado |
| Imitación | ❌ Deshabilitada |
| Señales sociales | ❌ Deshabilitadas |
| Curiosidad | ❌ Deshabilitada |

**Acciones permitidas**: `cry`, `move_up`, `move_down`, `move_left`, `move_right`, `explore`, `eat`

**Nota**: `eat` se incluye para permitir supervivencia básica. Sin esta acción,
el agente moriría de hambre antes de alcanzar el milestone.

**Milestone de transición**: Comer 10 manzanas exitosamente.

### Etapa 1: Sensorimotor

**Descripción**: El agente desarrolla memoria y aprendizaje por refuerzo.
Puede observar acciones de otros agentes (imitación pasiva).

| Capacidad | Estado |
|-----------|--------|
| Memoria episódica | ✅ Habilitada |
| Memoria semántica | ❌ Deshabilitada |
| Q-Learning | ✅ Habilitado |
| Imitación activa | ❌ Deshabilitada |
| Señales sociales | ✅ Habilitadas (observación) |
| Curiosidad | ✅ Habilitada |

**Acciones permitidas**: Todas las disponibles en el action space.

**Milestone de transición**: Imitar 5 acciones diferentes exitosamente.

**Nota clave**: Las señales sociales están habilitadas en esta etapa para que el
agente pueda observar acciones de otros y registrarlas como imitaciones pasivas.
Sin observación social, no puede alcanzar el milestone de Preoperacional.

### Etapa 2: Preoperacional

**Descripción**: El agente tiene todas las capacidades cognitivas activas,
incluyendo imitación activa y señales sociales completas.

| Capacidad | Estado |
|-----------|--------|
| Memoria episódica | ✅ Habilitada |
| Memoria semántica | ✅ Habilitada |
| Q-Learning | ✅ Habilitado |
| Imitación activa | ✅ Habilitada |
| Señales sociales | ✅ Habilitadas |
| Curiosidad | ✅ Habilitada |

**Acciones permitidas**: Todas.

**Etapa máxima**: No hay transiciones adicionales definidas.

---

## Integración en BabyAgentV3

### Modificaciones Clave

#### 1. `__init__`: Inicialización del tracker
```python
self.development_tracker = DevelopmentalStageTracker()
```

#### 2. `perceive()`: Gating de percepción social
```python
if other_agents is not None and self.development_tracker.is_capability_enabled('social_signals'):
    self.social_perceptions = self.social_sensor.perceive_agents(...)
```

#### 3. `choose_action()`: Gating de decisión
- **Reflex**: Solo acciones innatas aleatorias (`_choose_reflex_action`)
- **Sensorimotor**: Q-learning habilitado, sin imitación activa
- **Preoperacional**: Imitación activa habilitada

#### 4. `execute_action()`: Gating de ejecución
- **Memoria episódica**: Solo se almacena si `episodic_memory_enabled`
- **Milestones**: Se registran eat-success e imitation exitosa
- **Transiciones**: `check_milestones()` se llama cada tick

#### 5. `_on_stage_transition()`: Callback de transición
- Activa `memory_enabled` y `learning_enabled` en `cognitive_state`
- Log visual en consola con detalles de la transición

---

## Correcciones Aplicadas (commit `5c528a0`)

### Problema Original
Después del commit inicial `720a644`, el agente transitaba a Sensorimotor
pero **nunca alcanzaba Preoperacional** (0 imitaciones en 1000 ticks).

### Diagnóstico
1. `social_signals_enabled=False` en Sensorimotor → el agente no observaba
   acciones de otros → no registraba imitaciones
2. `was_imitation` requería `imitation_value > 0.05` → umbral demasiado
   estricto para imitaciones iniciales

### Correcciones

| # | Corrección | Archivo | Resultado |
|---|-----------|---------|-----------|
| C4.1 | `social_signals=True` en Sensorimotor | `developmental_stages.py` | Baby observa otros agentes |
| C4.2 | Imitación por etapa: en Sensorimotor, cualquier acción exitosa que coincida cuenta | `baby_agent_v3.py` | Imitaciones pasivas registradas |
| C4.3 | `eat` añadido a acciones de Reflex | `developmental_stages.py` | Supervivencia garantizada |

### Resultado Post-Corrección
- Reflex → Sensorimotor: tick ~64
- Sensorimotor → Preoperacional: tick ~203
- 230 imitaciones totales, 6 acciones únicas

---

## UI: Panel de Desarrollo

### Nueva Sección "Development"
Añadida a `ui/simulation_view.py` como sección del panel lateral.

**Contenido**:
- Etapa actual y descripción
- Barra de progreso del milestone (██████░░░░░░░░ 50%)
- Valor actual / valor objetivo
- Capacidades activas/inactivas (ON/OFF con colores)
- Historial de transiciones

**Acceso**: Tecla `M` para alternar panel cognitivo, botón "Development".

---

## Tests

### Unitarios (`TestDevelopmentalStageTracker`) — 17 tests

| Test | Verifica |
|------|----------|
| `test_initial_stage_is_reflex` | Etapa inicial correcta |
| `test_reflex_capabilities` | Capacidades deshabilitadas en Reflex |
| `test_reflex_allowed_actions` | Solo innatas + eat |
| `test_is_action_allowed` | Gating de acciones |
| `test_record_eat/imitation` | Registro de milestones |
| `test_stage_0_to_1_transition` | Reflex→Sensorimotor |
| `test_stage_1_to_2_transition` | Sensorimotor→Preoperational |
| `test_sensorimotor_capabilities` | Capacidades intermedias |
| `test_preoperational_capabilities` | Todas activas |
| `test_no_double_transition` | Sin transiciones duplicadas |
| `test_milestone_progress` | Progreso 0→1 correcto |
| `test_max_stage` | Etapa máxima reconocida |
| `test_reset` | Reinicio completo |
| `test_get_statistics` | Dict completo de stats |
| `test_get_stage_display_lines` | Lines para UI |
| `test_no_transition_without_enough_*` | Sin transición prematura |

### Integración (`TestBabyAgentV3DevelopmentIntegration`) — 4 tests

| Test | Verifica |
|------|----------|
| `test_development_tracker_exists` | Tracker presente en V3 |
| `test_starts_in_reflex` | Etapa inicial Reflex |
| `test_reflex_choose_action` | Acciones innatas en Reflex |
| `test_cognitive_stats_include_development` | Stats incluyen desarrollo |

---

## Validación End-to-End

### Simulación Headless (1000 ticks)

| Métrica | Valor |
|---------|-------|
| Reflex → Sensorimotor | Tick 64 |
| Sensorimotor → Preoperacional | Tick 203 |
| Imitaciones totales | 230 |
| Acciones únicas imitadas | 6 (move_up, move_down, move_left, move_right, explore, rest) |
| Hunger final | 3.9 |
| Energy final | 64.0 |
| Agentes vivos | 4/4 |
| Deaths | 0 |

---

## Diseño y Decisiones

### ¿Por qué incluir `eat` en Reflex?
Sin `eat`, el agente Reflex solo tendría movimientos aleatorios y llanto.
Con el metabolismo activo, moriría de hambre antes de comer 10 manzanas.
Incluir `eat` como acción innata permite supervivencia básica mientras el
agente explora el mundo aleatoriamente.

### ¿Por qué habilitar `social_signals` en Sensorimotor?
La transición a Preoperacional requiere 5 imitaciones diferentes. Sin
observación social, el agente no puede registrar qué acciones realizan
otros agentes, haciendo imposible alcanzar el milestone.

### Diferencia: imitación pasiva vs activa
- **Sensorimotor (pasiva)**: El agente elige acciones por Q-learning y
  casualmente coincide con observadas → se registra como imitación
- **Preoperacional (activa)**: El agente deliberadamente selecciona
  imitar la mejor acción observada del Caregiver

---

## Archivos del Sprint 4

| Archivo | Acción | Líneas |
|---------|--------|--------|
| `cognition/social/developmental_stages.py` | Creado | 398 |
| `cognition/social/__init__.py` | Modificado | +6 |
| `agents/baby_agent_v3.py` | Modificado | +80 |
| `ui/simulation_view.py` | Modificado | +53 |
| `tests/test_social_systems.py` | Modificado | +270 |
| `test_headless_1000.py` | Modificado | +32 |
