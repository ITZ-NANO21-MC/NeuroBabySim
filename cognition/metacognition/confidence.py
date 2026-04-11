# cognition/metacognition/confidence.py
"""ConfidenceEstimator: Estima la confianza del agente en sus propias decisiones.

Fórmula: confidence = f(experience_count, reward_variance, recency, consistency)

El agente evalúa cuánta confianza tiene en cada valor-Q y en cada tipo de acción,
basado en cuántas veces lo ha intentado, qué tan consistentes han sido los resultados,
y qué tan reciente es la última experiencia.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from collections import defaultdict


class ActionConfidence:
    """Registra estadísticas de confianza para una acción específica."""

    def __init__(self):
        self.experience_count: int = 0
        self.total_reward: float = 0.0
        self.reward_history: List[float] = []
        self.max_history: int = 50
        self.last_updated_tick: int = 0
        self.success_count: int = 0  # Reward > 0

    def update(self, reward: float, current_tick: int):
        """Actualiza estadísticas con nueva recompensa."""
        self.experience_count += 1
        self.total_reward += reward
        self.reward_history.append(reward)
        self.last_updated_tick = current_tick

        if reward > 0:
            self.success_count += 1

        if len(self.reward_history) > self.max_history:
            self.reward_history = self.reward_history[-self.max_history:]

    @property
    def mean_reward(self) -> float:
        """Recompensa promedio."""
        if self.experience_count == 0:
            return 0.0
        return self.total_reward / self.experience_count

    @property
    def reward_variance(self) -> float:
        """Varianza de la recompensa (medida de incertidumbre)."""
        if len(self.reward_history) < 2:
            return 1.0  # Alta incertidumbre con pocas muestras
        return float(np.var(self.reward_history))

    @property
    def success_rate(self) -> float:
        """Tasa de éxito (reward > 0)."""
        if self.experience_count == 0:
            return 0.0
        return self.success_count / self.experience_count

    def get_confidence(self, current_tick: int) -> float:
        """Calcula confianza en esta acción (0.0 a 1.0).

        Factores:
        1. experience_count: Más experiencias → más confianza (log scale)
        2. reward_variance: Menos varianza → más confianza
        3. recency: Más reciente → más confianza (decay exponencial)
        4. success_rate: Más éxitos → más confianza
        """
        if self.experience_count == 0:
            return 0.0

        # Factor 1: Experiencia (log scale, saturado a 0.4)
        experience_factor = min(0.4, np.log(self.experience_count + 1) / np.log(100) * 0.4)

        # Factor 2: Varianza inversa (0 a 0.3)
        variance_factor = max(0.0, 0.3 - self.reward_variance * 0.3)

        # Factor 3: Recencia (0 a 0.15)
        recency = current_tick - self.last_updated_tick
        recency_factor = 0.15 * np.exp(-recency / 200.0)

        # Factor 4: Tasa de éxito (0 a 0.15)
        success_factor = self.success_rate * 0.15

        confidence = experience_factor + variance_factor + recency_factor + success_factor
        return min(1.0, max(0.0, confidence))


class ConfidenceEstimator:
    """Estima confianza del agente en sus decisiones.

    Mantiene estadísticas por acción y por estado-acción (Q-value confidence).
    Proporciona métodos para consultar confianza y obtener las top-N acciones
    por confianza.
    """

    def __init__(self):
        # Confianza por acción (global)
        self.action_confidences: Dict[str, ActionConfidence] = defaultdict(ActionConfidence)

        # Confianza por estado-acción (para Q-table entries)
        self.state_action_confidences: Dict[Tuple, ActionConfidence] = defaultdict(ActionConfidence)

        # Historial de confianza reciente
        self.recent_confidence_history: List[float] = []
        self.max_history: int = 200

        # Parámetros
        self.decay_rate: float = 0.001  # Decaimiento de confianza por inactividad

    def update(self, action: str, reward: float, state: Optional[Tuple] = None,
               current_tick: int = 0):
        """Actualiza confianza tras ejecutar una acción.

        Args:
            action: Acción ejecutada
            reward: Recompensa recibida
            state: Estado en que se ejecutó (opcional, para Q-value confidence)
            current_tick: Tick actual de la simulación
        """
        self.action_confidences[action].update(reward, current_tick)

        if state is not None:
            key = (state, action)
            self.state_action_confidences[key].update(reward, current_tick)

    def get_action_confidence(self, action: str, current_tick: int = 0) -> float:
        """Obtiene confianza en una acción específica (0.0 a 1.0)."""
        return self.action_confidences[action].get_confidence(current_tick)

    def get_state_action_confidence(self, state: Tuple, action: str,
                                     current_tick: int = 0) -> float:
        """Obtiene confianza en un Q-value específico (estado-acción)."""
        key = (state, action)
        if key in self.state_action_confidences:
            return self.state_action_confidences[key].get_confidence(current_tick)
        # Fallback a confianza global de la acción
        return self.get_action_confidence(action, current_tick) * 0.8

    def get_top_actions(self, n: int = 3, current_tick: int = 0) -> List[Tuple[str, float]]:
        """Obtiene las top-N acciones por confianza.

        Returns:
            Lista de (action, confidence) ordenada por confianza descendente
        """
        actions_with_confidence = [
            (action, conf.get_confidence(current_tick))
            for action, conf in self.action_confidences.items()
            if conf.experience_count > 0
        ]
        actions_with_confidence.sort(key=lambda x: -x[1])
        return actions_with_confidence[:n]

    def get_average_confidence(self, current_tick: int = 0) -> float:
        """Confianza promedio sobre todas las acciones con experiencias."""
        actions = [conf for conf in self.action_confidences.values()
                   if conf.experience_count > 0]
        if not actions:
            return 0.0
        return np.mean([conf.get_confidence(current_tick) for conf in actions])

    def get_confidence_for_actions(self, actions: List[str],
                                    current_tick: int = 0) -> Dict[str, float]:
        """Obtiene confianza para una lista específica de acciones.

        Returns:
            Dict de {action: confidence}
        """
        return {
            action: self.get_action_confidence(action, current_tick)
            for action in actions
        }

    def apply_decay(self, current_tick: int):
        """Aplica decaimiento de confianza por inactividad.

        Acciones no usadas recientemente pierden confianza gradualmente.
        """
        for action, conf in self.action_confidences.items():
            if conf.experience_count > 0:
                # Reducir confianza si no se ha usado en mucho tiempo
                recency = current_tick - conf.last_updated_tick
                if recency > 500:
                    # Penalizar suavemente
                    conf.total_reward *= 0.99
                    conf.success_count = max(0, conf.success_count - 0.01)

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas del estimador de confianza."""
        actions_with_data = {
            action: {
                'confidence': conf.get_confidence(self._current_tick if hasattr(self, '_current_tick') else 0),
                'experience_count': conf.experience_count,
                'mean_reward': conf.mean_reward,
                'success_rate': conf.success_rate,
                'variance': conf.reward_variance,
            }
            for action, conf in self.action_confidences.items()
            if conf.experience_count > 0
        }

        return {
            'total_actions_tracked': len(actions_with_data),
            'average_confidence': self.get_average_confidence(
                self._current_tick if hasattr(self, '_current_tick') else 0
            ),
            'action_details': actions_with_data,
            'recent_confidence_trend': (
                self.recent_confidence_history[-10:]
                if self.recent_confidence_history else []
            ),
        }

    def record_confidence_snapshot(self, current_tick: int = 0):
        """Guarda un snapshot de la confianza actual para trending."""
        avg = self.get_average_confidence(current_tick)
        self.recent_confidence_history.append(avg)
        if len(self.recent_confidence_history) > self.max_history:
            self.recent_confidence_history = self.recent_confidence_history[-self.max_history:]
        self._current_tick = current_tick
