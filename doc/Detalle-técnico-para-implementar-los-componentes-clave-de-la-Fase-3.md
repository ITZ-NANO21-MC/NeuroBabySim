Detalles técnico para implementar los componentes clave de la Fase 3: diagramas de flujo, pseudocódigo y criterios de aceptación específicos.

### 1. Sistema Multi-Agente y Gestión de Poblaciones

Este componente gestiona la creación, interacción básica y ciclo de vida de una población de agentes con roles distintos.

*   **Diagrama de Flujo (Ciclo Principal por Tick)**:
```mermaid
flowchart TD
    A[Inicio del Tick] --> B{Población<br>inicializada?};
    B -- No --> C[Crear agentes con roles:<br>Baby, Caregiver, Peer, Stranger];
    B -- Sí --> D;
    C --> D[Para cada Agente<br>en la población];
    D --> E[Ejecutar ciclo percepción-decisión-acción];
    E --> F[Actualizar estado interno<br>y posición en el mundo];
    F --> G{¿Tick de<br>interacción social?};
    G -- Sí --> H[Ejecutar protocolo<br>de encuentros sociales];
    G -- No --> I;
    H --> I[Actualizar UI y métricas];
    I --> J{¿Fin de<br>simulación?};
    J -- No --> A;
    J -- Sí --> K[Fin];
```

*   **Pseudocódigo Clave**:
```python
# Archivo: population_manager.py
class AgentPopulationManager:
    def __init__(self, world):
        self.world = world
        self.agents = []
        self.roles = ['baby', 'caregiver', 'peer', 'stranger']
        
    def initialize_population(self, config):
        """Crea la población inicial basada en configuración."""
        for role in self.roles:
            count = config.get(role, 1)
            for _ in range(count):
                agent = self._create_agent_by_role(role)
                agent.position = self.world.get_random_spawn_point()
                self.agents.append(agent)
    
    def _create_agent_by_role(self, role):
        """Factory method para crear agentes."""
        if role == 'baby':
            return BabyAgentV3(cognitive_architecture=self._create_baby_cognition())
        elif role == 'caregiver':
            agent = CaregiverAgent()
            agent.teaching_ propensity = 0.8  # Parámetro específico de rol
            return agent
        # ... implementar para peer y stranger
    
    def update(self, current_tick):
        """Actualiza todos los agentes y gestiona interacciones."""
        # 1. Actualizar estado individual
        for agent in self.agents:
            perception = self.world.get_perception_for(agent)
            action = agent.decide(perception)
            self.world.execute_action(agent, action)
            agent.update_internal_state()
        
        # 2. Cada N ticks, procesar encuentros sociales
        if current_tick % SOCIAL_TICK_INTERVAL == 0:
            self._process_social_encounters()
    
    def _process_social_encounters(self):
        """Detecta agentes cercanos y genera eventos de interacción."""
        for i, agent_a in enumerate(self.agents):
            for agent_b in self.agents[i+1:]:
                distance = self._calculate_distance(agent_a, agent_b)
                if distance < SOCIAL_RADIUS:
                    # Crear evento de encuentro
                    encounter = SocialEncounter(agent_a, agent_b, distance)
                    agent_a.register_encounter(encounter)
                    agent_b.register_encounter(encounter)
```

**Criterios de Aceptación**:
1. **Funcional**: El sistema crea y gestiona 4 agentes de diferentes roles que se mueven autónomamente en el mundo sin colisiones graves.
2. **Rendimiento**: Mantiene 60 FPS con 10 agentes en pantalla (hardware de referencia: CPU 4 núcleos).
3. **Observable**: La UI muestra distintivos visuales claros (color/forma) para cada rol.
4. **Robustez**: No hay crashes en una simulación de 10,000 ticks con encuentros sociales activados.

### 2. Núcleo de Aprendizaje Social (Imitación)

Este módulo permite al `BabyAgentV3` aprender nuevas habilidades observando e imitando a otros agentes.

*   **Diagrama de Flujo (Proceso de Imitación)**:
```mermaid
flowchart TD
    A[Agente observa<br>acción de otro] --> B{¿Es un modelo<br>confiable? rol=baby};
    B -- No --> C[Ignorar];
    B -- Sí --> D[Almacenar en Memoria<br>de Observación];
    D --> E{¿Estado interno coincide?<br>Ej: hambre alta & ve comer};
    E -- No --> F[Archivar como<br>observación pasiva];
    E -- Sí --> G[Recuperar experiencias<br>propias similares];
    G --> H{¿Recompensa propia fue<br>positiva?};
    H -- No --> I[Evaluar resultado<br>observado vs. propio];
    I --> J;
    H -- Sí --> J[Fusionar: acción observada<br>+ recompensa esperada];
    J --> K[Aumentar prioridad de<br>acción en política Q];
    K --> L[Ejecutar acción<br>imitada si es seguro];
```

