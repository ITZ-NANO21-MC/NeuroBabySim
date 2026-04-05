# **Comunicación y Responsabilidades de los Módulos del Sistema**

## **Diagrama de Comunicación General**

```
┌─────────────────────────────────────────────────────────────┐
│                    main.py (Control Central)                │
│  Coordina el ciclo de vida, maneja eventos globales         │
└──────────────┬────────────────────────────────────┬─────────┘
               │                                    │
    ┌──────────▼──────────┐             ┌──────────▼──────────┐
    │   SimulationView    │             │   NeuroBabySim      │
    │   (UI/Render)       │             │   (Simulación)      │
    └──────────┬──────────┘             └──────────┬──────────┘
               │                                    │
    ┌──────────▼──────────┐             ┌──────────▼──────────┐
    │     World           │◄────────────┤     Agent           │
    │  (Entorno físico)   │   Percepción │  (Cerebro/Cuerpo)  │
    └──────────┬──────────┘             └──────────┬──────────┘
               │                                    │
               └────────────┬───────────────────────┘
                            │
               ┌────────────▼────────────┐
               │    Memory Systems       │
               │  (Cognición/Aprendizaje)│
               └─────────────────────────┘
```

## **Responsabilidades Detalladas de Cada Módulo**

### **1. main.py (Control Central)**
**Responsabilidades:**
- Inicializar todos los componentes del sistema
- Ejecutar el bucle principal de la simulación
- Coordinar la comunicación entre módulos
- Manejar eventos globales (pausa, reinicio, guardado)
- Gestionar el ciclo de vida de la simulación

**Comunicaciones:**
- **→ SimulationView**: Envía datos para renderizado, recibe eventos de usuario
- **→ NeuroBabySim**: Inicia/detiene la simulación, envía comandos de control
- **→ Utils/Logger**: Solicita logging y métricas

### **2. world/ (Mundo Simulado)**
**Responsabilidades:**
- Mantener el estado del entorno físico (posición de objetos, terreno)
- Gestionar las leyes físicas básicas (colisiones, posiciones)
- Proporcionar representación visual del mundo
- Manejar el tiempo simulado (ciclos día/noche)

**Componentes principales:**
- **environment.py**: Mundo principal, almacena objetos y su estado
- **physics.py**: Sistema de física simple, detección de colisiones
- **objects.py**: Definiciones de tipos de objetos y sus propiedades
- **time_manager.py**: Control del tiempo simulado

**Comunicaciones:**
- **← Agent**: Recibe acciones para modificar el estado del mundo
- **→ Agent**: Proporciona percepciones del entorno
- **→ SimulationView**: Envía datos de renderizado
- **→ Memory Systems**: Proporciona contexto ambiental para la memoria

### **3. agents/ (Sistema de Agentes)**
**Responsabilidades:**
- Representar a los entes inteligentes en la simulación
- Gestionar el estado interno (necesidades, energía, emociones)
- Coordinar entre percepción, cognición y acción
- Implementar el desarrollo por etapas

**Componentes principales:**
- **base_agent.py**: Clase base con funcionalidades comunes
- **baby_agent.py**: Agente bebé con desarrollo progresivo
- **caregiver.py**: Agente cuidador (opcional, puede ser controlado por IA o humano)
- **population.py**: Gestión de múltiples agentes (futura expansión)

**Comunicaciones:**
- **→ World**: Envía acciones para modificar el entorno
- **← World**: Recibe percepciones sensoriales
- **→ Memory Systems**: Consulta y almacena memorias
- **← Memory Systems**: Recibe conocimiento aprendido
- **→ UI**: Proporciona estado interno para visualización

### **4. cognition/ (Sistema Cognitivo)**
**Responsabilidades:**
- Procesar información sensorial en conocimiento
- Gestionar memorias a corto y largo plazo
- Implementar mecanismos de aprendizaje
- Generar decisiones basadas en conocimiento y necesidades

#### **Submódulos de cognition/:**

**a) memory/ (Sistema de Memoria)**
- **episodic_memory.py**: Almacena experiencias secuenciales
- **semantic_memory.py**: Almacena conceptos y relaciones
- **working_memory.py**: Mantiene información temporal para procesamiento
- **memory_consolidation.py**: Proceso de "sueño" que fortalece memorias

