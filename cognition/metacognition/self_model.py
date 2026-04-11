# cognition/metacognition/self_model.py
"""SelfModel: Modelo interno de las propias capacidades del agente.

El agente mantiene un modelo de:
- Qué acciones sabe hacer (con nivel de competencia)
- Qué objetos conoce y su utilidad
- Cuáles son sus límites (qué NO sabe hacer)
- Cómo han cambiado sus capacidades con el tiempo

Esto permite al agente responder preguntas como:
- "¿Puedo comer?" → Sí, competencia=0.8
- "¿Puedo evitar fuego?" → Parcialmente, competencia=0.4
- "¿Qué hago cuando tengo hambre?" → navigate_to_food (éxito=75%)
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from collections import defaultdict


class SkillEntry:
    """Representa una habilidad específica del agente."""

    def __init__(self, skill_name: str):
        self.skill_name = skill_name
        self.attempt_count: int = 0
        self.success_count: int = 0
        self.total_reward: float = 0.0
        self.first_seen_tick: int = 0
        self.last_used_tick: int = 0
        self.recent_performance: List[float] = []
        self.max_recent = 30

    def update(self, success: bool, reward: float, current_tick: int):
        self.attempt_count += 1
        if success:
            self.success_count += 1
        self.total_reward += reward
        self.last_used_tick = current_tick

        self.recent_performance.append(reward)
        if len(self.recent_performance) > self.max_recent:
            self.recent_performance = self.recent_performance[-self.max_recent:]

    @property
    def competence(self) -> float:
        """Nivel de competencia (0.0 a 1.0)."""
        if self.attempt_count == 0:
            return 0.0
        # Combinar tasa de éxito con rendimiento reciente
        success_rate = self.success_count / self.attempt_count
        recent_avg = np.mean(self.recent_performance) if self.recent_performance else 0.0
        # Normalizar recent_avg de [-1,1] a [0,1]
        recent_normalized = (recent_avg + 1) / 2
        return 0.6 * success_rate + 0.4 * recent_normalized

    @property
    def confidence(self) -> float:
        """Confianza basada en cantidad de experiencia."""
        if self.attempt_count == 0:
            return 0.0
        return min(1.0, np.log(self.attempt_count + 1) / np.log(50))

    def to_dict(self) -> Dict[str, Any]:
        return {
            'skill': self.skill_name,
            'competence': self.competence,
            'confidence': self.confidence,
            'attempts': self.attempt_count,
            'success_rate': self.success_count / max(1, self.attempt_count),
            'avg_reward': self.total_reward / max(1, self.attempt_count),
        }


class SelfModel:
    """Modelo interno de las capacidades del agente.

    Permite al agente conocer sus propias habilidades y limitaciones.
    """

    def __init__(self, agent_role: str = "baby"):
        self.agent_role = agent_role

        # Habilidades por acción
        self.skills: Dict[str, SkillEntry] = {}

        # Conocimiento de objetos
        self.known_objects: Dict[str, Dict] = {}

        # Auto-evaluación periódica
        self.self_assessment_history: List[float] = []

        # Tick de inicio
        self.creation_tick: int = 0

    def update_skill(self, action: str, success: bool, reward: float,
                     current_tick: int = 0):
        """Actualiza modelo de una habilidad."""
        if action not in self.skills:
            self.skills[action] = SkillEntry(action)
            self.skills[action].first_seen_tick = current_tick

        self.skills[action].update(success, reward, current_tick)

    def add_object_knowledge(self, object_type: str, utility: float,
                              experience_count: int = 1):
        """Agrega conocimiento sobre un objeto."""
        self.known_objects[object_type] = {
            'utility': utility,       # Cuán útil es este objeto (-1 a 1)
            'experience_count': experience_count,
        }

    def update_object_knowledge(self, object_type: str, reward: float,
                                 current_tick: int = 0):
        """Actualiza conocimiento de un objeto basado en experiencia."""
        if object_type not in self.known_objects:
            self.known_objects[object_type] = {
                'utility': reward,
                'experience_count': 1,
            }
        else:
            obj = self.known_objects[object_type]
            # Promedio móvil de utilidad
            n = obj['experience_count']
            obj['utility'] = (obj['utility'] * n + reward) / (n + 1)
            obj['experience_count'] += 1

    def can_do(self, action: str, min_competence: float = 0.3) -> bool:
        """¿Puede el agente realizar esta acción con competencia suficiente?"""
        if action not in self.skills:
            return False
        return self.skills[action].competence >= min_competence

    def get_competence(self, action: str) -> float:
        """Obtiene nivel de competencia para una acción."""
        if action not in self.skills:
            return 0.0
        return self.skills[action].competence

    def get_best_action_for_need(self, need: str) -> Optional[str]:
        """Obtiene la mejor acción disponible para satisfacer una necesidad.

        Args:
            need: Tipo de necesidad ('hunger', 'thirst', 'fatigue', 'danger')

        Returns:
            Nombre de la acción con mejor competencia, o None
        """
        need_action_map = {
            'hunger': ['eat', 'navigate_to_food'],
            'thirst': ['drink', 'navigate_to_water'],
            'fatigue': ['rest', 'navigate_to_bed'],
            'danger': ['navigate_away_danger', 'move_up', 'move_down', 'move_left', 'move_right'],
        }

        candidate_actions = need_action_map.get(need, [])
        best_action = None
        best_competence = 0.0

        for action in candidate_actions:
            if action in self.skills:
                comp = self.skills[action].competence
                if comp > best_competence:
                    best_competence = comp
                    best_action = action

        return best_action

    def get_known_actions(self, min_competence: float = 0.0) -> List[str]:
        """Lista de acciones conocidas (con al menos un intento)."""
        return [
            action for action, skill in self.skills.items()
            if skill.attempt_count > 0 and skill.competence >= min_competence
        ]

    def get_unknown_actions(self, all_possible_actions: List[str]) -> List[str]:
        """Acciones que el agente aún no ha intentado."""
        return [
            action for action in all_possible_actions
            if action not in self.skills or self.skills[action].attempt_count == 0
        ]

    def get_self_assessment(self, current_tick: int = 0) -> Dict[str, Any]:
        """Auto-evaluación completa del agente."""
        skill_ratings = {
            action: skill.competence
            for action, skill in self.skills.items()
            if skill.attempt_count > 0
        }

        if not skill_ratings:
            avg_competence = 0.0
        else:
            avg_competence = np.mean(list(skill_ratings.values()))

        # Guardar en historial
        self.self_assessment_history.append(avg_competence)
        if len(self.self_assessment_history) > 100:
            self.self_assessment_history = self.self_assessment_history[-100:]

        return {
            'average_competence': avg_competence,
            'skills_known': len(skill_ratings),
            'skill_ratings': skill_ratings,
            'objects_known': len(self.known_objects),
            'strongest_skills': sorted(skill_ratings.items(), key=lambda x: -x[1])[:3],
            'weakest_skills': sorted(skill_ratings.items(), key=lambda x: x[1])[:3],
            'learning_trend': self._get_learning_trend(),
        }

    def _get_learning_trend(self) -> str:
        """Tendencia de aprendizaje (improving, stable, declining)."""
        if len(self.self_assessment_history) < 10:
            return 'insufficient_data'

        recent = np.mean(self.self_assessment_history[-10:])
        older = np.mean(self.self_assessment_history[-30:-10]) if len(self.self_assessment_history) >= 30 else recent

        if recent > older + 0.05:
            return 'improving'
        elif recent < older - 0.05:
            return 'declining'
        return 'stable'

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas del modelo propio."""
        return {
            'agent_role': self.agent_role,
            'self_assessment': self.get_self_assessment(),
            'total_skills_tracked': len(self.skills),
            'total_objects_known': len(self.known_objects),
        }
