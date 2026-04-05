**Fase 3 (Interacción Social y Desarrollo Evolutivo)**, estructurado en **10 semanas** para un desarrollador a tiempo completo. El plan prioriza un enfoque iterativo y modular, integrando cada nueva funcionalidad sobre la sólida base de la Fase 2.

### 🗓️ **Plan de Implementación: 10 Semanas**

#### **Semana 1-2: Sistema Multi-Agente Básico**
*   **Objetivo**: Sentar las bases para que múltiples agentes con roles coexistan y se gestionen en el mundo.
*   **Tareas Clave**:
    1.  Crear las nuevas clases de agentes (`CaregiverAgent`, `PeerAgent`, `StrangerAgent`) heredando de `BabyAgentV2`.
    2.  Implementar `AgentPopulationManager` para gestionar creación, destrucción y búsqueda de agentes.
    3.  Diseñar un sistema de `RoleProfile` que defina los parámetros base de cada rol (ej: `CuriosityWeight`, `SocialBoldness`).
    4.  Actualizar la UI (`SimulationView`) para visualizar y distinguir a todos los agentes.
*   **Entregable**: Simulador con 4 agentes de roles diferentes moviéndose de forma independiente, gestionados por un sistema central.

#### **Semana 3-4: Marco de Interacciones Sociales**
*   **Objetivo**: Definir cómo y cuándo los agentes se encuentran e interactúan.
*   **Tareas Clave**:
    1.  Implementar un sistema de `SocialSensor` que detecte agentes cercanos dentro de un radio y sus acciones.
    2.  Crear un `InteractionRegistry` con tipos de interacciones básicas (`observe`, `approach`, `avoid`).
    3.  Desarrollar un `InteractionScheduler` que decida, basado en rol y estado interno, si iniciar o responder a una interacción.
    4.  Añadir visualización básica de interacciones (ej: líneas de conexión temporales en la UI).
*   **Entregable**: Agentes que pueden detectarse, acercarse o evitarse de manera deliberada según su rol.

#### **Semana 5-6: Núcleo de Aprendizaje Social**
*   **Objetivo**: Implementar los mecanismos de imitación y enseñanza.
*   **Tareas Clave**:
    1.  Extender la `EpisodicMemory` para almacenar **experiencias observadas** (modelo, acción, resultado).
    2.  Implementar `ImitationLearning`: Al buscar una acción, el agente puede muestrear de sus recuerdos de observaciones exitosas.
    3.  Implementar `TeachingBehavior` en `CaregiverAgent`: Realiza acciones demostrativas cuando un `BabyAgent` está cerca y confundido.
    4.  Crear métricas para rastrear el **Social Learning Efficiency**.
*   **Entregable**: El `BabyAgent` puede aprender a realizar una nueva acción (ej: abrir un contenedor) observando al `CaregiverAgent`, reduciendo el tiempo de aprendizaje.

#### **Semana 7-8: Sistema Emocional Avanzado & Contagio**
*   **Objetivo**: Dotar a los agentes de estados emocionales ricos que afecten su comportamiento y se transmitan.
*   **Tareas Clave**:
    1.  Implementar `EmotionalStateMachine` con emociones discretas (alegría, miedo, etc.) que modulen parámetros como `exploration_rate` o `movement_speed`.
    2.  Crear `EmotionalExpressionSystem` que cambie el color o un icono sobre el agente en la UI según su emoción.
    3.  Implementar `EmotionalContagion`: El estado emocional de un agente puede influir en el de agentes cercanos (ej: un `PeerAgent` asustado puede asustar al `BabyAgent`).
    4.  Integrar las emociones con el sistema de toma de decisiones.
*   **Entregable**: Agentes que expresen emociones visualmente y cuya toma de decisiones (ej: huir vs. explorar) se vea afectada por ellas. Demostración de contagio emocional básico.

#### **Semana 9: Desarrollo por Etapas y Comunicación Básica**
*   **Objetivo**: Introducir evolución en las capacidades del agente y un primer sistema de señales.
*   **Tareas Clave**:
    1.  Implementar `DevelopmentalStageTracker`. Definir 2-3 etapas iniciales (ej: "Reflejo", "Sensoriomotor", "Preoperacional") con restricciones (ej: en "Reflejo", no hay acceso a la memoria semántica).
    2.  Crear un sistema de `Signals` (`Communicate("food_here")`) que desencadene una animación/gesto y un cambio en el estado interno del receptor.
    3.  Conectar la transición de etapas con hitos de aprendizaje social (ej: realizar 5 imitaciones exitosas desbloquea la siguiente etapa).
