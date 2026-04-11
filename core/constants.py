# core/constants.py
from enum import Enum

class ObjectType(Enum):
    """Tipos de objetos en el mundo"""
    APPLE = "apple"
    FIRE = "fire"
    BED = "bed"
    WATER = "water"
    TREE = "tree"
    ROCK = "rock"

class ActionType(Enum):
    """Acciones que puede realizar el agente"""
    MOVE_UP = "move_up"
    MOVE_DOWN = "move_down"
    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    EAT = "eat"
    DRINK = "drink"
    REST = "rest"
    CRY = "cry"  # Acción innata para llamar atención
    EXPLORE = "explore"

class AgentState(Enum):
    """Estados internos del agente"""
    NORMAL = "normal"
    HUNGRY = "hungry"  # Hambre > 50%
    STARVING = "starving"  # Hambre > 80%
    TIRED = "tired"  # Energía < 30%
    DEAD = "dead"  # Energía = 0%


class SocialEventType(Enum):
    """Tipos de eventos sociales para logging"""
    SOCIAL_OBSERVATION = "social_observation"
    SOCIAL_IMITATION = "social_imitation"
    SOCIAL_TEACHING = "social_teaching"
    SOCIAL_TRUST_UPDATE = "social_trust_update"
    SIGNAL_EMIT = "signal_emit"
    SIGNAL_RECEIVE = "signal_receive"