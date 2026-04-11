# cognition/metacognition/error_monitor.py
"""ErrorMonitor: Detecta discrepancias entre resultados esperados y reales.

Cuando el agente experimenta un resultado significativamente diferente al esperado
(recompensa muy distinta al promedio histórico), el monitor de errores dispara
comportamientos de corrección:
- Aumentar learning rate temporalmente
- Incrementar exploración
- Revisar memorias relevantes
- Considerar pedir ayuda/imitar
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from collections import defaultdict
from enum import Enum


class ErrorType(Enum):
    """Tipos de errores detectados."""
    UNEXPECTED_REWARD = "unexpected_reward"      # Recompensa muy distinta a la esperada
    CONSISTENT_FAILURE = "consistent_failure"     # Acción falla consistentemente
    SUDDEN_PERFORMANCE_DROP = "sudden_drop"       # Caída repentina en rendimiento
    PREDICTION_MISMATCH = "prediction_mismatch"   # Estado final diferente al esperado


class ErrorEvent:
    """Representa un evento de error detectado."""

    def __init__(self, error_type: ErrorType, action: str, expected: float,
                 actual: float, severity: float, tick: int):
        self.error_type = error_type
        self.action = action
        self.expected = expected
        self.actual = actual
        self.severity = severity  # 0.0 a 1.0
        self.tick = tick

    def to_dict(self) -> Dict[str, Any]:
        return {
            'error_type': self.error_type.value,
            'action': self.action,
            'expected': self.expected,
            'actual': self.actual,
            'severity': self.severity,
            'tick': self.tick,
        }


class ErrorMonitor:
    """Monitorea errores y discrepancias en el aprendizaje del agente.

    Detecta cuando los resultados de las acciones difieren significativamente
    de las expectativas, y dispara respuestas adaptativas.
    """

    def __init__(self, error_threshold: float = 0.3,
                 window_size: int = 20):
        """
        Args:
            error_threshold: Umbral de discrepancia para considerar error (0-1)
            window_size: Ventana de recompensas recientes para comparar
        """
        self.error_threshold = error_threshold
        self.window_size = window_size

        # Historial de recompensas por acción
        self.reward_history: Dict[str, List[float]] = defaultdict(list)

        # Errores detectados
        self.recent_errors: List[ErrorEvent] = []
        self.max_error_history = 100

        # Métricas de rendimiento móvil
        self.performance_history: List[float] = []
        self.performance_window = 50

        # Contador de errores recientes
        self.error_count_last_100 = 0
        self.error_tracking_window = 100
        self._tick_counter = 0

        # Estado de alerta
        self.alert_level = 0.0  # 0.0 (calma) a 1.0 (crisis)

    def update(self, action: str, reward: float, current_tick: int) -> Optional[ErrorEvent]:
        """Actualiza monitor con nueva recompensa. Detecta errores si hay discrepancia.

        Args:
            action: Acción ejecutada
            reward: Recompensa recibida
            current_tick: Tick actual

        Returns:
            ErrorEvent si se detectó error, None en caso contrario
        """
        self._tick_counter = current_tick

        # Actualizar historial
        self.reward_history[action].append(reward)
        if len(self.reward_history[action]) > self.window_size:
            self.reward_history[action] = self.reward_history[action][-self.window_size:]

        # Actualizar rendimiento móvil
        self.performance_history.append(reward)
        if len(self.performance_history) > self.performance_window:
            self.performance_history = self.performance_history[-self.performance_window:]

        # Detectar errores
        error = self._detect_errors(action, reward, current_tick)

        if error:
            self.recent_errors.append(error)
            if len(self.recent_errors) > self.max_error_history:
                self.recent_errors = self.recent_errors[-self.max_error_history:]
            self.error_count_last_100 += 1

            # Actualizar nivel de alerta
            self._update_alert_level(current_tick)

        return error

    def _detect_errors(self, action: str, reward: float,
                       current_tick: int) -> Optional[ErrorEvent]:
        """Detecta tipos de errores."""
        history = self.reward_history[action]

        # 1. Unexpected reward: recompensa muy distinta al promedio histórico
        if len(history) >= 5:
            mean_reward = np.mean(history[:-1])  # Excluir la actual
            std_reward = np.std(history[:-1]) if len(history) > 5 else 1.0

            if std_reward > 0.01:  # Evitar división por cero
                z_score = abs(reward - mean_reward) / std_reward
                if z_score > 2.5:  # Más de 2.5 desviaciones estándar
                    severity = min(1.0, z_score / 5.0)
                    if severity > self.error_threshold:
                        return ErrorEvent(
                            error_type=ErrorType.UNEXPECTED_REWARD,
                            action=action,
                            expected=mean_reward,
                            actual=reward,
                            severity=severity,
                            tick=current_tick
                        )

        # 2. Consistent failure: acción falla consistentemente
        if len(history) >= 10:
            recent = history[-10:]
            failure_rate = sum(1 for r in recent if r < 0) / len(recent)
            if failure_rate > 0.8:
                return ErrorEvent(
                    error_type=ErrorType.CONSISTENT_FAILURE,
                    action=action,
                    expected=0.0,
                    actual=np.mean(recent),
                    severity=failure_rate,
                    tick=current_tick
                )

        # 3. Sudden performance drop
        if len(self.performance_history) >= 20:
            old_perf = np.mean(self.performance_history[:10])
            new_perf = np.mean(self.performance_history[-10:])
            if old_perf > 0.2 and new_perf < old_perf * 0.3:
                severity = 1.0 - (new_perf / max(0.01, old_perf))
                return ErrorEvent(
                    error_type=ErrorType.SUDDEN_PERFORMANCE_DROP,
                    action=action,
                    expected=old_perf,
                    actual=new_perf,
                    severity=severity,
                    tick=current_tick
                )

        return None

    def _update_alert_level(self, current_tick: int):
        """Actualiza nivel de alerta basado en errores recientes."""
        # Decaimiento natural del alerta
        self.alert_level *= 0.98

        # Incrementar por errores recientes
        recent_errors = [e for e in self.recent_errors
                        if current_tick - e.tick < 100]

        if recent_errors:
            max_severity = max(e.severity for e in recent_errors)
            error_frequency = len(recent_errors) / 100.0
            self.alert_level = min(1.0, max_severity * 0.6 + error_frequency * 0.4)

        # Decrementar contador de errores
        if self._tick_counter % 10 == 0:
            self.error_count_last_100 = max(0, self.error_count_last_100 - 1)

    def get_learning_rate_modifier(self) -> float:
        """Modifica learning rate basado en errores detectados.

        Returns:
            Multiplicador para learning rate:
            - Muchos errores → aumentar (aprender más rápido de nuevos datos)
            - Pocos errores → normal
        """
        if self.alert_level > 0.7:
            return 2.0  # Duplicar learning rate en crisis
        elif self.alert_level > 0.4:
            return 1.5
        elif self.alert_level > 0.2:
            return 1.2
        return 1.0

    def get_exploration_boost(self) -> float:
        """Boost adicional para exploración cuando hay errores.

        Returns:
            Valor a sumar a exploration rate (0.0 a 0.2)
        """
        return min(0.2, self.alert_level * 0.25)

    def should_seek_help(self) -> bool:
        """Determina si el agente debería buscar ayuda (imitar/pedir ayuda).

        Returns:
            True si el nivel de alerta sugiere buscar ayuda externa
        """
        return self.alert_level > 0.6

    def get_recent_error_summary(self, last_n: int = 10) -> List[Dict]:
        """Resumen de errores recientes."""
        return [e.to_dict() for e in self.recent_errors[-last_n:]]

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas del monitor de errores."""
        error_type_counts = defaultdict(int)
        for error in self.recent_errors:
            error_type_counts[error.error_type.value] += 1

        return {
            'total_errors_detected': len(self.recent_errors),
            'errors_last_100_ticks': self.error_count_last_100,
            'alert_level': self.alert_level,
            'error_type_distribution': dict(error_type_counts),
            'learning_rate_modifier': self.get_learning_rate_modifier(),
            'exploration_boost': self.get_exploration_boost(),
            'should_seek_help': self.should_seek_help(),
            'recent_errors': self.get_recent_error_summary(5),
        }
