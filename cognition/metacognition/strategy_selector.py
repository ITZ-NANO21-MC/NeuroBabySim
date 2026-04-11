# cognition/metacognition/strategy_selector.py
"""StrategySelector: Selecciona la mejor estrategia basada en confianza y contexto.

El agente elige entre:
- EXPLOIT: Explotar conocimiento actual (alta confianza, bajo error)
- EXPLORE: Explorar nuevas acciones (baja confianza, alto error)
- IMITATE: Imitar a otro agente (confianza media, errores frecuentes)
- SEEK_HELP: Buscar ayuda del caregiver (confianza muy baja, alerta alta)
"""

import numpy as np
from typing import Dict, Optional, Any
from enum import Enum
from cognition.metacognition.confidence import ConfidenceEstimator
from cognition.metacognition.error_monitor import ErrorMonitor


class Strategy(Enum):
    """Estrategias disponibles para el agente."""
    EXPLOIT = "exploit"          # Usar conocimiento actual
    EXPLORE = "explore"          # Explorar nuevas opciones
    IMITATE = "imitate"          # Imitar a otro agente
    SEEK_HELP = "seek_help"      # Buscar ayuda explícita


class StrategyConfig:
    """Configuración de umbrales para selección de estrategia."""

    def __init__(self):
        # Umbrales de confianza
        self.high_confidence_threshold = 0.6   # >0.6 → EXPLOIT
        self.low_confidence_threshold = 0.3    # <0.3 → IMITATE/SEEK_HELP

        # Umbrales de alerta de error
        self.high_alert_threshold = 0.7        # >0.7 → SEEK_HELP
        self.medium_alert_threshold = 0.4      # >0.4 → IMITATE


class StrategySelector:
    """Selecciona estrategia basada en confianza y errores.

    Reglas de selección:
    1. Si alert_level > 0.7 → SEEK_HELP
    2. Si confidence < 0.3 y errores frecuentes → IMITATE
    3. Si confidence > 0.6 y bajo error → EXPLOIT
    4. En otros casos → EXPLORE
    """

    def __init__(self, config: Optional[StrategyConfig] = None):
        self.config = config or StrategyConfig()

        # Historial de estrategias seleccionadas
        self.strategy_history: list = []
        self.max_history = 500

        # Contadores
        self.strategy_counts = {s: 0 for s in Strategy}

    def select_strategy(self, avg_confidence: float, alert_level: float,
                        context: Optional[Dict] = None) -> Strategy:
        """Selecciona la mejor estrategia.

        Args:
            avg_confidence: Confianza promedio del agente (0-1)
            alert_level: Nivel de alerta del error monitor (0-1)
            context: Contexto adicional (nearby_agents, available_models, etc.)

        Returns:
            Strategy seleccionada
        """
        context = context or {}

        # Regla 1: Alerta muy alta → buscar ayuda
        if alert_level > self.config.high_alert_threshold:
            strategy = Strategy.SEEK_HELP

        # Regla 2: Confianza baja + errores → imitar
        elif (avg_confidence < self.config.low_confidence_threshold
              and alert_level > self.config.medium_alert_threshold):
            # Solo imitar si hay agentes disponibles
            if context.get('nearby_agents', 0) > 0:
                strategy = Strategy.IMITATE
            else:
                strategy = Strategy.EXPLORE  # Fallback si no hay quien imitar

        # Regla 3: Confianza alta + bajo error → explotar
        elif (avg_confidence > self.config.high_confidence_threshold
              and alert_level < self.config.medium_alert_threshold):
            strategy = Strategy.EXPLOIT

        # Regla 4: Default → explorar
        else:
            strategy = Strategy.EXPLORE

        # Registrar selección
        self.strategy_history.append({
            'strategy': strategy.value,
            'confidence': avg_confidence,
            'alert_level': alert_level,
            'tick': len(self.strategy_history),
        })
        if len(self.strategy_history) > self.max_history:
            self.strategy_history = self.strategy_history[-self.max_history:]

        self.strategy_counts[strategy] += 1

        return strategy

    def get_strategy_distribution(self) -> Dict[str, int]:
        """Distribución de estrategias seleccionadas."""
        return {s.value: count for s, count in self.strategy_counts.items()}

    def get_recent_strategy_trend(self, last_n: int = 50) -> Dict[str, float]:
        """Tendencia reciente de estrategias (proporciones)."""
        recent = self.strategy_history[-last_n:]
        if not recent:
            return {s.value: 0.0 for s in Strategy}

        counts = {s.value: 0 for s in Strategy}
        for entry in recent:
            counts[entry['strategy']] = counts.get(entry['strategy'], 0) + 1

        total = len(recent)
        return {s: count / total for s, count in counts.items()}

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas del selector de estrategias."""
        return {
            'total_decisions': sum(self.strategy_counts.values()),
            'strategy_distribution': self.get_strategy_distribution(),
            'recent_trend': self.get_recent_strategy_trend(50),
            'most_used_strategy': max(self.strategy_counts, key=self.strategy_counts.get).value,
        }
