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
            'seek_food', 'navigate_to_food', 'navigate_to_water',
            'navigate_to_bed', 'navigate_away_danger',
            'cry',
        }

        # Consistencia por acción: cuántas veces se observó la acción en estado similar
        self.action_consistency: Dict[str, int] = defaultdict(int)
        self.action_success_count: Dict[str, int] = defaultdict(int)

        # Estadísticas de imitación
        self.imitation_count = 0
        self.imitation_rewards: List[float] = []
        self.social_bonus_multiplier = 2.5  # Bonus social para Q-learning (AUMENTADO de 1.5)

    def add_observation(self, model_role: str, action: str, reward: float,
                        state_context: Optional[Dict] = None):
        """Registra una observación de otro agente.

        Si reward es 0.0 (desconocida), estima una recompensa basada en
        el contexto observado (hambre del modelo + tipo de acción).

        Args:
            model_role: Rol del agente observado ('caregiver', 'peer', etc.)
            action: Acción que realizó el modelo
            reward: Recompensa que obtuvo el modelo (0.0 si desconocida)
            state_context: Contexto del estado (hunger, energy, distance, etc.)
        """
        # Filtrar acciones que no son imitables
        if action not in self.valid_imitation_actions:
            return

        # Estimar recompensa si es desconocida
        if reward == 0.0:
            reward = self._estimate_observed_reward(model_role, action, state_context)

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

    def _estimate_observed_reward(self, model_role: str, action: str,
                                   state_context: Optional[Dict]) -> float:
        """Estima la recompensa de una acción observada basada en contexto.

        Cuando no conocemos la recompensa real del modelo, inferimos cuánto
        beneficio obtuvo según su rol, acción y estado aparente.

        Returns:
            Recompensa estimada (0.0 a 2.0)
        """
        context = state_context or {}
        estimated = 0.0

        # Acciones de supervivencia: alta recompensa inherente
        if action in ('eat', 'seek_food', 'navigate_to_food'):
            estimated = 1.5  # Comer siempre es valioso
            # Bonus si el modelo parece tener hambre (motivación)
            model_hunger = context.get('model_hunger', 50)
            if model_hunger > 60:
                estimated += 0.5  # Más valioso si tenía hambre
            # Caregiver comiendo para enseñar: bonus de confianza
            if model_role == 'caregiver':
                estimated *= self.trust_by_role.get(model_role, 0.5)

        elif action in ('drink', 'navigate_to_water'):
            estimated = 1.0

        elif action == 'rest':
            estimated = 0.8
            model_energy = context.get('model_energy', 80)
            if model_energy < 40:
                estimated += 0.5

        elif action == 'navigate_away_danger':
            estimated = 1.2  # Evitar peligro es valioso

        elif action == 'explore':
            estimated = 0.2  # Exploración tiene bajo reward inmediato

        elif action in ('move_up', 'move_down', 'move_left', 'move_right'):
            estimated = 0.05  # Movimiento básico tiene bajo valor

        elif action == 'cry':
            estimated = 0.3  # Comunicación básica

        # Penalizar acciones fallidas (distancia muy grande sugiere fallo)
        distance = context.get('distance', 100)
        if distance > 180:
            estimated *= 0.3  # Probablemente no logró el objetivo

        return max(0.0, min(3.0, estimated))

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
                       threshold: float = 0.1) -> bool:
        """Decide si debe imitar una acción observada.

        Args:
            model_role: Rol del modelo observado
            action: Acción observada
            threshold: Umbral mínimo de valor de imitación (REDUCIDO de 0.2 a 0.1)

        Returns:
            True si debe imitar, False en caso contrario
        """
        imitation_value = self.calculate_imitation_value(model_role, action)
        return imitation_value > threshold

    def get_best_imitation_action(self, model_role: str = None,
                                   min_observations: int = 3) -> Optional[str]:
        """Devuelve la mejor acción para imitar basada en observaciones.

        Busca la acción con mayor valor de imitación entre las que han sido
        observadas al menos `min_observations` veces.

        Args:
            model_role: Si especificado, solo considerar acciones de este rol
            min_observations: Mínimo de observaciones para considerar una acción

        Returns:
            Nombre de la mejor acción o None si no hay suficientes datos
        """
        if not self.observations:
            return None

        # Filtrar observaciones por rol si es necesario
        relevant_obs = self.observations
        if model_role:
            relevant_obs = [o for o in self.observations if o['model_role'] == model_role]

        if not relevant_obs:
            return None

        # Calcular valor de imitación para cada acción observada
        action_values = {}
        action_counts = defaultdict(int)

        for obs in relevant_obs:
            action_counts[obs['action']] += 1

        for action, count in action_counts.items():
            if count >= min_observations:
                value = self.calculate_imitation_value(model_role or 'caregiver', action)
                if value > 0.05:  # Umbral mínimo bajo
                    action_values[action] = value

        if not action_values:
            return None

        # Devolver la acción con mayor valor
        return max(action_values, key=action_values.get)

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