**Responsabilidades específicas:**
- Almacenar y recuperar experiencias pasadas
- Formar conceptos abstractos a partir de experiencias
- Consolidar memorias importantes durante períodos de inactividad
- Olvidar información irrelevante

**b) perception/ (Sistema de Percepción)**
- **vision.py**: Procesa información visual del entorno
- **proprioception.py**: Sentido de posición corporal
- **interoception.py**: Sentidos internos (hambre, fatiga)

**Responsabilidades específicas:**
- Convertir datos crudos del mundo en información estructurada
- Filtrar información irrelevante
- Detectar cambios importantes en el entorno

**c) learning/ (Sistema de Aprendizaje)**
- **reinforcement.py**: Aprendizaje por refuerzo (recompensas/castigos)
- **imitation.py**: Aprendizaje por imitación de otros agentes
- **curiosity.py**: Mecanismo de exploración intrínseca

**Responsabilidades específicas:**
- Ajustar comportamiento basado en consecuencias
- Copiar acciones exitosas de otros
- Motivar la exploración de lo desconocido

**d) drives/ (Sistema Motivacional)**
- **homeostasis.py**: Regula necesidades básicas
- **motivations.py**: Gestiona prioridades y toma de decisiones

**Responsabilidades específicas:**
- Generar señales de necesidad (hambre, sueño, etc.)
- Calcular urgencia de cada necesidad
- Decidir qué acción tomar basado en necesidades prioritarias

**Comunicaciones del sistema cognition/:**
- **← Agent**: Recibe percepciones y estado interno
- **→ Agent**: Envía decisiones y acciones sugeridas
- **↔ Memory Systems**: Lectura/escritura constante de memorias
- **→ UI**: Proporciona datos para visualización cognitiva

### **5. ui/ (Interfaz de Usuario)**
**Responsabilidades:**
- Renderizar el mundo y los agentes visualmente
- Mostrar información del estado interno de los agentes
- Proporcionar controles para el usuario ("Dios")
- Visualizar procesos cognitivos (memoria, pensamiento)

**Componentes principales:**
- **simulation_view.py**: Vista principal del mundo
- **agent_panel.py**: Panel de información del agente
- **memory_viewer.py**: Visualizador de memoria
- **god_controls.py**: Controles para intervenir en la simulación

**Comunicaciones:**
- **← World**: Recibe datos para renderizar el entorno
- **← Agent**: Recibe estado interno para mostrar
- **← Memory Systems**: Recibe datos de memoria para visualizar
- **→ main.py**: Envía eventos de usuario (clicks, teclas)

### **6. utils/ (Utilidades)**
**Responsabilidades:**
- Logging y depuración del sistema
- Medición y evaluación del desempeño
- Serialización (guardar/cargar estados)
- Herramientas de visualización de datos

**Componentes principales:**
- **logger.py**: Sistema de logging estructurado
- **metrics.py**: Cálculo y visualización de métricas
- **serialization.py**: Guardado y carga de simulaciones
- **visualization.py**: Gráficos y visualizaciones avanzadas

**Comunicaciones:**
- **← Todos los módulos**: Recibe datos para logging
- **→ main.py**: Proporciona informes y métricas

### **7. core/ (Núcleo del Sistema)**
**Responsabilidades:**
- Definir configuraciones globales
- Proporcionar constantes del sistema
- Gestionar parámetros de simulación

**Comunicaciones:**
- **→ Todos los módulos**: Proporciona configuraciones

## **Flujos de Comunicación Específicos**

### **Flujo 1: Ciclo de Decisión-Acción**
```
1. World → Agent (percepción): "Hay una manzana en (x,y)"
2. Agent → Perception: "Procesa esta información visual"
3. Perception → Memory: "¿He visto esto antes?"
4. Memory → Agent: "Sí, las manzanas reducen el hambre"
5. Drives → Agent: "Hambre=80%, prioridad ALTA"
6. Learning → Agent: "La acción 'comer' tuvo recompensa +1 antes"
7. Agent → World: "Ejecutar acción: mover hacia (x,y) y comer"
8. World → Agent: "Resultado: +30 energía, hambre -50"
9. Agent → Memory: "Almacenar experiencia: manzana→comer→recompensa"
```

