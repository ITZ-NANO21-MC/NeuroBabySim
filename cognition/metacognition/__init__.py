# cognition/metacognition/__init__.py
"""Sistemas de metacognición para Phase 4.

Módulos:
- ConfidenceEstimator: Estima confianza en cada acción/decisión
- ErrorMonitor: Detecta discrepancias entre resultado esperado y real
- StrategySelector: Elige estrategia basada en confianza y contexto
- SelfModel: Modelo interno de las propias capacidades del agente
"""

from cognition.metacognition.confidence import ConfidenceEstimator
from cognition.metacognition.error_monitor import ErrorMonitor
from cognition.metacognition.strategy_selector import StrategySelector, Strategy
from cognition.metacognition.self_model import SelfModel
from cognition.metacognition.learning_to_learn import LearningToLearn
