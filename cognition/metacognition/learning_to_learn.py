# cognition/metacognition/learning_to_learn.py
"""LearningToLearn: Optimiza los parámetros de aprendizaje del agente.

Ajusta la tasa de aprendizaje (alpha), tasa de exploración (epsilon) y otros
parámetros de consolidación de memoria basándose en el rendimiento metacognitivo 
(confianza, tasa de error, y recompensas recientes).
"""

from typing import Dict, Optional, Any

class LearningToLearn:
    """Optimiza metaparámetros de aprendizaje (alpha, epsilon) dinámicamente."""

    def __init__(self, q_learning_system, error_monitor, confidence_estimator):
        self.q_learning = q_learning_system
        self.error_monitor = error_monitor
        self.confidence_estimator = confidence_estimator
        
        # Parámetros base
        self.base_learning_rate = getattr(self.q_learning, 'learning_rate', 0.1)
        self.base_exploration_rate = getattr(self.q_learning, 'initial_exploration_rate', 0.3)
        self.min_exploration_rate = getattr(self.q_learning, 'min_exploration_rate', 0.1)
        
        # Historial de ajustes
        self.adaptation_history = []

    def update(self, current_tick: int, agent_age: int):
        """Evalúa y ajusta los parámetros de aprendizaje.
        
        Llamado periódicamente (ej. cada 100 ticks).
        """
        # 1. Obtener métricas de rendimiento actuales
        error_rate = self.error_monitor.alert_level
        avg_confidence = self.confidence_estimator.get_average_confidence(agent_age)
        
        # 2. Obtener estadísticas de Q-learning recientes si están disponibles
        q_stats = self.q_learning.get_statistics()
        success_rate = q_stats.get('success_rate', 0.0)
        
        # 3. Calcular nuevos parámetros
        new_learning_rate = self.base_learning_rate
        new_exploration_rate = self.q_learning.exploration_rate
        
        # Ajuste por tasa de error (errores altos -> aprender más rápido de nuevos datos, explorar más)
        if error_rate > 0.4:
            new_learning_rate = min(0.5, self.base_learning_rate * 1.5)
            # Aumentar exploración (añadir "ruido" para salir de mínimos locales)
            new_exploration_rate = min(0.8, new_exploration_rate + 0.1)
        
        # Ajuste por confianza (confianza alta + éxito alto -> explotar y asentar aprendizaje)
        if avg_confidence > 0.7 and success_rate > 0.5:
            new_learning_rate = max(0.01, self.base_learning_rate * 0.5)
            new_exploration_rate = max(self.min_exploration_rate, new_exploration_rate * 0.8)
            
        # Si la confianza es muy baja pero no hay errores explícitos (estancamiento)
        if avg_confidence < 0.2 and error_rate < 0.2:
            new_exploration_rate = min(0.6, new_exploration_rate + 0.05)

        # Aplicar cambios
        self.q_learning.learning_rate = new_learning_rate
        self.q_learning.exploration_rate = new_exploration_rate
        
        # Registrar adaptación
        self.adaptation_history.append({
            'tick': current_tick,
            'error_rate': error_rate,
            'confidence': avg_confidence,
            'success_rate': success_rate,
            'new_learning_rate': new_learning_rate,
            'new_exploration_rate': new_exploration_rate
        })
        
        # Mantener historial corto
        if len(self.adaptation_history) > 100:
            self.adaptation_history.pop(0)

    def get_statistics(self) -> Dict[str, Any]:
        """Devuelve estadísticas de los metaparámetros."""
        return {
            'current_learning_rate': getattr(self.q_learning, 'learning_rate', self.base_learning_rate),
            'current_exploration_rate': getattr(self.q_learning, 'exploration_rate', self.base_exploration_rate),
            'adaptations_made': len(self.adaptation_history)
        }