*   **Pseudocódigo Clave**:
```python
# Archivo: social_imitation.py
class SocialImitationLearner:
    def __init__(self, episodic_memory, q_learning_system):
        self.episodic_memory = episodic_memory
        self.q_system = q_learning_system
        self.observation_buffer = []  # Observaciones recientes
        self.trusted_models = ['caregiver', 'peer']  # Roles a imitar
        
    def record_observation(self, model_agent, model_action, outcome):
        """Registra una acción observada de otro agente."""
        observation = {
            'tick': current_tick,
            'model_id': model_agent.id,
            'model_role': model_agent.role,
            'action': model_action,
            'observed_reward': outcome.reward,
            'context': self._get_current_context()
        }
        self.observation_buffer.append(observation)
        
        # Consolidar si es relevante
        if self._is_observation_relevant(observation):
            self._integrate_observation(observation)
    
    def _integrate_observation(self, observation):
        """Integra una observación relevante al propio aprendizaje."""
        # 1. Buscar experiencias propias similares
        own_experiences = self.episodic_memory.retrieve_similar(
            observation['context'], k=3
        )
        
        # 2. Calcular "valor de imitación"
        imitation_value = self._compute_imitation_value(
            observation, 
            own_experiences
        )
        
        # 3. Actualizar política Q con influencia social
        state = self._discretize_state(observation['context'])
        action = observation['action']
        
        # Fórmula híbrida: Q tradicional + factor social
        social_bonus = imitation_value * SOCIAL_LEARNING_RATE
        self.q_system.update_with_social_bonus(state, action, social_bonus)
        
        # 4. Guardar como experiencia vicaria
        vicarious_experience = self._create_vicarious_memory(observation)
        self.episodic_memory.store(vicarious_experience)
    
    def _compute_imitation_value(self, observation, own_experiences):
        """Calcula cuánto valor tiene imitar esta acción."""
        base_value = observation['observed_reward']
        
        # Ajustar por confianza en el modelo
        trust_factor = self._get_trust_factor(observation['model_role'])
        
        # Ajustar por consistencia con propia experiencia
        consistency = self._calculate_consistency(observation, own_experiences)
        
        return base_value * trust_factor * consistency
```

**Criterios de Aceptación**:
1. **Eficiencia**: El `BabyAgentV3` aprende una tarea nueva (ej: usar un interruptor para obtener comida) **un 50% más rápido** mediante imitación vs. aprendizaje por ensayo-error solo.
2. **Selectividad**: El agente imita al `CaregiverAgent` **3 veces más** que al `StrangerAgent` (métrica: acciones imitadas por rol).
3. **Integración**: Las experiencias imitadas se almacenan en la `EpisodicMemory` con flag `is_vicarious=True` y se consolidan durante el "sueño".
4. **Emergencia**: Tras 5,000 ticks, el agente desarrolla al menos **2 estrategias compuestas** (ej: esperar turno, cooperar) que no estaban programadas explícitamente.

### 3. Sistema Emocional con Contagio

Este sistema dota a los agentes de estados emocionales que afectan su comportamiento y pueden propagarse socialmente.

*   **Diagrama de Flujo (Contagio Emocional)**:
```mermaid
flowchart TD
    A[Agente A experimenta<br>emoción intensa] --> B[Mostrar expresión<br>visual/sonora];
    B --> C[Agente B dentro del<br>radio perceptual];
    C --> D{¿B reconoce expresión<br>emocional de A?};
    D -- No --> E[Sin contagio];
    D -- Sí --> F[Calcular susceptibilidad<br>de B basado en:<br>- Personalidad<br>- Relación con A<br>- Emoción actual];
    F --> G{Susceptibilidad<br>> umbral?};
    G -- No --> E;
    G -- Sí --> H[Inducir emoción en B<br>con intensidad reducida];
    H --> I[Emoción inducida afecta<br>decisión de B];
    I --> J[Reforzar vínculo social<br>entre A y B];
```

