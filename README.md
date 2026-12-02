# 🧠 NeuroBabySim

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/cognitive--simulation-biologically--inspired-purple.svg)]()
[![Graphics](https://img.shields.io/badge/graphics-pygame-orange.svg)](https://www.pygame.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()
[![Status](https://img.shields.io/badge/phase-5%20in%20progress-orange.svg)]()
[![Tests](https://img.shields.io/badge/tests-12%20suites-blue.svg)]()

> **NeuroBabySim** — Plataforma de simulación cognitiva multi-agente biológicamente inspirada. Un bebé virtual aprende, siente, recuerda y se desarrolla en un mundo 2D interactivo con cuidadores, pares y sistemas metacognitivos.

---

## 📋 Tabla de Contenidos

- [Arquitectura](#-mapa-de-arquitectura)
- [Características](#-características-principales)
- [Cerebro Cíclico V4](#5-cerebro-cíclico-v4-fase-5)
- [Instalación](#-instalación)
- [Uso](#-guía-de-uso)
- [Experimentos Científicos](#-framework-de-experimentos-científicos)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Desarrollo](#-pautas-de-desarrollo)

---

## 🗺️ Mapa de Arquitectura

```
┌────────────────────────────────────────────────────────────┐
│                       main_v3.py                           │
│              NeuroBabySimulatorV3                          │
├─────────┬──────────┬──────────┬──────────┬────────────────┤
│  core   │  world   │  agents  │ cognition│      ui        │
│ Config  │ Spatial  │ Baby     │ Memoria  │  Pygame View   │
│ Consts  │ Day/Night│ Caregiver│ Percep.  │  MemoryViewer  │
│ Enums   │ Physics  │ Peer     │ Learning │  Web Dashboard │
│         │ Factory  │ Stranger │ Social   │  (Flask)       │
│         │          │ Pop.Mgr  │ MetaCog  │                │
│         │          │          │ ToM      │                │
│         │          │          │ Language │                │
└─────────┴──────────┴──────────┴──────────┴────────────────┘
```

### Cerebro Híbrido del Bebé

```
Percepción Visual ──┐
(FOV 150px, 8 sect) │
                    ├──> Memoria de Trabajo ──> Q-Learning ──> Acción
Interocepción ──────┘    (7±2 buffer)          (ε-greedy)
(hambre, energía,                               │
 fatiga, dolor)                                 ├── Curiosidad (bonus intrínseco)
                                                └── Replay (batch 32)
       ┌──────────────────────────────────────────┐
       │  Consolidación periódica (c/1000 ticks)  │
       └──────────────┬───────────────────────────┘
                      ▼
            ┌─────────────────┐
            │  Memoria Episódica│◄──────────────►│  Memoria Semántica  │
            │  (1000 eventos)   │                │  (grafo NetworkX)   │
            └─────────────────┘                └─────────────────────┘

Sistemas Sociales: ImitationLearner, EmotionalEngine, DevelopmentalStages
Metacognición: ConfidenceEstimator, ErrorMonitor, StrategySelector, SelfModel
Theory of Mind: BeliefAttribution, DesireAttribution, KnowledgeTracker
Lenguaje: Vocabulary, GrammarEngine, ProductionSystem + Gemini API
```

**Fase 5 (en curso):** `agents/cyclic_baby_agent.py` y `cognition/learning/cyclic_engine.py` integran el cerebro cíclico `0+1=1-1` sobre el mismo agente. Ver la sección [Cerebro Cíclico V4](#5-cerebro-cíclico-v4-fase-5).

---

## 🚀 Características Principales

### 1. Arquitectura Cognitiva del Bebé (`BabyAgentV3`)

| Sistema | Descripción |
|---------|-------------|
| **Percepción Visual** | Campo de visión de 150px, 8 sectores angulares, detección de cambios |
| **Interocepción** | Sensaciones internas: hambre (sigmoid), fatiga, dolor, comodidad |
| **Memoria de Trabajo** | Buffer atencional con capacidad 7±2 y decaimiento temporal |
| **Memoria Episódica** | Almacén de 1000 vivencias con recuperación por similitud y consolidación |
| **Memoria Semántica** | Grafo de conceptos (NetworkX) con relaciones y activación por uso |
| **Q-Learning** | Tabular con ε-greedy, decaimiento exponencial (0.9995), experience replay (batch 32) |
| **Curiosidad** | Motivación intrínseca por novedad, decae con visitas repetidas |
| **Desarrollo por Etapas** | `REFLEX` → `SENSORIMOTOR` → `PREOPERATIONAL` basado en hitos |
| **Teoría de la Mente** | Atribución de creencias, deseos, conocimiento, detección de falsas creencias |

### 2. Sistema Social Multi-Agente

- **Cuidador** controlable (Wizard of Oz): flechas para mover, G=agarrar, D=soltar, V=dar
- **Pares**: agentes autónomos con comportamiento básico
- **Extraños**: agentes con respuesta de precaución
- **Contagio emocional** entre agentes cercanos (cada 5 ticks)
- **Imitación**: `ImitationLearner` observa y replica acciones del cuidador
- **Comunicación**: sistema de señales con buffer global y producción de lenguaje

### 3. Entorno Dinámico

- Física 2D con **Spatial Hashing** para colisiones ultrarrápidas
- Ciclo **día/noche** que afecta necesidades y comportamiento social
- Objetos interactivos: 🍎 Manzana (comida), 🔥 Fuego (peligro), 🛏️ Cama (descanso), 💧 Agua, 🌳 Árbol, 🪨 Roca
- Persistencia del cerebro del bebé entre sesiones (`save_state` / `load_state`)

### 4. Framework de Experimentos Científicos

| Herramienta | Propósito |
|-------------|-----------|
| `run_experiment.py` | Simulación headless con configuración YAML/JSON |
| `run_ab_test.py` | Comparación A/B side-by-side con misma semilla |
| `run_report.py` | Genera reportes HTML/Markdown desde JSON de resultados |
| `DataCollector` | Recolección en tiempo real de 11+ variables |

### 5. Cerebro Cíclico V4 (Fase 5)

> **En curso.** `.context/ROADMAP.md` y `.context/STATE.md` definen el estado real; los planes originales están resumidos en `docs/historial/diseno-v4.md`.

| Componente | Descripción |
|------------|-------------|
| `CyclicBabyAgent` | Agente del ciclo `0+1=1-1`: integra potencial y energía en una sola decisión. |
| `CyclicEngine` | Potencial (Q-table + grafo semántico) × energía (hambre, fatiga, curiosidad, error). |
| `Outcome` | Contrato de resultado de la acción para la disipación y el aprendizaje. |
| `test_cycle_headless.py` | Benchmark 1000 ticks comparando el agente cíclico contra la línea base V3. |

La Etapa 1 (motor cíclico de acciones) y la Etapa Puente (ciclo vivo) están completadas; la Etapa 2 (metaprogramación como mecanismo del ciclo) está en curso. El catálogo de primitivas físicas está en `docs/historial/primitivas-v4.md`.

---

## 🛠️ Instalación

```bash
# Requisito: Python 3.10/3.11 (en 3.12 el pin de numpy 1.24 no compila)
git clone https://github.com/ITZ-NANO21-MC/NeuroBabySim.git
cd NeuroBabySim
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Opcional: lenguaje natural en CaregiverAgent (sin clave usa respuestas por defecto)
export GEMINI_API_KEY="tu_clave_de_google_ai_studio"
```

> Todas las ejecuciones de abajo asumen el **venv activado** (`source .venv/bin/activate`). El `python3` del sistema puede no tener las dependencias instaladas.

### Dependencias

```
pygame==2.5.0        # Renderizado 2D y eventos
numpy==1.24.0        # Cómputo numérico
networkx==3.1        # Grafo de memoria semántica
scikit-learn==1.3.0  # Utilidades ML
pandas==2.0.0        # Análisis de datos
matplotlib==3.7.0    # Visualización
pyyaml==6.0          # Configuración experimental
python-igraph==0.10.8# Visualización de grafos
requests>=2.31.0      # Llamadas a la API de Gemini (CaregiverAgent)
```

---

## 🕹️ Guía de Uso

### Simulación Interactiva

```bash
python main_v3.py
```

El **Dashboard Web** se inicia automáticamente en el navegador (Flask).

### Controles

| Tecla | Acción |
|-------|--------|
| `ESPACIO` | Pausar / Reanudar |
| `R` | Reiniciar simulación |
| `M` | Alternar panel cognitivo |
| `C` / `F` / `B` / `W` / `T` / `K` | Colocar: Manzana / Fuego / Cama / Agua / Árbol / Roca |
| `← ↑ ↓ →` | Mover cuidador (Wizard of Oz) |
| `G` / `D` / `V` | Cuidador: agarrar / soltar / dar al bebé |
| `ESC` | Salir |

### Experimentos Headless (sin Pygame)

```bash
# Experimento individual (auto-genera YAML si no se pasa archivo)
python test_scripts/run_experiment.py

# Comparación A/B (demo: alta exploración ε=0.7 vs baja ε=0.1)
python test_scripts/run_ab_test.py

# Generar reporte desde resultados
python test_scripts/run_report.py logs/experimentos/resultado.json html
```

### Tests

```bash
# Suite completa (12 archivos)
python -m unittest discover tests -v

# Suites individuales
python -m unittest tests/test_cognitive_systems.py -v
python -m unittest tests/test_metacognition.py -v
python -m unittest tests/test_theory_of_mind.py -v
python -m unittest tests/test_social_systems.py -v
python -m unittest tests/test_emotional_systems.py -v
python -m unittest tests/test_survival_learning.py -v
python -m unittest tests/test_integration_f3.py -v
python -m unittest tests/test_cyclic_engine.py -v
python -m unittest tests/test_cyclic_baby_agent.py -v
python -m unittest tests/test_persistence_integration.py -v
python -m unittest tests/test_data_manager.py -v
python -m unittest tests/test_headless.py -v

# Scripts ad-hoc
python test_scripts/test_hunger.py
python test_scripts/test_v3_headless.py
```

> **Nota:** si el descubrimiento importa un paquete `tests` ajeno al repo (`ModuleNotFoundError: flask.ext`), usa `PYTHONPATH=. python -m unittest discover -s tests -v` para priorizar el paquete local.

---

## 📂 Estructura del Proyecto

```
NeuroBabySim/
├── core/              # Config, constantes, enums (ObjectType, ActionType, AgentState)
├── world/             # Mundo 2D, spatial hashing, ciclo día/noche, fábrica de objetos
├── agents/            # BabyAgentV2, BabyAgentV3, CaregiverAgent, PeerAgent, StrangerAgent
│                      # CyclicBabyAgent: cerebro cíclico V4 (Fase 5)
│                      # PopulationManager: ciclo de vida multi-agente
├── cognition/         # Sistemas cognitivos completos
│   ├── memory/        # Episódica, Semántica (NetworkX), De Trabajo (7±2)
│   ├── perception/    # Visión (FOV 150px, 8 sectores), Interocepción
│   ├── learning/      # Q-Learning tabular, Curiosidad, Experience Replay
│   │                  # CyclicEngine + Outcome (V4, Fase 5)
│   ├── social/        # SocialSensor, ImitationLearner, EmotionalEngine,
│   │                  # DevelopmentalStages, CommunicationSystem
│   ├── metacognition/ # ConfidenceEstimator, ErrorMonitor, StrategySelector, SelfModel
│   ├── theory_of_mind/# BeliefAttribution, DesireAttribution, KnowledgeTracker, FalseBelief
│   ├── language/      # Vocabulary, GrammarEngine, ProductionSystem, Gemini Connector
│   └── motor/         # Pathfinding (A*)
├── ui/                # SimulationView (Pygame), MemoryViewer, Dashboard (Flask)
├── experiments/       # ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator
├── test_scripts/      # 23 scripts headless y ad-hoc
├── tests/             # 12 suites unittest
├── .context/          # ROADMAP (única fuente de la verdad), STATE, PATTERNS, WORKFLOW
├── docs/historial/    # Resúmenes históricos curados (la ruta única está en .context/ROADMAP.md)
├── logs/              # Logs JSON de simulación
└── saves/             # Estados de cerebro persistidos
```

---

## 🔬 Pautas de Desarrollo

- **Idioma**: Código, comentarios y documentación en **Español**
- **Imports**: stdlib → third-party → internos (absolutos: `from core.config import Config`)
- **Tipado**: Código nuevo con type hints (`typing.Dict, List, etc.`)
- **Errores**: `ValueError` para validación, cláusulas de guardia, `print()` para logging
- **Tests**: `unittest` (stdlib), sin pytest. Cada test crea sus propios objetos
- **Legacy**: `legacys/` y `agents/legacy/` — no modificar
- **Ruta de desarrollo**: `.context/ROADMAP.md` es la **única fuente de la verdad**. Los resúmenes en `docs/historial/` son referencias históricas: consúltalos solo si el roadmap los cita.

---

<div align="center">
  <sub>NeuroBabySim — Cognitive Simulation Research Platform | MIT License</sub>
</div>
