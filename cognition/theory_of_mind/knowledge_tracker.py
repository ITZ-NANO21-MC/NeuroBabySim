# cognition/theory_of_mind/knowledge_tracker.py
"""KnowledgeTracker: Rastrea qué saben otros agentes basado en lo que han experimentado.

Si el agente vio/experimentó algo, sabe sobre ello.
Si no lo vio, no sabe sobre ello.
Fundamental para el test de falsa creencia (Sally-Anne).
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Set
from collections import defaultdict


class KnowledgeTracker:
    """Rastrea conocimiento atribuido a otros agentes."""

    def __init__(self, observer_id: str = "baby"):
        self.observer_id = observer_id
        # {agent_id: set of known facts}
        self.agent_knowledge: Dict[str, Set[str]] = defaultdict(set)
        # {agent_id: set of locations they've seen objects}
        self.agent_sightings: Dict[str, Dict[str, Tuple[float, float]]] = defaultdict(dict)
        # Historial de quién vio qué
        self.knowledge_log: List[Dict] = []

    def record_seen(self, agent_id: str, fact: str,
                     location: Optional[Tuple[float, float]] = None,
                     current_tick: int = 0):
        """Registra que un agente vio/experimentó algo."""
        self.agent_knowledge[agent_id].add(fact)
        if location:
            self.agent_sightings[agent_id][fact] = location
        self.knowledge_log.append({
            'agent': agent_id,
            'fact': fact,
            'location': location,
            'tick': current_tick,
        })

    def record_did_not_see(self, agent_id: str, fact: str,
                             current_tick: int = 0):
        """Registra explícitamente que un agente NO vio algo."""
        # No agregamos al conocimiento — la ausencia es la respuesta
        self.knowledge_log.append({
            'agent': agent_id,
            'fact': fact,
            'seen': False,
            'tick': current_tick,
        })

    def knows(self, agent_id: str, fact: str) -> bool:
        """¿Sabe el agente sobre este hecho?"""
        return fact in self.agent_knowledge.get(agent_id, set())

    def get_known_location(self, agent_id: str, fact: str) -> Optional[Tuple[float, float]]:
        """¿Dónde cree el agente que está el objeto?"""
        return self.agent_sightings.get(agent_id, {}).get(fact)

    def update_knowledge(self, agent_id: str, fact: str,
                          new_location: Tuple[float, float],
                          observers: List[str],
                          current_tick: int = 0):
        """Actualiza conocimiento cuando un objeto se mueve.

        Solo los observadores saben la nueva ubicación.

        Args:
            agent_id: Agente que mueve el objeto
            fact: Qué objeto se movió
            new_location: Nueva ubicación
            observers: Agentes que presenciaron el movimiento
            current_tick: Tick actual
        """
        # El que mueve el objeto sabe la nueva ubicación
        self.record_seen(agent_id, fact, new_location, current_tick)

        # Los observadores también saben
        for obs in observers:
            if obs != agent_id:
                self.record_seen(obs, fact, new_location, current_tick)

    def get_knowledge_summary(self, agent_id: str) -> Dict[str, Any]:
        """Resumen de lo que sabe un agente."""
        known = self.agent_knowledge.get(agent_id, set())
        return {
            'agent': agent_id,
            'known_facts': list(known),
            'known_locations': dict(self.agent_sightings.get(agent_id, {})),
            'total_facts_known': len(known),
        }

    def get_statistics(self) -> Dict[str, Any]:
        return {
            'agents_tracked': len(self.agent_knowledge),
            'total_facts_tracked': sum(len(k) for k in self.agent_knowledge.values()),
        }