*   **Pseudocódigo Clave**:
```python
# Archivo: emotional_engine.py
class EmotionalEngine:
    def __init__(self, base_personality):
        self.emotional_state = {
            'valence': 0.0,      # -1 (negativo) a +1 (positivo)
            'arousal': 0.0,      # 0 (calmado) a 1 (excitado)
            'primary_emotion': 'neutral',
            'intensity': 0.0
        }
        self.personality = base_personality  # neuroticism, extraversion, etc.
        self.expression_intensity = 0.0
        
    def update(self, internal_state, social_events):
        """Actualiza estado emocional basado en estímulos internos y sociales."""
        # 1. Emoción base de necesidades internas
        internal_emotion = self._compute_internal_emotion(internal_state)
        
        # 2. Emoción por contagio social
        contagion_emotion = self._compute_emotional_contagion(social_events)
        
        # 3. Combinar usando dinámica de sistemas
        new_emotion = self._combine_emotions(
            internal_emotion, 
            contagion_emotion
        )
        
        # 4. Aplicar filtro de personalidad
        self.emotional_state = self._apply_personality_filter(new_emotion)
        
        # 5. Generar expresión si la intensidad supera umbral
        if self.emotional_state['intensity'] > EXPRESSION_THRESHOLD:
            self._generate_expression()
    
    def _compute_emotional_contagion(self, social_events):
        """Calcula la influencia emocional de otros agentes."""
        total_contagion = {'valence': 0.0, 'arousal': 0.0}
        
        for event in social_events:
            if event.type == 'emotional_expression':
                # Factores que modulan el contagio
                susceptibility = self._get_susceptibility(
                    event.source_agent.role,
                    event.source_agent.relationship_score
                )
                
                # Ley de distancia: más cerca = más contagio
                distance_factor = 1.0 / (1.0 + event.distance)
                
                # Empatía basada en similitud
                empathy = self._calculate_empathy(event.source_agent)
                
                # Calcular contribución
                contribution = {
                    'valence': event.emotion['valence'] * susceptibility * distance_factor * empathy,
                    'arousal': event.emotion['arousal'] * susceptibility * distance_factor * empathy
                }
                
                total_contagion['valence'] += contribution['valence']
                total_contagion['arousal'] += contribution['arousal']
        
        return total_contagion
    
    def affect_decision_making(self, action_candidates):
        """Modifica las decisiones basadas en el estado emocional."""
        modulated_candidates = []
        
        for action, q_value in action_candidates:
            # El miedo reduce la exploración y favorece acciones seguras
            if self.emotional_state['primary_emotion'] == 'fear':
                if action.is_risky:
                    q_value *= (1.0 - self.emotional_state['intensity'] * 0.5)
                else:
                    q_value *= (1.0 + self.emotional_state['intensity'] * 0.2)
            
            # La curiosidad aumenta la exploración
            elif self.emotional_state['primary_emotion'] == 'curiosity':
                if action.is_novel:
                    q_value *= (1.0 + self.emotional_state['intensity'] * 0.3)
            
            modulated_candidates.append((action, q_value))
        
        return modulated_candidates
```

**Criterios de Aceptación**:
1. **Expresión Observable**: Cada emoción primaria (alegría, miedo, tristeza, curiosidad) tiene una **representación visual distinta** (color/animación) en la UI.
2. **Contagio Medible**: Cuando un `CaregiverAgent` muestra miedo (intensidad > 0.7), el `BabyAgentV3` tiene **>40% de probabilidad** de mostrar miedo (intensidad > 0.3) dentro de los siguientes 10 ticks.
3. **Impacto en Decisiones**: Con "miedo intenso" (intensidad > 0.6), la **tasa de exploración del agente se reduce en un 60%** respecto a su línea base.
4. **Dinámica Temporal**: Las emociones decaen naturalmente; una emoción inducida sin refuerzo vuelve a neutral en **50-100 ticks**.

### 📊 **Métricas de Evaluación Consolidadas**

Para validar la Fase 3 completa, debes medir:

| Métrica | Fórmula/Cálculo | Objetivo |
|---------|----------------|----------|
| **Social Learning Efficiency** | `(T_alone - T_social) / T_alone` donde T=ticks para aprender tarea | > 0.5 (50% más rápido con observación) |
| **Emotional Synchrony** | Correlación de Pearson entre valencia emocional de pares de agentes cercanos | > 0.6 después de 1000 ticks |
| **Cooperation Rate** | `N_cooperative_interactions / N_total_interactions` entre agentes no strangers | > 0.7 en agentes "baby-caregiver" |
| **Development Milestone Accuracy** | Porcentaje de agentes que alcanzan hitos en ventana de tiempo esperada | > 80% para al menos 3 hitos clave |

### 🛠️ **Consejos de Implementación Práctica**

1.  **Comienza con Integración Minimalista**: Primero haz que el `PopulationManager` funcione con agentes "tontos". Luego añade emociones básicas, y finalmente el aprendizaje social.
2.  **Usa Tu Sistema de Logging Existente**: Extiende tu logger de la Fase 2 para capturar eventos sociales (`SOCIAL_OBSERVATION`, `EMOTIONAL_CONTAGION`), incluyendo todos los parámetros relevantes.
3.  **Configura Escenarios de Prueba Reproducibles**: Crea funciones que configuren mundos específicos para probar cada criterio de aceptación por separado.
4.  **Mantén la Separación de Roles**: El `CaregiverAgent` no debería tener el módulo `SocialImitationLearner`, pero sí un `TeachingBehavior` robusto.
