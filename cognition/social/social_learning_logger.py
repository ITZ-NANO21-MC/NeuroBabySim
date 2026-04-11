# cognition/social/social_learning_logger.py
"""SocialLearningLogger: Logger especializado para eventos de aprendizaje social."""

import time
from typing import Dict, List, Optional, Any
from core.constants import SocialEventType


class SocialLearningLogger:
    """Registra y analiza eventos de aprendizaje social.

    Eventos:
    - SOCIAL_OBSERVATION: cuando un agente observa a otro
    - SOCIAL_IMITATION: cuando un agente imita una acción observada
    - SOCIAL_TEACHING: cuando un agente enseña/demostra algo
    - SOCIAL_TRUST_UPDATE: cuando se actualiza la confianza en un modelo
    """

    def __init__(self, max_events: int = 5000):
        self.events: List[Dict] = []
        self.max_events = max_events

        # Contadores por tipo de evento
        self.event_counts = {
            SocialEventType.SOCIAL_OBSERVATION: 0,
            SocialEventType.SOCIAL_IMITATION: 0,
            SocialEventType.SOCIAL_TEACHING: 0,
            SocialEventType.SOCIAL_TRUST_UPDATE: 0,
            SocialEventType.SIGNAL_EMIT: 0,
            SocialEventType.SIGNAL_RECEIVE: 0,
        }

        # Métricas de eficiencia de imitación
        self.imitation_results: List[Dict] = []
        self.teaching_results: List[Dict] = []

    def log_event(self, event_type: SocialEventType, observer_name: str,
                  model_name: str, model_role: str, action: str,
                  reward: float = 0.0, details: Optional[Dict] = None):
        """Registra un evento de aprendizaje social.

        Args:
            event_type: Tipo de evento social
            observer_name: Nombre del agente que observa/imita
            model_name: Nombre del agente modelo
            model_role: Rol del agente modelo
            action: Acción observada/imitada
            reward: Recompensa obtenida
            details: Detalles adicionales
        """
        event = {
            'event_type': event_type.value,
            'observer_name': observer_name,
            'model_name': model_name,
            'model_role': model_role,
            'action': action,
            'reward': reward,
            'details': details or {},
            'timestamp': time.time(),
        }

        self.events.append(event)
        self.event_counts[event_type] += 1

        # Limitar historial
        if len(self.events) > self.max_events:
            self.events = self.events[-self.max_events:]

        # Registrar resultado de imitación
        if event_type == SocialEventType.SOCIAL_IMITATION:
            self.imitation_results.append({
                'action': action,
                'reward': reward,
                'model_role': model_role,
                'timestamp': event['timestamp'],
            })
            if len(self.imitation_results) > 1000:
                self.imitation_results = self.imitation_results[-1000:]

        # Registrar resultado de enseñanza
        elif event_type == SocialEventType.SOCIAL_TEACHING:
            self.teaching_results.append({
                'action': action,
                'model_name': model_name,
                'observer_name': observer_name,
                'timestamp': event['timestamp'],
            })
            if len(self.teaching_results) > 1000:
                self.teaching_results = self.teaching_results[-1000:]

    def get_imitation_efficiency(self) -> Dict[str, Any]:
        """Calcula la eficiencia del aprendizaje por imitación.

        Returns:
            Dict con métricas de eficiencia
        """
        if not self.imitation_results:
            return {
                'total_imitations': 0,
                'avg_reward': 0.0,
                'success_rate': 0.0,
                'by_role': {},
            }

        import numpy as np

        rewards = [r['reward'] for r in self.imitation_results]
        success_count = sum(1 for r in rewards if r > 0)

        # Calcular por rol de modelo
        by_role = {}
        for role in set(r['model_role'] for r in self.imitation_results):
            role_rewards = [r['reward'] for r in self.imitation_results
                            if r['model_role'] == role]
            by_role[role] = {
                'count': len(role_rewards),
                'avg_reward': np.mean(role_rewards) if role_rewards else 0.0,
                'success_rate': sum(1 for r in role_rewards if r > 0) / len(role_rewards),
            }

        return {
            'total_imitations': len(self.imitation_results),
            'avg_reward': np.mean(rewards),
            'success_rate': success_count / len(rewards),
            'by_role': by_role,
        }

    def get_learning_speed_comparison(self) -> Dict[str, Any]:
        """Compara velocidad de aprendizaje con/sin imitación.

        Returns:
            Dict con comparación de aprendizaje
        """
        import numpy as np

        imitation_rewards = [r['reward'] for r in self.imitation_results]

        # Sin datos de imitación, retornar valores por defecto
        if not imitation_rewards:
            return {
                'imitation_avg_reward': 0.0,
                'trial_and_error_avg_reward': 0.0,
                'speed_improvement_pct': 0.0,
            }

        # Dividir en primeras (trial-and-error fase) y tardías (aprendizaje consolidado)
        mid = len(imitation_rewards) // 2
        early_rewards = imitation_rewards[:max(1, mid)]
        late_rewards = imitation_rewards[mid:] if mid < len(imitation_rewards) else imitation_rewards[-1:]

        early_avg = np.mean(early_rewards) if early_rewards else 0.0
        late_avg = np.mean(late_rewards) if late_rewards else 0.0

        # Calcular mejora porcentual
        if early_avg != 0:
            speed_improvement = ((late_avg - early_avg) / abs(early_avg)) * 100
        else:
            speed_improvement = 0.0

        return {
            'imitation_avg_reward': np.mean(imitation_rewards),
            'trial_and_error_avg_reward': early_avg,
            'learned_avg_reward': late_avg,
            'speed_improvement_pct': speed_improvement,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Devuelve estadísticas completas de aprendizaje social."""
        imitation_eff = self.get_imitation_efficiency()
        learning_speed = self.get_learning_speed_comparison()

        return {
            'event_counts': {k.value: v for k, v in self.event_counts.items()},
            'total_events': len(self.events),
            'imitation_efficiency': imitation_eff,
            'learning_speed': learning_speed,
            'teaching_sessions': len(self.teaching_results),
        }

    def get_recent_events(self, n: int = 20) -> List[Dict]:
        """Devuelve los eventos más recientes."""
        return self.events[-n:] if self.events else []
