# cognition/theory_of_mind/belief_attribution.py
"""BeliefAttribution: Infiere qué creen otros agentes basado en sus acciones observadas.

Si un agente se dirige repetidamente hacia un objeto/ubicación, el observador
infiere que el agente cree que ese objeto/ubicación es relevante.

Ejemplo: "Caregiver fue hacia la manzana → Caregiver cree que la manzana está ahí"
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class BeliefEntry:
    """Representa una creencia atribuida a otro agente."""
    target_id: str  # ID del agente observado
    belief_content: str  # Qué cree (objeto, ubicación, etc.)
    belief_type: str  # 'object_location', 'goal', 'state'
    confidence: float  # 0.0 a 1.0
    evidence_count: int  # Cuántas observaciones respaldan esta creencia
    last_updated_tick: int  # Cuándo se actualizó por última vez
    location: Optional[Tuple[float, float]] = None  # Ubicación asociada (si aplica)


class BeliefAttribution:
    """Atribuye creencias a otros agentes basado en observación.

    Mantiene un grafo de creencias atribuidas:
    observer → target_agent → belief_content → confidence
    """

    def __init__(self, observer_id: str = "baby"):
        self.observer_id = observer_id

        # Creencias atribuidas: {target_id: {belief_key: BeliefEntry}}
        self.attributed_beliefs: Dict[str, Dict[str, BeliefEntry]] = defaultdict(dict)

        # Historial de acciones observadas por agente
        self.observed_actions: Dict[str, List[Dict]] = defaultdict(list)
        self.max_observation_history = 100

        # Umbrales
        self.min_evidence_for_belief = 2  # Mínimas observaciones para atribuir creencia
        self.belief_decay_rate = 0.0005  # Decaimiento por tick sin nueva evidencia

    def record_observation(self, target_id: str, action: str,
                           target_location: Optional[Tuple[float, float]] = None,
                           object_type: Optional[str] = None,
                           current_tick: int = 0):
        """Registra observación de otro agente.

        Args:
            target_id: ID del agente observado
            action: Acción observada
            target_location: Ubicación hacia donde se dirige
            object_type: Tipo de objeto involucrado
            current_tick: Tick actual
        """
        observation = {
            'action': action,
            'location': target_location,
            'object_type': object_type,
            'tick': current_tick,
        }
        self.observed_actions[target_id].append(observation)
        if len(self.observed_actions[target_id]) > self.max_observation_history:
            self.observed_actions[target_id] = self.observed_actions[target_id][-self.max_observation_history:]

        # Actualizar creencias basadas en esta observación
        self._update_beliefs_from_observation(target_id, observation)

    def _update_beliefs_from_observation(self, target_id: str, observation: Dict):
        """Actualiza creencias atribuidas desde nueva observación."""
        action = observation['action']
        location = observation['location']
        obj_type = observation['object_type']
        tick = observation['tick']

        # Inferir creencia de ubicación de objeto
        if action.startswith('navigate_to_') and location:
            obj = action.replace('navigate_to_', '')
            belief_key = f'{obj}_at_{location}'
            self._add_or_update_belief(
                target_id, belief_key, 'object_location',
                confidence=0.6, location=location, tick=tick,
                evidence_boost=0.15
            )

        # Inferir creencia de meta
        if action in ('eat', 'drink', 'rest') and obj_type:
            belief_key = f'wants_{obj_type}'
            self._add_or_update_belief(
                target_id, belief_key, 'goal',
                confidence=0.5, tick=tick,
                evidence_boost=0.1
            )

    def _add_or_update_belief(self, target_id: str, belief_key: str,
                               belief_type: str, confidence: float,
                               location: Optional[Tuple] = None,
                               tick: int = 0, evidence_boost: float = 0.1):
        """Agrega o actualiza una creencia atribuida."""
        beliefs = self.attributed_beliefs[target_id]

        if belief_key in beliefs:
            entry = beliefs[belief_key]
            entry.evidence_count += 1
            entry.confidence = min(1.0, entry.confidence + evidence_boost)
            entry.last_updated_tick = tick
            if location:
                entry.location = location
        else:
            beliefs[belief_key] = BeliefEntry(
                target_id=target_id,
                belief_content=belief_key,
                belief_type=belief_type,
                confidence=confidence,
                evidence_count=1,
                last_updated_tick=tick,
                location=location,
            )

    def get_beliefs(self, target_id: str, min_confidence: float = 0.3) -> List[BeliefEntry]:
        """Obtiene creencias atribuidas a un agente con confianza suficiente."""
        beliefs = self.attributed_beliefs.get(target_id, {})
        return [
            entry for entry in beliefs.values()
            if entry.confidence >= min_confidence and entry.evidence_count >= self.min_evidence_for_belief
        ]

    def get_belief_about_object(self, target_id: str, object_type: str) -> Optional[BeliefEntry]:
        """¿Qué cree el target sobre un objeto específico?"""
        beliefs = self.get_beliefs(target_id)
        for belief in beliefs:
            if object_type in belief.belief_content:
                return belief
        return None

    def get_belief_location(self, target_id: str, object_type: str) -> Optional[Tuple[float, float]]:
        """¿Dónde cree el target que está un objeto?"""
        belief = self.get_belief_about_object(target_id, object_type)
        if belief and belief.location:
            return belief.location
        return None

    def apply_decay(self, current_tick: int):
        """Aplica decaimiento a creencias no actualizadas recientemente."""
        for target_id, beliefs in self.attributed_beliefs.items():
            for key, entry in list(beliefs.items()):
                recency = current_tick - entry.last_updated_tick
                entry.confidence -= recency * self.belief_decay_rate
                if entry.confidence < 0.05:
                    del beliefs[key]

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas de atribución de creencias."""
        total_beliefs = sum(len(beliefs) for beliefs in self.attributed_beliefs.values())
        targets_tracked = len(self.attributed_beliefs)

        belief_type_counts = defaultdict(int)
        for target_id, beliefs in self.attributed_beliefs.items():
            for entry in beliefs.values():
                belief_type_counts[entry.belief_type] += 1

        return {
            'total_attributed_beliefs': total_beliefs,
            'targets_tracked': targets_tracked,
            'belief_type_distribution': dict(belief_type_counts),
            'observations_recorded': sum(len(obs) for obs in self.observed_actions.values()),
        }
