# agents/baby_agent_v3.py
"""BabyAgentV3: Hereda de V2, añade SocialSensor y foundation para desarrollo social."""

import random
import numpy as np
import time
from typing import Dict, List, Tuple, Optional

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


class BabyAgentV3(BabyAgentV2):
    """Agente bebe de Fase 3: mantiene todos los sistemas cognitivos de V2
    y añade percepcion social, foundation para imitacion y etapas de desarrollo."""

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

    def perceive(self, world_objects: List, other_agents: Optional[List] = None) -> Dict:
        """Percepcion extendida con sensores sociales."""
        # Percepcion del mundo (heredada de V2)
        perception = super().perceive(world_objects)

        # Percepcion social
        if other_agents is not None:
            others_excluding_self = [a for a in other_agents if a is not self]
            self.social_perceptions = self.social_sensor.perceive_agents(
                self.get_position(), others_excluding_self
            )
        else:
            self.social_perceptions = []

        perception['social'] = [p.to_dict() for p in self.social_perceptions]

        # Registrar observaciones sociales en buffer y en imitation learner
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

                # Registrar en imitation learner
                self.imitation_learner.add_observation(
                    model_role=sp.role,
                    action=sp.last_action,
                    reward=0.0,  # Recompensa desconocida inicialmente
                    state_context={'distance': sp.distance}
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

        # Limitar buffer de observaciones
        if len(self.observed_actions) > self.max_observed_actions:
            self.observed_actions = self.observed_actions[-self.max_observed_actions:]

        return perception

    def execute_action(self, action: str, world, other_agents: Optional[List] = None) -> Tuple[bool, str, float]:
        """Ejecuta accion (sobrescribe V2 para aceptar other_agents en perceive)."""
        # Ejecutar accion (logica heredada de V2)
        if action == 'move_up':
            success = self.move(0, -Config.AGENT_SPEED, world)
            msg = "Moving up" if success else "Blocked moving up"
        elif action == 'move_down':
            success = self.move(0, Config.AGENT_SPEED, world)
            msg = "Moving down" if success else "Blocked moving down"
        elif action == 'move_left':
            success = self.move(-Config.AGENT_SPEED, 0, world)
            msg = "Moving left" if success else "Blocked moving left"
        elif action == 'move_right':
            success = self.move(Config.AGENT_SPEED, 0, world)
            msg = "Moving right" if success else "Blocked moving right"
        elif action == 'eat':
            success, msg = self.eat(world)
        elif action == 'drink':
            success, msg = self.drink(world)
        elif action == 'rest':
            success, msg = self.rest(world)
        elif action == 'cry':
            success, msg = self.cry()
        elif action == 'explore':
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx, dy, world)
            msg = f"Exploring ({dx:.1f}, {dy:.1f})"
        elif action.startswith('approach_'):
            # Acercarse a un agente por rol
            target_role = action.split('_', 1)[1]
            success, msg = self._approach_role(target_role, world)
        else:
            success = False
            msg = f"Unknown action: {action}"

        # Calcular recompensa
        reward = self._calculate_reward(action, success, msg)

        # Actualizar estado emocional basado en recompensa y contexto
        emotion_context = self._build_emotion_context()
        self.emotional_machine.update(reward, emotion_context)

        # Aplicar bonus social SOLO si la accion tiene valor de imitacion positivo y threshold suficiente
        social_bonus = 0.0
        if self.observed_actions:
            for obs in self.observed_actions[-10:]:
                if obs['action'] == action:
                    model_role = obs['model_role']
                    imitation_value = self.imitation_learner.calculate_imitation_value(model_role, action)
                    # Solo aplicar bonus si la imitacion tiene valor positivo significativo
                    if imitation_value > 0.1:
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

        # Determinar si esta acción fue una imitación VALIDA (solo si tiene valor positivo)
        was_imitation = False
        if self.observed_actions:
            for obs in self.observed_actions[-20:]:
                if obs['action'] == action:
                    model_role = obs['model_role']
                    imitation_value = self.imitation_learner.calculate_imitation_value(model_role, action)
                    # Solo contar como imitacion si tiene valor positivo significativo
                    if imitation_value > 0.1:
                        was_imitation = True
                        model_name = obs['model_id']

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
                            details={'social_bonus': social_bonus}
                        )
                    break

        # Almacenar en memoria episódica (marcar como vicaria si fue imitación)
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

        dx = target.position[0] - self.x
        dy = target.position[1] - self.y
        dist = np.sqrt(dx ** 2 + dy ** 2)
        step = min(Config.AGENT_SPEED, dist)
        nx, ny = dx / dist * step, dy / dist * step
        success = self.move(nx, ny, world)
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

        return stats

    def get_cognitive_statistics(self) -> Dict:
        """Estadisticas completas incluyendo sociales."""
        stats = super().get_cognitive_statistics()
        stats['social'] = self.get_social_statistics()
        stats['emotional'] = self.get_emotional_statistics()
        return stats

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
