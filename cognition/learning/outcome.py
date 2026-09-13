# cognition/learning/outcome.py
"""
Contrato de resultado de una acción (Cerebro V4, Tarea 1.4).

Transporta las señales que el ciclo `1-1` consume para disipar energía y
actualizar el Potencial: recompensa, estado siguiente y métricas de sorpresa.
"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class Outcome:
    """Resultado de una acción ejecutada por el agente cíclico.

    Attributes:
        reward: Recompensa del entorno (externo o derivado de homeostasis).
        next_state: Tupla del estado tras la acción (puede ser None).
        surprise: Grado de sorpresa; apaga la curiosidad post-acción.
        prediction_error: Error de predicción; modula la tasa de aprendizaje.
        novelty: Novedad del resultado observado (recompensa intrínseca).
    """

    reward: float = 0.0
    next_state: Optional[Tuple] = None
    surprise: float = 0.0
    prediction_error: float = 0.0
    novelty: float = 0.0