### **Flujo 2: Consolidación de Memoria**
```
1. Agent → MemoryConsolidation: "Fatigue > 70%, iniciar consolidación"
2. MemoryConsolidation → EpisodicMemory: "Obtener experiencias recientes"
3. EpisodicMemory → MemoryConsolidation: "Lista de 100 eventos"
4. MemoryConsolidation → Learning: "¿Cuáles eventos fueron importantes?"
5. Learning → MemoryConsolidation: "Eventos con |recompensa| > 0.5"
6. MemoryConsolidation → SemanticMemory: "Convertir eventos importantes a conceptos"
7. SemanticMemory → Agent: "Concepto actualizado: 'manzana es comida'"
```

### **Flujo 3: Intervención del Usuario ("Dios")**
```
1. User → GodControls (UI): "Click en posición (x,y)"
2. GodControls → main.py: "Añadir manzana en (x,y)"
3. main.py → World: "Crear objeto 'manzana' en (x,y)"
4. World → SimulationView: "Actualizar render con nuevo objeto"
5. Agent (en próximo tick): Percibe nueva manzana automáticamente
```

## **Funcionalidades por Fase de Implementación**

### **Fase 1-2: Base del Sistema (Semanas 1-2)**
**Funcionalidades Implementadas:**
- [x] **World**: Mundo 2D con objetos básicos (manzana, fuego, cama)
- [x] **Agent**: Movimiento básico, estado interno simple (energía, hambre)
- [x] **UI**: Renderizado básico del mundo y el agente
- [x] **Main**: Bucle de simulación funcionando

**Comunicaciones establecidas:**
- Mundo → Agente (percepciones básicas)
- Agente → Mundo (acciones de movimiento)
- Main → UI (ciclo de render)

### **Fase 3-4: Memoria y Cognición Básica (Semanas 3-6)**
**Funcionalidades a Implementar:**
- [ ] **EpisodicMemory**: Almacenar secuencias de (estado, acción, recompensa)
- [ ] **WorkingMemory**: Mantener 5-10 elementos en mente para decisiones
- [ ] **PerceptionSystem**: Convertir píxeles/posiciones en conceptos ("manzana cerca")
- [ ] **BasicDrives**: Sistema de hambre que crece con el tiempo
- [ ] **ReinforcementLearning**: Q-learning simple para asociar acciones con recompensas

**Nuevas Comunicaciones:**
- Perception → Memory (almacenar percepciones)
- Memory → Agent (recuperar experiencias pasadas)
- Drives → Agent (señales de necesidad)
- Learning → Agent (predicciones de recompensa)

### **Fase 5-6: Aprendizaje y Decisión (Semanas 7-8)**
**Funcionalidades a Implementar:**
- [ ] **SemanticMemory**: Grafo de conceptos y relaciones
- [ ] **CuriosityDrive**: Motivación para explorar áreas desconocidas
- [ ] **ActionSelection**: Sistema que balancea explotación vs exploración
- [ ] **MemoryConsolidation**: Proceso periódico que fortalece memorias importantes
- [ ] **AdvancedUI**: Paneles para ver memoria y estado interno

**Nuevas Comunicaciones:**
- Agent → Learning (experiencias para aprender)
- Learning → SemanticMemory (extraer conceptos de experiencias)
- MemoryConsolidation → EpisodicMemory (seleccionar qué fortalecer)
- UI ← Memory (visualizar contenido de memoria)

### **Fase 7-8: Sistema Complejo (Semanas 9-10)**
**Funcionalidades a Implementar:**
- [ ] **FatigueSystem**: Necesidad de sueño/descanso
- [ ] **EmotionalSystem**: Estados afectivos que modulan decisiones
- [ ] **SocialLearning**: Capacidad de aprender observando (si hay múltiples agentes)
- [ ] **DevelopmentStages**: Diferentes capacidades según "edad" del agente
- [ ] **Save/Load**: Persistencia completa del estado de simulación

**Nuevas Comunicaciones:**
- EmotionalSystem → ActionSelection (modulación de decisiones)
- SocialLearning → Memory (observaciones de otros agentes)
- DevelopmentStages → Todos los módulos (capacidades variables)

