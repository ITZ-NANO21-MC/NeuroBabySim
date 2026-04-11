# cognition/theory_of_mind/false_belief.py
"""FalseBeliefDetector: Detecta cuando un agente tiene una creencia falsa.

Test Sally-Anne simplificado:
1. Sally pone objeto en ubicación A (ambos ven)
2. Sally se va
3. Anne mueve objeto a ubicación B (solo Anne ve)
4. Sally regresa → ¿dónde buscará Sally el objeto?
   - Respuesta correcta: en A (su última ubicación conocida)
   - Si el agente responde B → no tiene teoría de la mente

Este detector identifica discrepancias entre lo que un agente cree
y la realidad actual.
"""

from typing import Dict, Optional, Tuple, Any
from cognition.theory_of_mind.knowledge_tracker import KnowledgeTracker


class FalseBeliefDetector:
    """Detecta creencias falsas en otros agentes."""

    def __init__(self, knowledge_tracker: KnowledgeTracker):
        self.knowledge_tracker = knowledge_tracker

    def check_false_belief(self, agent_id: str, fact: str,
                            actual_location: Tuple[float, float]) -> Optional[Dict]:
        """Verifica si un agente tiene una creencia falsa sobre un objeto.

        Args:
            agent_id: Agente a verificar
            fact: Objeto/hecho a verificar
            actual_location: Ubicación real actual

        Returns:
            Dict con información de la creencia falsa, o None si no hay
        """
        believed_location = self.knowledge_tracker.get_known_location(agent_id, fact)

        if believed_location is None:
            # Agente no sabe nada sobre este objeto
            return None

        if believed_location != actual_location:
            # ¡Creencia falsa detectada!
            return {
                'agent': agent_id,
                'fact': fact,
                'believed_location': believed_location,
                'actual_location': actual_location,
                'has_false_belief': True,
            }

        return None

    def predict_agent_search_location(self, agent_id: str, fact: str) -> Optional[Tuple[float, float]]:
        """Predice dónde buscará un agente un objeto.

        Basado en su conocimiento (no en la realidad).
        """
        return self.knowledge_tracker.get_known_location(agent_id, fact)

    def get_false_beliefs_summary(self, facts_with_locations: Dict[str, Tuple[float, float]],
                                    agent_id: str) -> Dict[str, Dict]:
        """Resumen de creencias falsas de un agente sobre múltiples objetos."""
        false_beliefs = {}
        for fact, actual_loc in facts_with_locations.items():
            result = self.check_false_belief(agent_id, fact, actual_loc)
            if result and result['has_false_belief']:
                false_beliefs[fact] = result
        return false_beliefs
