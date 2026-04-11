# cognition/social/__init__.py
"""Sistemas sociales para Phase 3: interacción multi-agente."""

from cognition.social.social_sensor import SocialSensor, SocialPerception
from cognition.social.imitation_learner import ImitationLearner
from cognition.social.social_learning_logger import SocialLearningLogger
from cognition.social.emotional_engine import (
    EmotionalStateMachine,
    EmotionalState,
    EmotionType,
    EmotionalExpressionSystem,
    EmotionalContagion,
)
from cognition.social.developmental_stages import (
    DevelopmentalStageTracker,
    DevelopmentalStage,
    StageConfig,
    StageTransition,
)
from cognition.social.communication import (
    CommunicationSystem,
    CommunicationSignal,
    SignalType,
    SignalEmitter,
    SignalReceiver,
    SIGNAL_CONFIGS,
)
