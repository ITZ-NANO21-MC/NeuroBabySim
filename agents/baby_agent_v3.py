# agents/baby_agent_v3.py
"""BabyAgentV3: Hereda de V2, añade SocialSensor y foundation para desarrollo social."""

import logging
import random
import numpy as np
import time
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger('BabyAgent')

from core.config import Config
from core.constants import ActionType, AgentState, ObjectType, SocialEventType
from agents.baby_agent_v2 import BabyAgentV2
from agents.role_profiles import RoleProfile
from cognition.social.social_sensor import SocialSensor, SocialPerception
from cognition.social.imitation_learner import ImitationLearner
from cognition.social.social_learning_logger import SocialLearningLogger
from cognition.social.emotional_engine import (
    EmotionalStateMachine,
    EmotionalExpressionSystem,
    EmotionalContagion,
)
from cognition.social.developmental_stages import DevelopmentalStageTracker, DevelopmentalStage
from cognition.social.communication import CommunicationSystem, SignalType

# Sprint 7: Metacognition
from cognition.metacognition import (
    ConfidenceEstimator,
    ErrorMonitor,
    StrategySelector,
    SelfModel,
    LearningToLearn,
)

# Sprint 8: Theory of Mind
from cognition.theory_of_mind import (
    BeliefAttribution,
    DesireAttribution,
    KnowledgeTracker,
    FalseBeliefDetector,
    VisualPerspectiveTaking,
)

# Sprint 9: Basic Natural Language
from cognition.language import (
    Vocabulary,
    GrammarEngine,
    InstructionComprehension,
    WordLearning,
    ProductionSystem,
)


