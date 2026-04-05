# cognition/social/imitation_learner.py
"""ImitationLearner: Aprendizaje por observación de otros agentes."""

import numpy as np
from typing import Dict, List, Optional, Any
from collections import defaultdict


class ImitationLearner:
    """Aprende acciones observando otros agentes, especialmente el Caregiver.

    Calcula el valor de imitación basado en:
    - reward: recompensa obtenida por el modelo
    - trust: confianza en el modelo ( Caregiver > Peer > Stranger)
    - consistency: consistencia de la acción en contextos similares
    """

    def __init__(self, agent_role: str = "baby"):
        self.agent_role = agent_role

        # Historial de observaciones
        self.observations: List[Dict] = []
        self.max_observations = 500

        # Trust por rol de modelo: cuánto confía en cada tipo de agente
        self.trust_by_role: Dict[str, float] = {
            'caregiver': 1.0,
            'peer': 0.6,
            'stranger': 0.3,
            'baby': 0.5,
        }

        # Action space valido para imitacion (acciones que el baby puede ejecutar)
        self.valid_imitation_actions = {
            'move_up', 'move_down', 'move_left', 'move_right',
            'eat', 'drink', 'rest', 'explore',
        }

        # Consistencia por acción: cuántas veces se observó la acción en estado similar
        self.action_consistency: Dict[str, int] = defaultdict(int)
        self.action_success_count: Dict[str, int] = defaultdict(int)

        # Estadísticas de imitación
        self.imitation_count = 0
        self.imitation_rewards: List[float] = []
        self.social_bonus_multiplier = 1.5  # Bonus social para Q-learning

    def add_observation(self, model_role: str, action: str, reward: float,
                        state_context: Optional[Dict] = None):
        """Registra una observación de otro agente.

        Solo registra acciones que estan en el action space valido.

        Args:
            model_role: Rol del agente observado ('caregiver', 'peer', etc.)
            action: Acción que realizó el modelo
            reward: Recompensa que obtuvo el modelo
            state_context: Contexto del estado (opcional)
        """
        # Filtrar acciones que no son imitables
        if action not in self.valid_imitation_actions:
            return

        observation = {
            'model_role': model_role,
            'action': action,
            'reward': reward,
            'state_context': state_context or {},
            'timestamp': len(self.observations),
        }
        self.observations.append(observation)

        # Limitar historial
        if len(self.observations) > self.max_observations:
            self.observations = self.observations[-self.max_observations:]

        # Actualizar consistencia
        self.action_consistency[action] += 1
        if reward > 0:
            self.action_success_count[action] += 1

    def calculate_imitation_value(self, model_role: str, action: str) -> float:
        """Calcula el valor de imitación para una acción de un modelo.

        Formula: imitation_value = reward × trust × consistency

        Returns:
            Valor de imitación (puede ser negativo si reward es negativo)
        """
        # Obtener confianza en el modelo
        trust = self.trust_by_role.get(model_role, 0.5)

        # Calcular recompensa promedio observada para esta acción de este rol
        relevant_obs = [
            o for o in self.observations
            if o['model_role'] == model_role and o['action'] == action
        ]

        if not relevant_obs:
            return 0.0

        avg_reward = np.mean([o['reward'] for o in relevant_obs])

        # Calcular consistencia normalizada
        consistency = self._get_action_consistency(action)

        # Factor de decaimiento por repeticion excesiva
        action_imitation_count = self.action_consistency.get(action, 0)
        repetition_decay = 1.0
        if action_imitation_count > 50:
            # Reducir valor gradualmente despues de 50 observaciones de la misma accion
            repetition_decay = max(0.2, 1.0 - (action_imitation_count - 50) / 200)

        # Formula: imitation_value = reward × trust × consistency × repetition_decay
        imitation_value = avg_reward * trust * consistency * repetition_decay

        return imitation_value

    def _get_action_consistency(self, action: str) -> float:
        """Calcula la consistencia de una acción (0.0 a 1.0)."""
        total = self.action_consistency.get(action, 0)
        if total == 0:
            return 0.5  # Valor por defecto sin datos

        success = self.action_success_count.get(action, 0)
        return success / total

    def get_social_bonus(self, model_role: str, action: str) -> float:
        """Calcula bonus social para aplicar a Q-learning.

        Returns:
            Bonus adicional (0.0 si no hay bonus social)
        """
        imitation_value = self.calculate_imitation_value(model_role, action)

        if imitation_value > 0.1:  # Solo bonus si la imitación es valiosa
            return imitation_value * self.social_bonus_multiplier

        return 0.0

    def should_imitate(self, model_role: str, action: str,
                       threshold: float = 0.2) -> bool:
        """Decide si debe imitar una acción observada.

        Args:
            model_role: Rol del modelo observado
            action: Acción observada
            threshold: Umbral mínimo de valor de imitación

        Returns:
            True si debe imitar, False en caso contrario
        """
        imitation_value = self.calculate_imitation_value(model_role, action)
        return imitation_value > threshold

    def get_model_trust(self, model_role: str) -> float:
        """Obtiene el nivel de confianza en un rol de modelo."""
        return self.trust_by_role.get(model_role, 0.5)

    def update_trust(self, model_role: str, delta: float):
        """Actualiza la confianza en un rol de modelo.

        Args:
            model_role: Rol del modelo
            delta: Cambio en confianza (-1.0 a 1.0)
        """
        current = self.trust_by_role.get(model_role, 0.5)
        self.trust_by_role[model_role] = max(0.0, min(1.0, current + delta))

    def record_imitation_result(self, action: str, reward: float):
        """Registra el resultado de una imitación exitosa.

        Args:
            action: Acción que fue imitada
            reward: Recompensa obtenida al imitar
        """
        self.imitation_count += 1
        self.imitation_rewards.append(reward)

        # Limitar historial de recompensas
        if len(self.imitation_rewards) > 200:
            self.imitation_rewards = self.imitation_rewards[-200:]

    def get_statistics(self) -> Dict[str, Any]:
        """Devuelve estadísticas del aprendizaje por imitación."""
        avg_imitation_reward = (
            np.mean(self.imitation_rewards) if self.imitation_rewards else 0.0
        )

        # Calcular eficiencia de imitación
        imitation_efficiency = 0.0
        if self.imitation_count > 0:
            imitation_efficiency = avg_imitation_reward / 1.0  # Normalizar

        return {
            'total_observations': len(self.observations),
            'unique_actions_observed': len(self.action_consistency),
            'imitation_count': self.imitation_count,
            'avg_imitation_reward': avg_imitation_reward,
            'imitation_efficiency': imitation_efficiency,
            'trust_by_role': dict(self.trust_by_role),
            'action_consistency': dict(self.action_consistency),
            'social_bonus_multiplier': self.social_bonus_multiplier,
        }

    def get_top_imitated_actions(self, n: int = 5) -> List[Dict]:
        """Devuelve las acciones más imitadas.

        Returns:
            Lista de dicts con action, count, avg_reward
        """
        action_stats = defaultdict(list)

        for obs in self.observations:
            action_stats[obs['action']].append(obs['reward'])

        top_actions = []
        for action, rewards in action_stats.items():
            top_actions.append({
                'action': action,
                'count': len(rewards),
                'avg_reward': np.mean(rewards),
            })

        top_actions.sort(key=lambda x: x['count'], reverse=True)
        return top_actions[:n]