### **Fase 9-10: Refinamiento y Evaluación (Semanas 11-12)**
**Funcionalidades a Implementar:**
- [ ] **MetricsSystem**: Evaluación cuantitativa del desarrollo
- [ ] **AutomatedTesting**: Tests que verifican comportamientos esperados
- [ ] **PerformanceOptimization**: Mejora de rendimiento para simulaciones largas
- [ ] **Documentation**: Documentación completa del sistema
- [ ] **ExampleScenarios**: Escenarios predefinidos para demostración

**Nuevas Comunicaciones:**
- Metrics ← Todos los módulos (datos para evaluación)
- TestingFramework → Todos los módulos (verificación automática)

## **Contratos de Interfaz Clave**

### **Interfaz Agent ←→ World**
```python
class IAgentWorldInterface:
    # Mundo → Agente
    def get_perception(self) -> PerceptionData:
        """Devuelve lo que el agente puede percibir"""
        pass
    
    # Agente → Mundo  
    def execute_action(self, action: Action) -> ActionResult:
        """Ejecuta una acción y devuelve resultado"""
        pass
```

### **Interfaz Agent ←→ Memory**
```python
class IAgentMemoryInterface:
    # Agente → Memoria
    def store_experience(self, experience: Experience):
        """Almacena una nueva experiencia"""
        pass
    
    # Memoria → Agente
    def retrieve_similar(self, current_state: State, k: int=5) -> List[Experience]:
        """Recupera experiencias similares al estado actual"""
        pass
    
    def get_concept(self, concept_name: str) -> Optional[Concept]:
        """Obtiene un concepto de la memoria semántica"""
        pass
```

### **Interfaz UI ←→ Simulation**
```python
class IUISimulationInterface:
    # Simulación → UI
    def get_world_state(self) -> WorldState:
        """Obtiene estado actual para renderizado"""
        pass
    
    def get_agent_state(self, agent_id: str) -> AgentState:
        """Obtiene estado interno del agente"""
        pass
    
    # UI → Simulación
    def user_command(self, command: UserCommand):
        """Ejecuta un comando del usuario"""
        pass
```

## **Protocolos de Comunicación por Tipo de Datos**

### **Datos de Percepción (World → Agent)**
```python
PerceptionData = {
    "visual": [
        {"type": "apple", "position": (100, 100), "distance": 50},
        {"type": "fire", "position": (200, 200), "distance": 150}
    ],
    "internal": {
        "hunger": 75.5,
        "energy": 45.2,
        "fatigue": 30.1
    },
    "proprioceptive": {
        "position": (150, 150),
        "velocity": (2.5, -1.3)
    }
}
```

### **Datos de Acción (Agent → World)**
```python
Action = {
    "type": "move" | "eat" | "rest" | "explore" | "cry",
    "parameters": {
        "direction": "north" | "south" | "east" | "west",
        "target_object": "apple_123",
        "intensity": 0.8
    }
}
```

### **Datos de Experiencia (Agent → Memory)**
```python
Experience = {
    "timestamp": 123456.789,
    "state_before": PerceptionData,
    "action": Action,
    "reward": 1.5,
    "state_after": PerceptionData,
    "importance": 0.7
}
```

### **Datos de Estado del Agente (Agent → UI)**
```python
AgentState = {
    "physical": {
        "position": (150, 150),
        "energy": 45.2,
        "hunger": 75.5
    },
    "cognitive": {
        "current_goal": "find_food",
        "attention_focus": "apple_123",
        "emotional_state": "curious"
    },
    "memory_stats": {
        "episodic_count": 142,
        "semantic_concepts": 15,
        "working_memory_load": 3
    }
}
```

## **Gestión de Errores y Excepciones**

### **Errores Comunes y su Manejo:**

1. **Comunicación Mundo-Agente fallida**
   - Si el mundo no puede procesar una acción, devuelve `ActionResult(success=False, error="Invalid action")`
   - El agente debe aprender de acciones inválidas

2. **Memoria llena**
   - El sistema de memoria implementa política FIFO o por importancia
   - Loggeo de eventos de olvido para análisis

3. **Deadlocks del agente**
   - Sistema de "aburrimiento" fuerza exploración después de inactividad prolongada
   - Timeout en procesos de decisión

4. **Problemas de renderizado**
   - UI tiene modo "fallback" simple si hay errores gráficos
   - Loggeo de frames perdidos para optimización