*   **Entregable**: El `BabyAgent` evoluciona a una nueva etapa tras alcanzar hitos. Los agentes pueden usar señales (ej: un `CaregiverAgent` señala comida) que influyan en la atención del `BabyAgent`.

#### **Semana 10: Integración, Pruebas y Refinamiento**
*   **Objetivo**: Consolidar todas las funcionalidades, ejecutar demostraciones clave y preparar la entrega.
*   **Tareas Clave**:
    1.  Crear 3 **Escenarios de Demostración** guionados en el código para mostrar los comportamientos emergentes.
    2.  Ejecutar una **simulación larga** (10,000 ticks) para recopilar métricas de evaluación.
    3.  Optimizar rendimiento (ej: eficiencia en la búsqueda de agentes cercanos).
    4.  Documentar la API de los nuevos sistemas y escribir un breve informe de resultados.
*   **Entregable**: **Fase 3 Completada**. Un simulador estable con un ecosistema social funcional, métricas de evaluación y documentación.

### 🏗️ **Arquitectura Técnica Sugerida**

Para implementar esto de manera limpia sobre tu Fase 2, se propone esta extensión de tu estructura de directorios:

```
neuro_baby_simulator/
├── agents/
│   ├── base_agent.py           # (Existente)
│   ├── baby_agent_v2.py        # (Existente - Base para Fase 3)
│   ├── baby_agent_v3.py        # ✅ NUEVO: Agente principal con desarrollo
│   ├── caregiver_agent.py      # ✅ NUEVO
│   ├── peer_agent.py           # ✅ NUEVO
│   └── population_manager.py   # ✅ NUEVO: Gestiona todos los agentes
├── cognition/
│   ├── ...                     # (Sistemas existentes de Fase 2)
│   └── social/                 # ✅ NUEVO CARPETA
│       ├── social_sensor.py    # Detecta e interpreta otros agentes
│       ├── imitation_learner.py # Módulo de aprendizaje por observación
│       ├── emotional_engine.py # Máquina de estados emocionales y contagio
│       └── communication.py    # Sistema de señales y gestos
├── world/
│   └── objects.py              # Extender con objetos sociales (ej: juguete compartido)
└── ui/
    └── simulation_view.py      # Extender para mostrar emociones, conexiones sociales, etc.
```

### ✅ **Criterios de Éxito para la Fase 3**

El plan se considerará exitoso si, al final de la Semana 10, se cumplen estos hitos medibles:

1.  **Población Funcional**: 4 agentes de diferentes roles coexisten durante 5,000 ticks sin errores.
2.  **Aprendizaje Social Demostrado**: `BabyAgentV3` adquiere una nueva habilidad (ej: usar un objeto) **un 50% más rápido** mediante imitación que por ensayo-error solo.
3.  **Contagio Emocional Observable**: Un evento que cause miedo en un `PeerAgent` aumenta la probabilidad de que el `BabyAgent` elija una acción de evitación en un **30%**.
4.  **Desarrollo Activado**: El `BabyAgentV3` transiciona al menos una etapa de desarrollo basado en un hito cuantificable (ej: "Imitar 5 acciones diferentes").
5.  **Comunicación Efectiva**: Una señal de `CaregiverAgent` (ej: "food_here") dirige la atención del `BabyAgent` hacia el objeto señalado en **>70%** de los intentos.

### 💡 **Consejos Clave para la Implementación**

*   **Itera sobre lo Existente**: No reescribas los sistemas cognitivos de la Fase 2. **Extiéndelos**. Por ejemplo, el `ImitationLearner` debe ser un nuevo módulo que *consulta* y *añade* entradas a la `EpisodicMemory` ya existente.
*   **Mantén la Simplicidad al Comenzar**: En las primeras semanas, las interacciones pueden ser simples (acercarse/alejarse). La complejidad (cooperación) se añadirá después.
*   **Instrumenta todo desde el Día 1**: Añade loggers y contadores para cada nueva funcionalidad. Esto hará que la recolección de métricas en la Semana 10 sea trivial.
*   **El Protagonista es el `BabyAgentV3`**: Concentra las funcionalidades más avanzadas (desarrollo, imitación compleja) en este agente. Los otros roles existen principalmente para crear el contexto social que lo estimule.

Este plan está diseñado para construir de forma sólida y demostrable el ecosistema social que imaginas. Si deseas que profundice en el diseño de código para alguno de los módulos específicos, como el `EmotionalStateMachine` o el `DevelopmentalStageTracker`, puedo elaborarlo.
