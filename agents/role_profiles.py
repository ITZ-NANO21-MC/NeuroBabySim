# agents/role_profiles.py
"""RoleProfile: Define parametros de comportamiento por rol de agente."""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class RoleProfile:
    """Parametros que diferencian el comportamiento de cada rol."""

    # Identidad
    role: str = "baby"
    display_color: tuple = (100, 200, 255)   # Color base en UI
    display_shape: str = "circle"             # circle, square, triangle, diamond

    # Motivacion
    curiosity_weight: float = 0.5             # Impulso exploratorio
    social_boldness: float = 0.3              # Tendencia a interactuar con otros
    teaching_propensity: float = 0.0          # Tendencia a ensenar/demostrar

    # Aprendizaje
    learning_rate: float = 0.1                # Velocidad de Q-learning
    exploration_rate: float = 0.3             # Epsilon inicial
    imitation_enabled: bool = False           # Puede aprender por imitacion
    trust_caregiver: float = 0.9              # Confianza en Caregiver
    trust_peer: float = 0.6                   # Confianza en Peer
    trust_stranger: float = 0.2               # Confianza en Stranger

    # Restricciones cognitivas (para etapas de desarrollo)
    episodic_memory_enabled: bool = True
    semantic_memory_enabled: bool = True
    working_memory_capacity: int = 7
    q_learning_enabled: bool = True

    # Parametros de accion
    speed_multiplier: float = 1.0             # Multiplicador de velocidad
    action_noise: float = 0.0                 # Ruido en ejecucion de acciones

    @classmethod
    def baby(cls) -> 'RoleProfile':
        return cls(
            role='baby',
            display_color=(100, 200, 255),
            display_shape='circle',
            curiosity_weight=0.5,
            social_boldness=0.3,
            teaching_propensity=0.0,
            learning_rate=0.1,
            exploration_rate=0.3,
            imitation_enabled=False,
            trust_caregiver=0.9,
            trust_peer=0.6,
            trust_stranger=0.2,
        )

    @classmethod
    def caregiver(cls) -> 'RoleProfile':
        return cls(
            role='caregiver',
            display_color=(100, 255, 100),
            display_shape='square',
            curiosity_weight=0.1,
            social_boldness=0.8,
            teaching_propensity=0.8,
            learning_rate=0.05,
            exploration_rate=0.1,
            imitation_enabled=False,
            trust_caregiver=0.5,
            trust_peer=0.5,
            trust_stranger=0.3,
            speed_multiplier=1.2,
        )

    @classmethod
    def peer(cls) -> 'RoleProfile':
        return cls(
            role='peer',
            display_color=(255, 200, 100),
            display_shape='triangle',
            curiosity_weight=0.4,
            social_boldness=0.6,
            teaching_propensity=0.2,
            learning_rate=0.08,
            exploration_rate=0.25,
            imitation_enabled=True,
            trust_caregiver=0.7,
            trust_peer=0.8,
            trust_stranger=0.3,
        )

    @classmethod
    def stranger(cls) -> 'RoleProfile':
        return cls(
            role='stranger',
            display_color=(200, 100, 100),
            display_shape='diamond',
            curiosity_weight=0.2,
            social_boldness=0.1,
            teaching_propensity=0.0,
            learning_rate=0.05,
            exploration_rate=0.15,
            imitation_enabled=False,
            trust_caregiver=0.3,
            trust_peer=0.3,
            trust_stranger=0.3,
            action_noise=0.1,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            'role': self.role,
            'curiosity_weight': self.curiosity_weight,
            'social_boldness': self.social_boldness,
            'teaching_propensity': self.teaching_propensity,
            'exploration_rate': self.exploration_rate,
            'imitation_enabled': self.imitation_enabled,
        }
