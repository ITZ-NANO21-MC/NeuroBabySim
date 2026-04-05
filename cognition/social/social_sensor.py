# cognition/social/social_sensor.py
"""SocialSensor: Detecta agentes cercanos y percibe sus acciones/estados."""

import numpy as np
from typing import Dict, List, Optional, Any


class SocialPerception:
    """Representa la percepcion social de otro agente."""

    def __init__(self, agent_id: str, role: str, position: tuple,
                 distance: float, energy: float, hunger: float,
                 state: str, last_action: Optional[str] = None,
                 emotion: Optional[Dict] = None):
        self.agent_id = agent_id
        self.role = role
        self.position = position
        self.distance = distance
        self.energy = energy
        self.hunger = hunger
        self.state = state
        self.last_action = last_action or "unknown"
        self.emotion = emotion or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            'agent_id': self.agent_id,
            'role': self.role,
            'position': self.position,
            'distance': self.distance,
            'energy': self.energy,
            'hunger': self.hunger,
            'state': self.state,
            'last_action': self.last_action,
            'emotion': self.emotion,
        }


class SocialSensor:
    """Detecta agentes dentro de un radio y genera SocialPerception."""

    def __init__(self, detection_radius: float = 200.0):
        self.detection_radius = detection_radius

    def perceive_agents(self, position: tuple,
                        other_agents: list) -> List[SocialPerception]:
        """Devuelve lista de SocialPerception para agentes cercanos.

        Args:
            position: (x, y) del agente que percibe.
            other_agents: lista de agentes (excluyendo al que percibe).
        """
        perceptions = []
        px, py = position

        for agent in other_agents:
            ax, ay = agent.x, agent.y
            distance = np.sqrt((px - ax) ** 2 + (py - ay) ** 2)

            if distance <= self.detection_radius:
                # Extraer accion real (almacenada como _last_action)
                # Fallback a _last_action_msg si _last_action no existe
                last_action = getattr(agent, '_last_action', None)
                if last_action is None:
                    last_action = getattr(agent, '_last_action_msg', 'unknown')
                emotion = {}
                if hasattr(agent, 'emotional_state'):
                    emotion = {
                        'primary': agent.emotional_state.get('primary_emotion', 'neutral'),
                        'intensity': agent.emotional_state.get('intensity', 0.0),
                    }

                perception = SocialPerception(
                    agent_id=agent.name,
                    role=getattr(agent, 'role', 'unknown'),
                    position=(ax, ay),
                    distance=distance,
                    energy=agent.energy,
                    hunger=agent.hunger,
                    state=agent.state.value if hasattr(agent.state, 'value') else str(agent.state),
                    last_action=last_action,
                    emotion=emotion,
                )
                perceptions.append(perception)

        # Ordenar por distancia (mas cercano primero)
        perceptions.sort(key=lambda p: p.distance)
        return perceptions

    def get_nearest_agent(self, perceptions: List[SocialPerception],
                          role_filter: Optional[str] = None
                          ) -> Optional[SocialPerception]:
        """Devuelve la percepcion del agente mas cercano, opcionalmente filtrado por rol."""
        filtered = perceptions
        if role_filter:
            filtered = [p for p in perceptions if p.role == role_filter]
        return filtered[0] if filtered else None

    def get_agents_by_role(self, perceptions: List[SocialPerception],
                           role: str) -> List[SocialPerception]:
        """Filtra percepciones por rol."""
        return [p for p in perceptions if p.role == role]

    def get_statistics(self) -> Dict[str, Any]:
        return {
            'detection_radius': self.detection_radius,
        }
