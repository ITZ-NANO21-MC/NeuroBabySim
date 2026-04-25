# cognition/theory_of_mind/desire_attribution.py
"""DesireAttribution: Infiere qué desean otros agentes basado en patrones de comportamiento.

Si un agente consistentemente busca/interactúa con cierto tipo de objeto,
se infiere que tiene un deseo por ese objeto.

Ejemplo: "Caregiver siempre va hacia comida → Caregiver desea comida"
"""

import numpy as np
from typing import Dict, List, Optional, Any
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class DesireEntry:
    """Representa un deseo atribuido a otro agente."""
    target_id: str
    desire_object: str  # Qué objeto desea
    strength: float  # 0.0 a 1.0
    observation_count: int  # Cuántas veces se ha observado
    last_observed_tick: int


class DesireAttribution:
    """Atribuye deseos a otros agentes basado en patrones de comportamiento."""

    def __init__(self, observer_id: str = "baby"):
        self.observer_id = observer_id
        self.desires: Dict[str, Dict[str, DesireEntry]] = defaultdict(dict)
        self.decay_rate = 0.0001

    def record_action_pattern(self, target_id: str, action: str,
                               object_type: Optional[str] = None,
                               reward_received: Optional[float] = None,
                               current_tick: int = 0):
        """Registra patrón de acción para inferir deseos.

        Si el agente recibe recompensa positiva de cierta acción/objeto,
        inferimos que desea ese objeto.
        """
        if reward_received is not None and reward_received > 0 and object_type:
            desire_key = object_type
            desires = self.desires[target_id]

            if desire_key in desires:
                entry = desires[desire_key]
                entry.observation_count += 1
                entry.strength = min(1.0, entry.strength + 0.1)
                entry.last_observed_tick = current_tick
            else:
                desires[desire_key] = DesireEntry(
                    target_id=target_id,
                    desire_object=desire_key,
                    strength=0.3,
                    observation_count=1,
                    last_observed_tick=current_tick,
                )

    def get_desires(self, target_id: str, min_strength: float = 0.2) -> List[DesireEntry]:
        """Obtiene deseos atribuidos a un agente."""
        desires = self.desires.get(target_id, {})
        return [
            entry for entry in desires.values()
            if entry.strength >= min_strength
        ]

    def get_primary_desire(self, target_id: str) -> Optional[DesireEntry]:
        """Obtiene el deseo más fuerte de un agente."""
        desires = self.get_desires(target_id)
        if not desires:
            return None
        return max(desires, key=lambda d: d.strength)

    def apply_decay(self, current_tick: int):
        """Decaimiento de deseos no observados recientemente."""
        for target_id, desires in self.desires.items():
            for key, entry in list(desires.items()):
                recency = current_tick - entry.last_observed_tick
                entry.strength -= recency * self.decay_rate
                if entry.strength < 0.05:
                    del desires[key]

    def get_statistics(self) -> Dict[str, Any]:
        total_desires = sum(len(d) for d in self.desires.values())
        return {
            'total_attributed_desires': total_desires,
            'targets_tracked': len(self.desires),
        }