class BabyAgentV3(BabyAgentV2):
    """Agente bebe de Fase 3: mantiene todos los sistemas cognitivos de V2
    y añade percepcion social, foundation para imitacion y etapas de desarrollo."""
    # --- V4 PREPARATION ---
    # El estado interno del agente se migrará a un 'BrainState'
    # gestionado por hilos/ciclos independientes.
    # ----------------------

    def __init__(self, x: int, y: int, name: str = "NeuroBaby-3"):
        super().__init__(x, y, name)
        self.role = "baby"
        self.profile = RoleProfile.baby()
        self._last_action_msg = ""

        # Social sensor (inicialmente desactivado hasta etapa sensoriomotora)
        self.social_sensor = SocialSensor(detection_radius=200.0)
        self.social_perceptions: List[SocialPerception] = []

        # Observaciones sociales recientes (para futura imitacion)
        self.observed_actions: List[Dict] = []
        self.max_observed_actions = 200

        # Imitation learner
        self.imitation_learner = ImitationLearner(agent_role="baby")

        # Social learning logger
        self.social_logger = SocialLearningLogger()

        # Sistema emocional
        self.emotional_machine = EmotionalStateMachine()
        self.emotional_expression = EmotionalExpressionSystem()
        self.emotional_contagion = EmotionalContagion(max_distance=150.0)

        # Sprint 4: Developmental stage tracker
        self.development_tracker = DevelopmentalStageTracker()

        # Sprint 5: Communication system
        self.communication_system = CommunicationSystem(self, signal_radius=200.0)
        self.received_signal_effects: List[Dict] = []

        # Sprint 7: Metacognition systems
        self.confidence_estimator = ConfidenceEstimator()
        self.error_monitor = ErrorMonitor()
        self.strategy_selector = StrategySelector()
        self.self_model = SelfModel(agent_role=self.role)
        self.learning_to_learn = LearningToLearn(
            self.q_learning, 
            self.error_monitor, 
            self.confidence_estimator
        )

        # Sprint 8: Theory of Mind systems
        self.belief_attribution = BeliefAttribution(observer_id=self.name)
        self.desire_attribution = DesireAttribution(observer_id=self.name)
        self.knowledge_tracker = KnowledgeTracker(observer_id=self.name)
        self.false_belief_detector = FalseBeliefDetector(self.knowledge_tracker)
        self.visual_perspective = VisualPerspectiveTaking()

        # Sprint 9: Language systems
        self.vocabulary = Vocabulary() # Bebé empieza sin palabras
        self.grammar_engine = GrammarEngine(self.vocabulary)
        self.instruction_comprehension = InstructionComprehension(self.grammar_engine)
        self.word_learning = WordLearning(self.vocabulary)
        self.production_system = ProductionSystem(self.grammar_engine)

        # Probabilidad de imitación activa (aumenta con observaciones)
        self.imitation_probability = 0.30  # 30% base chance de imitar (AUMENTADO de 0.15)

        # Sprint 3.1: Modificador de velocidad por emoción (arousal)
        self._speed_modifier = 1.0

    def move(self, dx: float, dy: float, world) -> bool:
        """Mover agente con velocidad modulada por emoción."""
        # Aplicar modificador de velocidad emocional
        modified_dx = dx * self._speed_modifier
        modified_dy = dy * self._speed_modifier
        return super().move(modified_dx, modified_dy, world)

    def perceive(self, world_objects: List, other_agents: Optional[List] = None) -> Dict:
        """Percepcion extendida con sensores sociales (solo si la etapa lo permite)."""
        # Percepcion del mundo (heredada de V2)
        perception = super().perceive(world_objects)

        # Sprint 4: Social perception solo habilitada en etapa sensorimotor+
        if other_agents is not None and self.development_tracker.is_capability_enabled('social_signals'):
            others_excluding_self = [a for a in other_agents if a is not self]
            self.social_perceptions = self.social_sensor.perceive_agents(
                self.get_position(), others_excluding_self
            )
        else:
            self.social_perceptions = []

        perception['social'] = [p.to_dict() for p in self.social_perceptions]

        # Sprint 4: Social observation logging solo si etapa lo permite
        if self.development_tracker.is_capability_enabled('social_signals'):
            for sp in self.social_perceptions:
                if sp.last_action and sp.last_action != 'unknown':
                    self.observed_actions.append({
                        'tick': self.age,
                        'model_id': sp.agent_id,
                        'model_role': sp.role,
                        'action': sp.last_action,
                        'distance': sp.distance,
                        'model_hunger': sp.hunger,
                        'model_energy': sp.energy,
                    })

                    # Sprint 4: Imitation learner solo si etapa lo permite
                    if self.development_tracker.is_capability_enabled('imitation'):
                        self.imitation_learner.add_observation(
                            model_role=sp.role,
                            action=sp.last_action,
                            reward=0.0,
                            state_context={
                                'distance': sp.distance,
                                'model_hunger': sp.hunger,
                                'model_energy': sp.energy,
                            }
                        )

                    # Log de evento de observación social
                    self.social_logger.log_event(
                        event_type=SocialEventType.SOCIAL_OBSERVATION,
                        observer_name=self.name,
                        model_name=sp.agent_id,
                        model_role=sp.role,
                        action=sp.last_action,
                        details={'distance': sp.distance}
                    )

                    target_loc = sp.position
                    if 'navigate_to_' in sp.last_action:
                        obj_type_str = sp.last_action.replace('navigate_to_', '')
                        if obj_type_str == 'food': obj_type_str = 'apple'
                        nearest_dist = float('inf')
                        for obj in world_objects:
                            o_type = obj['type'].value if hasattr(obj['type'], 'value') else str(obj['type'])
                            if o_type == obj_type_str:
                                ox, oy = obj['position']
                                dist = np.sqrt((sp.position[0] - ox)**2 + (sp.position[1] - oy)**2)
                                if dist < nearest_dist:
                                    nearest_dist = dist
                                    target_loc = (ox, oy)

                    # Sprint 8: Theory of Mind — registrar observaciones para ToM
                    self.belief_attribution.record_observation(
                        target_id=sp.agent_id,
                        action=sp.last_action,
                        target_location=target_loc,
                        current_tick=self.age
                    )
                    # Inferir object_type y reward basado en la acción para DesireAttribution
                    inferred_obj = None
                    inferred_reward = 0.0
                    action_str = sp.last_action
                    if 'eat' in action_str or 'food' in action_str or 'apple' in action_str:
                        inferred_obj = 'apple'
                        if action_str == 'eat': inferred_reward = 1.0
                    elif 'drink' in action_str or 'water' in action_str:
                        inferred_obj = 'water'
                        if action_str == 'drink': inferred_reward = 1.0
                    elif 'rest' in action_str or 'bed' in action_str:
                        inferred_obj = 'bed'
                        if action_str == 'rest': inferred_reward = 1.0

                    self.desire_attribution.record_action_pattern(
                        target_id=sp.agent_id,
                        action=sp.last_action,
                        object_type=inferred_obj,
                        reward_received=inferred_reward,
                        current_tick=self.age
                    )
                    
                    # Knowledge tracking: si el bebé ve al agente cerca de un objeto,
                    # el agente sabe sobre ese objeto
                    for obj in world_objects:
                        ox, oy = obj['position']
                        dist_agent_obj = np.sqrt((sp.position[0] - ox)**2 + (sp.position[1] - oy)**2)
                        if dist_agent_obj < 80:  # Agente está cerca de este objeto
                            obj_type = obj['type'].value if hasattr(obj['type'], 'value') else str(obj['type'])
                            self.knowledge_tracker.record_seen(
                                agent_id=sp.agent_id,
                                fact=obj_type,
                                location=(ox, oy),
                                current_tick=self.age
                            )

        # Limitar buffer de observaciones
        if len(self.observed_actions) > self.max_observed_actions:
            self.observed_actions = self.observed_actions[-self.max_observed_actions:]

        # Sprint 5: Recibir señales de comunicación (solo si etapa lo permite)
        if self.development_tracker.is_capability_enabled('social_signals'):
            # Las señales globales ya están en communication_system.active_signals
            # (asignadas desde main_v3.py)
            received_effects = self.communication_system.receive_signals(
                self.communication_system.active_signals, self.age
            )

            # Aplicar efectos de las señales recibidas
            for effect in received_effects:
                # Inducir emoción si aplica
                if effect.get('emotion_induced'):
                    self.emotional_machine.apply_emotion_induction(
                        effect['emotion_induced']
                    )

                # Agregar efecto de atención
                self.communication_system.receiver.add_attention_effect(
                    effect, self.age
                )
                
                # Sprint 9: Procesamiento de lenguaje
                if effect.get('text'):
                    text = effect['text']
                    
                    # 1. Aprender palabras si es necesario
                    # Obtener nombres de objetos cercanos percibidos (para word learning)
                    visible_objects = [str(obj['type'].value if hasattr(obj['type'], 'value') else obj['type']) for obj in world_objects]
                    
                    # Buscar la última acción del emisor
                    sender_action = 'idle'
                    for sp in self.social_perceptions:
                        if sp.agent_id == effect['sender_id']:
                            sender_action = sp.last_action
                            break
                            
                    self.word_learning.process_utterance(text, visible_objects, sender_action)
                    
                    # 2. Comprender instrucciones
                    intent = self.instruction_comprehension.comprehend(text)
                    if intent:
                        # Convertir intención en bias para la toma de decisión
                        if intent['intent'] == 'navigate':
                            target = intent.get('target')
                            if target == 'apple' or target == 'food':
                                effect['q_bias'] = {'navigate_to_food': 0.8}
                            elif target == 'water':
                                effect['q_bias'] = {'navigate_to_water': 0.8}
                            elif target == 'bed':
                                effect['q_bias'] = {'navigate_to_bed': 0.8}
                        elif intent['intent'] == 'action':
                            effect['q_bias'] = {intent['action']: 0.8}
                            
                        # Actualizar efecto de atención con el nuevo bias
                        self.communication_system.receiver.active_attention_effects[-1] = effect

            self.received_signal_effects = received_effects

        return perception

    def choose_action(self, perception: Dict) -> Tuple[str, Dict]:
        """Elige acción con posibilidad de imitación activa y modulación emocional.

        Sprint 4: Imitación y Q-learning solo disponibles si la etapa lo permite.
        Sprint 5: Bias de comunicación influye en selección de acciones.
        """
        # Sprint 5: Aplicar bias de señales de comunicación
        communication_bias = 0.0

        # Sprint 3.4: Modular exploration rate based on current emotion
        emotion_modifier = self.emotional_machine.get_exploration_modifier()
        base_exploration = self.learning_params['exploration_rate']

        # Sprint 4: Imitation solo si etapa lo permite
        if self.development_tracker.is_capability_enabled('imitation'):
            self.q_learning.exploration_rate = base_exploration * emotion_modifier

            # Intentar imitación activa si hay suficientes observaciones
            if (len(self.observed_actions) >= 5 and
                    random.random() < self.imitation_probability):

                # Buscar mejor acción para imitar del caregiver (máxima confianza)
                best_action = self.imitation_learner.get_best_imitation_action(
                    model_role='caregiver', min_observations=2
                )

                # Si no hay buena acción de caregiver, intentar cualquier modelo
                if best_action is None:
                    best_action = self.imitation_learner.get_best_imitation_action(
                        min_observations=3
                    )

                if best_action and best_action in self.q_learning.action_space:
                    # Log de decisión de imitación
                    self.social_logger.log_event(
                        event_type=SocialEventType.SOCIAL_IMITATION,
                        observer_name=self.name,
                        model_name='active_imitation',
                        model_role='caregiver',
                        action=best_action,
                        reward=0.0,
                        details={'type': 'active_imitation'}
                    )

                    decision_info = {
                        'action': best_action,
                        'is_exploration': False,
                        'is_imitation': True,
                        'q_value': 0.0,
                        'memory_influence': {'strength': 0, 'suggested_action': None},
                        'similar_memories_count': 0,
                        'curiosity_level': self.curiosity_module.current_curiosity,
                        'state_features': perception.get('combined_state', ()),
                    }
                    return best_action, decision_info

        # Sprint 4: En etapa Reflex, solo acciones innatas permitidas
        if self.development_tracker.current_stage == DevelopmentalStage.REFLEX:
            return self._choose_reflex_action(perception)

        # Delegar a V2 para decisión normal (Q-learning + memoria + curiosidad)
        # Sprint 4: Q-learning solo si etapa lo permite
        if self.development_tracker.is_capability_enabled('q_learning'):
            self.q_learning.exploration_rate = base_exploration * emotion_modifier
            return super().choose_action(perception)
        else:
            # Sin Q-learning: acción aleatoria innata
            return self._choose_reflex_action(perception)

    def _choose_reflex_action(self, perception: Dict) -> Tuple[str, Dict]:
        """Elige una acción innata aleatoria para etapa Reflex.

        Incluye 'eat' como acción posible para permitir supervivencia básica.
        """
        reflex_actions = ['cry', 'move_up', 'move_down', 'move_left', 'move_right', 'explore', 'eat']
        action = random.choice(reflex_actions)
        decision_info = {
            'action': action,
            'is_exploration': True,
            'is_imitation': False,
            'q_value': 0.0,
            'stage_limited': True,
            'current_stage': self.development_tracker.current_stage.name,
        }
        return action, decision_info

    def execute_action(self, action: str, world, other_agents: Optional[List] = None) -> Tuple[bool, str, float]:
        """Ejecuta accion (sobrescribe V2 para aceptar other_agents en perceive)."""
        # Acciones sociales exclusivas de V3
        if action.startswith('approach_'):
            target_role = action.split('_', 1)[1]
            success, msg = self._approach_role(target_role, world)
            reward = self._calculate_reward(action, success, msg)
        # Delegar al padre para acciones con correcciones de navegación y supervivencia
        else:
            # Llamar al execute_action de V2 que tiene smart eat y navegación
            # V2 devuelve (success, msg, reward) pero ignoramos reward aquí
            # porque V3 calcula su propia recompensa con social bonus
            success, msg, _ = super().execute_action(action, world)
            reward = self._calculate_reward(action, success, msg)

        # Actualizar estado emocional basado en recompensa y contexto
        emotion_context = self._build_emotion_context()
        self.emotional_machine.update(reward, emotion_context)

        # Sprint 3.1: Aplicar modificador de velocidad por emoción (arousal)
        self._speed_modifier = self.emotional_machine.get_movement_modifier()

        # Aplicar bonus social SOLO si la accion tiene valor de imitacion positivo y threshold suficiente
        social_bonus = 0.0
        if self.observed_actions:
            for obs in self.observed_actions[-10:]:
                if obs['action'] == action:
                    model_role = obs['model_role']
                    imitation_value = self.imitation_learner.calculate_imitation_value(model_role, action)
                    # Solo aplicar bonus si la imitacion tiene valor positivo (umbral reducido)
                    if imitation_value > 0.05:
                        social_bonus = imitation_value * self.imitation_learner.social_bonus_multiplier
                    break

        reward += social_bonus

        # Aprender si hay estado previo
        if (self.previous_state is not None and
                self.previous_action is not None and
                self.cognitive_state.get('learning_enabled', True)):
            current_state = self._get_current_state_tuple()
            if action in self.q_learning.action_space:
                action_idx = self.q_learning.action_space.index(action)

                # Aplicar bonus social y bias emocional al Q-learning
                q_bonus = social_bonus * 0.1  # Factor de escala para Q-learning
                emotional_bias = self.emotional_machine.get_q_value_bias(action)
                adjusted_reward = reward + q_bonus + emotional_bias

                self.q_learning.learn(
                    self.previous_state, action_idx, adjusted_reward, current_state, done=False
                )
            if random.random() < 0.1:
                self.q_learning.experience_replay(batch_size=16)

        # Determinar si esta acción fue una imitación (acción que coincide con observada)
        was_imitation = False
        if self.observed_actions:
            for obs in self.observed_actions[-20:]:
                if obs['action'] == action:
                    model_role = obs['model_role']
                    imitation_value = self.imitation_learner.calculate_imitation_value(model_role, action)
                    model_name = obs['model_id']

                    # Sprint 4 (correction): En etapa Sensorimotor, cualquier acción observada exitosa
                    # cuenta como imitación para permitir la transición a Preoperacional
                    is_sensorimotor = self.development_tracker.current_stage == DevelopmentalStage.SENSORIMOTOR

                    if imitation_value > 0.05 or (is_sensorimotor and success):
                        was_imitation = True

                        # Registrar resultado de imitación
                        self.imitation_learner.record_imitation_result(action, reward)

                        # Log de evento de imitación social
                        self.social_logger.log_event(
                            event_type=SocialEventType.SOCIAL_IMITATION,
                            observer_name=self.name,
                            model_name=model_name,
                            model_role=model_role,
                            action=action,
                            reward=reward,
                            details={'social_bonus': social_bonus, 'stage_imitation': is_sensorimotor}
                        )
                    break

        # Sprint 4: Registrar hitos para desarrollo (eat success)
        if action == 'eat' and success:
            self.development_tracker.record_eat_success()

        # Sprint 4: Registrar imitación exitosa
        if was_imitation and success:
            self.development_tracker.record_imitation(action)

        # Sprint 4: Verificar transiciones de etapa
        stage_transition = self.development_tracker.check_milestones(self.age)
        if stage_transition is not None:
            self._on_stage_transition(stage_transition)

        # Sprint 5: Emitir señales automáticas basadas en contexto
        if self.development_tracker.is_capability_enabled('social_signals'):
            # Actualizar communication system
            self.communication_system.update(self.age)

            # Emitir señal de peligro si hay fuego cerca (usando world objects)
            nearby_objects = world.get_nearby_objects(self.get_position(), 150) if hasattr(world, 'get_nearby_objects') else []
            for obj in nearby_objects:
                obj_type = obj.type.value if hasattr(obj.type, 'value') else str(obj.type)
                if obj_type == 'fire':
                    fire_pos = (obj.x, obj.y) if hasattr(obj, 'x') else obj.get_position()
                    danger_signal = self.communication_system.emit(
                        SignalType.DANGER, fire_pos, self.age
                    )
                    if danger_signal:
                        self.social_logger.log_event(
                            event_type=SocialEventType.SIGNAL_EMIT,
                            observer_name=self.name,
                            model_name=self.name,
                            model_role=self.role,
                            action='danger_signal',
                            reward=0.0,
                            details={'signal_type': 'danger', 'fire_position': fire_pos}
                        )
                    break

        # Almacenar en memoria episódica (solo si etapa lo permite, marcar como vicaria si fue imitación)
        if self.development_tracker.is_capability_enabled('episodic_memory'):
            from cognition.memory.episodic_memory import MemoryEvent
            memory_event = MemoryEvent(
                timestamp=time.time(),
                state_before=self._get_current_state_dict(),
                action=action,
                reward=reward,
                state_after=self._get_current_state_dict(),
                importance=abs(reward),
                is_vicarious=was_imitation,
            )
            # Atributos extra para persistencia en SQLite
            memory_event.location = self.get_position()
            memory_event.object_id = getattr(self, '_last_target_id', None)
            memory_event.emotion_context = self.emotional_machine.state.value if hasattr(self.emotional_machine.state, 'value') else str(self.emotional_machine.state)
            self.episodic_memory.add(memory_event)

        self.previous_state = self._get_current_state_tuple()
        self.previous_action = action
        self.previous_hunger = self.hunger
        self.previous_energy = self.energy
        self._last_action_msg = msg
        # Guardar accion real para observacion social
        self._last_action = action

        # Actualizar estado interno (incrementa age, metabolismo, etc.)
        self.update_internal_state()

        # Sprint 7: Actualizar metacognición
        self.confidence_estimator.update(action, reward, self._get_current_state_tuple(), self.age)
        error_event = self.error_monitor.update(action, reward, self.age)
        self.self_model.update_skill(action, success, reward, self.age)

        # Sprint 8: Theory of Mind — actualizar decaimiento periódico
        if self.age % 100 == 0:
            self.belief_attribution.apply_decay(self.age)
            self.desire_attribution.apply_decay(self.age)
            self.learning_to_learn.update(self.age, self.age)

        # Si hay error detectado, ajustar comportamiento
        if error_event:
            # Aumentar exploración temporalmente
            self.learning_params['exploration_rate'] = min(
                0.5,
                self.learning_params['exploration_rate'] + self.error_monitor.get_exploration_boost()
            )

        # Sprint 7: Seleccionar estrategia metacognitiva
        avg_confidence = self.confidence_estimator.get_average_confidence(self.age)
        alert_level = self.error_monitor.alert_level
        context = {
            'nearby_agents': len(self.social_perceptions),
        }
        self._current_strategy = self.strategy_selector.select_strategy(
            avg_confidence, alert_level, context
        )

        # Snapshot de confianza periódico
        if self.age % 50 == 0:
            self.confidence_estimator.record_confidence_snapshot(self.age)

        # Sprint 9: Producción de lenguaje
        if self.development_tracker.is_capability_enabled('social_signals'):
            text_to_speak = ""
            if self.hunger > 60:
                text_to_speak = self.production_system.express_need('hunger')
            elif self.energy < 30:
                text_to_speak = self.production_system.express_need('energy')
                
            if text_to_speak and len(text_to_speak) > 0:
                self.communication_system.emit(
                    SignalType.SPEECH, current_tick=self.age, text=text_to_speak
                )

        return success, msg, reward

    def _approach_role(self, target_role: str, world) -> Tuple[bool, str]:
        """Intenta acercarse al agente mas cercano del rol especificado."""
        target = None
        min_dist = float('inf')
        for sp in self.social_perceptions:
            if sp.role == target_role:
                if sp.distance < min_dist:
                    min_dist = sp.distance
                    target = sp

        if target is None or min_dist < 30:
            return False, f"No {target_role} nearby to approach"

        success = self.move_to_target(target.position, world, speed_modifier=Config.AGENT_SPEED)
        return success, f"Approaching {target_role}" if success else f"Blocked approaching {target_role}"

    def get_social_statistics(self) -> Dict:
        """Estadisticas de sistemas sociales."""
        stats = {
            'social_sensor_radius': self.social_sensor.detection_radius,
            'nearby_agents': len(self.social_perceptions),
            'observed_actions_count': len(self.observed_actions),
            'roles_observed': list(set(o['model_role'] for o in self.observed_actions)),
        }

        # Añadir estadisticas de imitacion
        stats['imitation'] = self.imitation_learner.get_statistics()
        stats['social_learning'] = self.social_logger.get_statistics()

        # Sprint 5: Estadísticas de comunicación
        stats['communication'] = self.communication_system.get_statistics()
        stats['received_signals_count'] = len(self.received_signal_effects)

        return stats

    def get_cognitive_statistics(self) -> Dict:
        """Estadisticas completas incluyendo sociales, desarrollo y metacognición."""
        stats = super().get_cognitive_statistics()
        stats['social'] = self.get_social_statistics()
        stats['emotional'] = self.get_emotional_statistics()
        stats['development'] = self.development_tracker.get_statistics()

        # Sprint 7: Metacognición
        stats['metacognition'] = {
            'confidence': self.confidence_estimator.get_statistics(),
            'errors': self.error_monitor.get_statistics(),
            'strategy': self.strategy_selector.get_statistics(),
            'self_model': self.self_model.get_statistics(),
            'current_strategy': self._current_strategy.value if hasattr(self, '_current_strategy') else 'unknown',
        }

        # Sprint 8: Theory of Mind
        stats['theory_of_mind'] = {
            'beliefs': self.belief_attribution.get_statistics(),
            'desires': self.desire_attribution.get_statistics(),
            'knowledge': self.knowledge_tracker.get_statistics(),
            'perspective': self.visual_perspective.get_statistics(),
        }
        return stats

    def _on_stage_transition(self, transition):
        """Maneja una transición de etapa de desarrollo.

        Args:
            transition: StageTransition con detalles de la transición.
        """
        # Activar sistemas según la nueva etapa
        new_stage = transition.to_stage

        if new_stage.value >= 1:  # Sensorimotor+
            self.cognitive_state['memory_enabled'] = True
            self.cognitive_state['learning_enabled'] = True
            logger.info(f"Episodic memory and Q-learning ENABLED")

        if new_stage.value >= 2:  # Preoperational+
            self.cognitive_state['social_enabled'] = True
            logger.info(f"Social systems and imitation ENABLED")

        # Log visual en consola
        print(f"\n{'='*60}")
        print(f"🧒 DEVELOPMENT STAGE TRANSITION!")
        print(f"   From: {transition.from_stage.name}")
        print(f"   To:   {transition.to_stage.name}")
        print(f"   Milestone: {transition.milestone_name}")
        print(f"   Tick: {transition.tick}")
        print(f"{'='*60}\n")

    def _build_emotion_context(self) -> Dict:
        """Construye el contexto para el motor emocional."""
        context = {
            'blocked': False,
            'nearby_danger': False,
            'danger_intensity': 0.0,
            'social_interaction': False,
            'social_role': 'unknown',
            'social_reward': 0.0,
        }

        # Verificar peligro cercano (fuego)
        if hasattr(self, 'vision_perception'):
            for obj in self.vision_perception.get('objects', []):
                if obj.get('type') == 'fire':
                    context['nearby_danger'] = True
                    dist = obj.get('distance', 150)
                    context['danger_intensity'] = max(0, 1.0 - dist / 150.0)
                    break

        # Verificar interacción social reciente
        if self.observed_actions:
            recent = self.observed_actions[-1]
            context['social_interaction'] = True
            context['social_role'] = recent.get('model_role', 'unknown')
            # Recompensa social estimada
            if recent.get('distance', 150) < 50:
                context['social_reward'] = 0.3

        return context

    def apply_emotional_contagion(self, other_agents: Optional[List] = None):
        """Aplica contagio emocional de agentes cercanos."""
        if other_agents is None:
            return

        for agent in other_agents:
            if not hasattr(agent, 'emotional_machine'):
                continue

            dist = np.sqrt((agent.x - self.x) ** 2 + (agent.y - self.y) ** 2)
            if dist > self.emotional_contagion.max_distance:
                continue

            # Contagio DE otros agentes hacia mí
            source_emotion = agent.emotional_machine.state
            source_role = getattr(agent, 'role', 'unknown')
            receiver_role = getattr(self, 'role', 'baby')

            self.emotional_contagion.apply_contagion(
                self.emotional_machine, source_emotion, source_role, receiver_role, dist
            )

    def get_emotion_display_info(self) -> Dict:
        """Obtiene información de emoción para renderizado en UI."""
        return self.emotional_expression.get_display_info(self.emotional_machine.state)

    def get_emotional_statistics(self) -> Dict:
        """Estadísticas del sistema emocional."""
        stats = self.emotional_machine.get_statistics()
        stats['contagion'] = self.emotional_contagion.get_statistics()
        return stats

    def save_state(self):
        """Guarda el estado completo del agente (JSON, Pickle, SQLite)."""
        from core.data_manager import DataManager
        save_dir = getattr(self, 'save_dir', 'saves')
        dm = DataManager(save_dir=save_dir, db_name=getattr(self, 'db_name', 'memory.db'))
        
        state_dict = {
            'age': self.age,
            'hunger': self.hunger,
            'energy': self.energy,
            'state': self.state.value if hasattr(self.state, 'value') else str(self.state),
            'development_stage': self.development_tracker.current_stage.name,
        }
        dm.save_state_json(self.name, state_dict)
        
        brain_dict = {
            'q_table': {k: v.tolist() if hasattr(v, 'tolist') else list(v)
                        for k, v in self.q_learning.q_table.items()},
            'semantic_memory': self.semantic_memory.graph,
        }
        dm.save_brain_pickle(self.name, brain_dict)
        
        if hasattr(self, 'episodic_memory') and self.episodic_memory.memories:
            # We add tick to memories before saving so DataManager can extract it
            for i, m in enumerate(self.episodic_memory.memories):
                if not hasattr(m, 'tick'):
                    m.tick = self.age - len(self.episodic_memory.memories) + i
            dm.save_episodic_events_batch(self.name, list(self.episodic_memory.memories))
            
        logger.info(f"Agente {self.name} guardado correctamente (Edad: {self.age}).")

    def load_state(self) -> bool:
        """Carga el estado del agente desde el sistema de persistencia."""
        from core.data_manager import DataManager
        from cognition.social.developmental_stages import DevelopmentalStage
        import time
        
        save_dir = getattr(self, 'save_dir', 'saves')
        dm = DataManager(save_dir=save_dir, db_name=getattr(self, 'db_name', 'memory.db'))
        state_dict = dm.load_state_json(self.name)
        if not state_dict:
            return False
            
        self.age = state_dict.get('age', 0)
        self.hunger = state_dict.get('hunger', 0.0)
        self.energy = state_dict.get('energy', 100.0)
        
        stage_str = state_dict.get('development_stage', 'REFLEX')
        if hasattr(DevelopmentalStage, stage_str):
            self.development_tracker.current_stage = DevelopmentalStage[stage_str]
            if self.development_tracker.current_stage.value >= 1:
                self.cognitive_state['memory_enabled'] = True
                self.cognitive_state['learning_enabled'] = True
            if self.development_tracker.current_stage.value >= 2:
                self.cognitive_state['social_enabled'] = True
                
        brain_dict = dm.load_brain_pickle(self.name)
        if brain_dict:
            import numpy as np
            from collections import defaultdict
            raw_q = brain_dict.get('q_table', {})
            restored = defaultdict(lambda: np.zeros(len(self.q_learning.action_space)))
            for k, v in raw_q.items():
                restored[k] = np.array(v)
            self.q_learning.q_table = restored
            if 'semantic_memory' in brain_dict:
                self.semantic_memory.graph = brain_dict['semantic_memory']
                
        if hasattr(self, 'episodic_memory'):
            events_data = dm.load_episodic_events(self.name, limit=1000)
            from cognition.memory.episodic_memory import MemoryEvent
            self.episodic_memory.memories.clear()
            for e_dict in events_data:
                ev = MemoryEvent(
                    timestamp=time.time(),
                    state_before={},
                    action=e_dict['type'],
                    reward=e_dict['reward'],
                    state_after={},
                    importance=abs(e_dict['reward'])
                )
                ev.tick = e_dict['tick']
                self.episodic_memory.memories.append(ev)
                
        logger.info(f"Agente {self.name} cargado correctamente (Edad: {self.age}).")
        return True
