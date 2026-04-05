# cognition/learning/curiosity.py
import numpy as np
from typing import Dict, List
import random

class CuriosityModule:
    """Módulo de curiosidad: motiva exploración de lo novedoso"""

    def __init__(self, novelty_threshold: float = 0.7,
                 curiosity_decay: float = 0.99):
        self.novelty_threshold = novelty_threshold
        self.curiosity_decay = curiosity_decay

        # Modelo interno para predecir transiciones
        self.transition_memory = {}
        self.novelty_scores = {}

        # Historial de estados visitados
        self.visited_states = []
        self.visit_counts = {}

        # Curiosidad actual
        self.current_curiosity = 1.0
        self.curiosity_history = []

    def calculate_novelty(self, state: Dict) -> float:
        """Calcula la novedad de un estado"""
        state_key = self._state_to_key(state)

        if state_key not in self.visited_states:
            # Estado completamente nuevo
            return 1.0

        # Calcular similitud con estados anteriores
        similarities = []
        for visited_state in self.visited_states[-100:]:  # Últimos 100 estados
            if visited_state != state_key:
                similarity = self._state_similarity(state_key, visited_state)
                similarities.append(similarity)

        if not similarities:
            # Si no hay estados para comparar, el estado ya no es novedoso
            visit_count = self.visit_counts.get(state_key, 0)
            # Novedad decrece con las visitas (incluso la primera)
            return max(0.0, 1.0 - visit_count * 0.2)

        # Novedad inversamente proporcional a similitud máxima
        max_similarity = max(similarities)
        novelty = 1.0 - max_similarity

        return novelty

    def _state_to_key(self, state: Dict) -> str:
        """Convierte estado a clave hashable"""
        # Extraer características clave
        features = []

        # Hambre y energía (normalizadas)
        if 'hunger' in state:
            features.append(f"h{int(state['hunger']/10)}")
        if 'energy' in state:
            features.append(f"e{int(state['energy']/10)}")

        # Objetos cercanos (tipos únicos)
        if 'nearby_objects' in state:
            obj_types = sorted({obj['type'] for obj in state['nearby_objects']})
            features.append(f"obj{''.join([o[:2] for o in obj_types])}")

        return "_".join(features)

    def _state_similarity(self, state_key1: str, state_key2: str) -> float:
        """Calcula similitud entre dos estados"""
        if state_key1 == state_key2:
            return 1.0

        # Similitud basada en características compartidas
        features1 = set(state_key1.split('_'))
        features2 = set(state_key2.split('_'))

        intersection = features1.intersection(features2)
        union = features1.union(features2)

        return len(intersection) / len(union) if union else 0.0

    def update(self, state: Dict, reward: float):
        """Actualiza el módulo de curiosidad con nueva experiencia"""
        state_key = self._state_to_key(state)

        # Registrar visita
        self.visited_states.append(state_key)
        self.visit_counts[state_key] = self.visit_counts.get(state_key, 0) + 1

        # Calcular novedad actual
        novelty = self.calculate_novelty(state)
        self.novelty_scores[state_key] = novelty

        # Actualizar curiosidad
        if novelty > self.novelty_threshold:
            # Recompensa intrínseca por novedad
            intrinsic_reward = novelty * 0.5
            self.current_curiosity = min(1.0, self.current_curiosity + 0.1)
        else:
            intrinsic_reward = 0.0
            # Decaimiento de curiosidad
            self.current_curiosity *= self.curiosity_decay

        # Mantener historial
        self.curiosity_history.append({
            'curiosity': self.current_curiosity,
            'novelty': novelty,
            'intrinsic_reward': intrinsic_reward,
            'state_key': state_key
        })

        if len(self.curiosity_history) > 1000:
            self.curiosity_history.pop(0)

        return intrinsic_reward

    def get_exploration_bonus(self, state: Dict) -> float:
        """Calcula bonificación por exploración para este estado"""
        novelty = self.calculate_novelty(state)

        # Bonificación proporcional a novedad y curiosidad actual
        exploration_bonus = novelty * self.current_curiosity * 0.3

        return exploration_bonus

    def should_explore(self, base_exploration_rate: float = 0.3) -> bool:
        """Decide si el agente debe explorar basado en curiosidad"""
        # Tasa de exploración ajustada por curiosidad
        adjusted_rate = base_exploration_rate * (1.0 + self.current_curiosity)

        return random.random() < adjusted_rate

    def get_statistics(self) -> Dict:
        """Devuelve estadísticas del módulo de curiosidad"""
        if not self.curiosity_history:
            return {
                'current_curiosity': self.current_curiosity,
                'unique_states': len(self.visit_counts),
                'total_visits': len(self.visited_states),
                'avg_novelty': 0.0
            }

        recent_curiosities = [h['curiosity'] for h in self.curiosity_history[-100:]]
        recent_novelties = [h['novelty'] for h in self.curiosity_history[-100:]]

        return {
            'current_curiosity': self.current_curiosity,
            'avg_curiosity': np.mean(recent_curiosities),
            'avg_novelty': np.mean(recent_novelties),
            'unique_states': len(self.visit_counts),
            'total_visits': len(self.visited_states),
            'novelty_threshold': self.novelty_threshold,
            'most_visited_state': max(self.visit_counts.items(), key=lambda x: x[1])[0] if self.visit_counts else None
        }
