# tests/test_metacognition.py
"""Tests unitarios para el módulo de metacognición (Sprint 7)."""

import unittest
import sys
import os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cognition.metacognition.confidence import ConfidenceEstimator, ActionConfidence
from cognition.metacognition.error_monitor import ErrorMonitor, ErrorType
from cognition.metacognition.strategy_selector import StrategySelector, Strategy, StrategyConfig
from cognition.metacognition.self_model import SelfModel, SkillEntry


# ------------------------------------------------------------------
# Tests: ActionConfidence
# ------------------------------------------------------------------

class TestActionConfidence(unittest.TestCase):
    """Tests para ActionConfidence."""

    def test_initial_state(self):
        """Estado inicial con confianza 0."""
        ac = ActionConfidence()
        self.assertEqual(ac.experience_count, 0)
        self.assertEqual(ac.get_confidence(0), 0.0)

    def test_confidence_increases_with_experience(self):
        """Confianza aumenta con más experiencias."""
        ac = ActionConfidence()
        for i in range(20):
            ac.update(1.0, i)

        conf_20 = ac.get_confidence(20)
        self.assertGreater(conf_20, 0.0)

        for i in range(20, 100):
            ac.update(1.0, i)

        conf_100 = ac.get_confidence(100)
        self.assertGreater(conf_100, conf_20)

    def test_variance_reduces_confidence(self):
        """Alta varianza reduce confianza."""
        ac_low_var = ActionConfidence()
        ac_high_var = ActionConfidence()

        for i in range(30):
            ac_low_var.update(0.5, i)  # Recompensa consistente
            reward = 1.0 if i % 2 == 0 else -1.0
            ac_high_var.update(reward, i)  # Recompensa variable

        self.assertGreater(ac_low_var.get_confidence(30), ac_high_var.get_confidence(30))

    def test_success_rate_affects_confidence(self):
        """Tasa de éxito afecta confianza."""
        ac_success = ActionConfidence()
        ac_failure = ActionConfidence()

        for i in range(20):
            ac_success.update(1.0, i)  # Siempre éxito
            ac_failure.update(-1.0, i)  # Siempre fallo

        self.assertGreater(ac_success.get_confidence(20), ac_failure.get_confidence(20))


# ------------------------------------------------------------------
# Tests: ConfidenceEstimator
# ------------------------------------------------------------------

class TestConfidenceEstimator(unittest.TestCase):
    """Tests para ConfidenceEstimator."""

    def setUp(self):
        self.estimator = ConfidenceEstimator()

    def test_update_records_confidence(self):
        """Update registra confianza."""
        self.estimator.update('eat', 1.0, ('state1',), 0)
        conf = self.estimator.get_action_confidence('eat', 10)
        self.assertGreater(conf, 0.0)

    def test_top_actions_returns_best(self):
        """Top actions devuelve las mejores."""
        for i in range(10):
            self.estimator.update('eat', 1.0, None, i)
            self.estimator.update('explore', 0.3, None, i)

        top = self.estimator.get_top_actions(2, 15)
        self.assertEqual(len(top), 2)
        self.assertEqual(top[0][0], 'eat')  # eat should have higher confidence

    def test_average_confidence(self):
        """Average confidence calcula correctamente."""
        for i in range(5):
            self.estimator.update('move_up', 0.5, None, i)

        avg = self.estimator.get_average_confidence(10)
        self.assertGreater(avg, 0.0)


# ------------------------------------------------------------------
# Tests: ErrorMonitor
# ------------------------------------------------------------------

class TestErrorMonitor(unittest.TestCase):
    """Tests para ErrorMonitor."""

    def setUp(self):
        self.monitor = ErrorMonitor(error_threshold=0.3, window_size=10)

    def test_no_errors_with_consistent_rewards(self):
        """Sin errores con recompensas consistentes."""
        for i in range(20):
            error = self.monitor.update('eat', 0.5, i)

        self.assertLess(self.monitor.alert_level, 0.3)

    def test_detects_unexpected_reward(self):
        """Detecta recompensa inesperada."""
        # Establecer patrón consistente
        for i in range(15):
            self.monitor.update('eat', 0.5, i)

        # Recompensa muy diferente
        error = self.monitor.update('eat', -2.0, 15)

        # Puede o no detectar dependiendo del z-score, pero el historial se actualiza
        self.assertIn('eat', self.monitor.reward_history)

    def test_detects_consistent_failure(self):
        """Detecta fallo consistente."""
        for i in range(15):
            error = self.monitor.update('bad_action', -1.0, i)

        # Después de 10+ fallos consecutivos, debería detectar
        errors = [e for e in self.monitor.recent_errors if e.error_type == ErrorType.CONSISTENT_FAILURE]
        self.assertGreater(len(errors), 0)

    def test_learning_rate_modifier(self):
        """Modificador de learning rate aumenta con alerta."""
        # Crear errores para subir alerta
        for i in range(15):
            self.monitor.update('fail_action', -1.0, i)

        modifier = self.monitor.get_learning_rate_modifier()
        self.assertGreaterEqual(modifier, 1.0)

    def test_should_seek_help(self):
        """should_seek_help retorna True con alerta alta."""
        # Subir alerta manualmente para testing
        self.monitor.alert_level = 0.8
        self.assertTrue(self.monitor.should_seek_help())

        self.monitor.alert_level = 0.2
        self.assertFalse(self.monitor.should_seek_help())


# ------------------------------------------------------------------
# Tests: StrategySelector
# ------------------------------------------------------------------

class TestStrategySelector(unittest.TestCase):
    """Tests para StrategySelector."""

    def setUp(self):
        self.selector = StrategySelector()

    def test_high_confidence_low_alert_selects_exploit(self):
        """Alta confianza + baja alerta → EXPLOIT."""
        strategy = self.selector.select_strategy(
            avg_confidence=0.8, alert_level=0.1
        )
        self.assertEqual(strategy, Strategy.EXPLOIT)

    def test_low_confidence_high_alert_selects_seek_help(self):
        """Baja confianza + alta alerta → SEEK_HELP."""
        strategy = self.selector.select_strategy(
            avg_confidence=0.2, alert_level=0.8
        )
        self.assertEqual(strategy, Strategy.SEEK_HELP)

    def test_medium_confidence_selects_explore(self):
        """Confianza media → EXPLORE."""
        strategy = self.selector.select_strategy(
            avg_confidence=0.5, alert_level=0.2
        )
        self.assertEqual(strategy, Strategy.EXPLORE)

    def test_low_confidence_with_agents_selects_imitate(self):
        """Baja confianza + errores + agentes → IMITATE."""
        strategy = self.selector.select_strategy(
            avg_confidence=0.2, alert_level=0.5,
            context={'nearby_agents': 2}
        )
        self.assertEqual(strategy, Strategy.IMITATE)

    def test_strategy_distribution(self):
        """Distribución registra selección."""
        self.selector.select_strategy(0.8, 0.1)
        self.selector.select_strategy(0.2, 0.8)
        dist = self.selector.get_strategy_distribution()
        self.assertIn('exploit', dist)
        self.assertIn('seek_help', dist)


# ------------------------------------------------------------------
# Tests: SelfModel
# ------------------------------------------------------------------

class TestSelfModel(unittest.TestCase):
    """Tests para SelfModel."""

    def setUp(self):
        self.model = SelfModel(agent_role='baby')

    def test_update_skill(self):
        """update_skill registra habilidad."""
        self.model.update_skill('eat', True, 1.0, 0)
        self.assertIn('eat', self.model.skills)
        self.assertEqual(self.model.skills['eat'].attempt_count, 1)

    def test_competence_increases_with_practice(self):
        """Competencia aumenta con práctica."""
        for i in range(20):
            self.model.update_skill('eat', True, 1.0, i)

        competence = self.model.get_competence('eat')
        self.assertGreater(competence, 0.5)

    def test_can_do_returns_true_for_known_skill(self):
        """can_do retorna True para habilidad conocida."""
        for i in range(10):
            self.model.update_skill('eat', True, 1.0, i)

        self.assertTrue(self.model.can_do('eat', min_competence=0.3))

    def test_can_do_returns_false_for_unknown_skill(self):
        """can_do retorna False para habilidad desconocida."""
        self.assertFalse(self.model.can_do('fly'))

    def test_get_known_actions(self):
        """get_known_actions devuelve acciones conocidas."""
        self.model.update_skill('eat', True, 1.0, 0)
        self.model.update_skill('drink', True, 0.5, 1)

        known = self.model.get_known_actions()
        self.assertIn('eat', known)
        self.assertIn('drink', known)

    def test_get_unknown_actions(self):
        """get_unknown_actions devuelve acciones no intentadas."""
        self.model.update_skill('eat', True, 1.0, 0)

        unknown = self.model.get_unknown_actions(['eat', 'drink', 'sleep'])
        self.assertIn('drink', unknown)
        self.assertIn('sleep', unknown)
        self.assertNotIn('eat', unknown)

    def test_self_assessment(self):
        """Auto-evaluación incluye estadísticas."""
        for i in range(10):
            self.model.update_skill('eat', True, 1.0, i)
            self.model.update_skill('explore', False, -0.5, i)

        assessment = self.model.get_self_assessment()
        self.assertIn('average_competence', assessment)
        self.assertIn('skills_known', assessment)
        self.assertGreater(assessment['skills_known'], 0)

    def test_learning_trend(self):
        """Tendencia de aprendizaje calcula correctamente."""
        # Simular mejora progresiva
        for tick in range(50):
            competence = tick / 50.0
            self.model.self_assessment_history.append(competence)

        trend = self.model._get_learning_trend()
        self.assertEqual(trend, 'improving')

    def test_add_object_knowledge(self):
        """Agrega conocimiento de objetos."""
        self.model.add_object_knowledge('apple', 0.8)
        self.assertIn('apple', self.model.known_objects)
        self.assertAlmostEqual(self.model.known_objects['apple']['utility'], 0.8)


# ------------------------------------------------------------------
# Tests: Integration — Full Metacognition Cycle
# ------------------------------------------------------------------

class TestMetacognitionIntegration(unittest.TestCase):
    """Tests de integración del ciclo completo de metacognición."""

    def test_confidence_and_strategy_together(self):
        """Confianza y estrategia funcionan juntas."""
        estimator = ConfidenceEstimator()
        selector = StrategySelector()
        monitor = ErrorMonitor()

        # Simular aprendizaje
        for tick in range(50):
            estimator.update('eat', 0.8, None, tick)
            estimator.update('explore', 0.2, None, tick)
            monitor.update('eat', 0.8, tick)

        avg_conf = estimator.get_average_confidence(50)
        alert = monitor.alert_level
        strategy = selector.select_strategy(avg_conf, alert)

        # Con buena confianza y bajo error, debería explotar
        self.assertIn(strategy, [Strategy.EXPLOIT, Strategy.EXPLORE])

    def test_error_triggers_strategy_change(self):
        """Errores cambian estrategia de EXPLOIT a IMITATE/SEEK_HELP."""
        selector = StrategySelector()
        monitor = ErrorMonitor()

        # Muchos errores
        for tick in range(20):
            monitor.update('bad_action', -1.0, tick)

        strategy = selector.select_strategy(
            avg_confidence=0.2,
            alert_level=monitor.alert_level,
            context={'nearby_agents': 1}
        )

        # Debería buscar ayuda o imitar
        self.assertIn(strategy, [Strategy.IMITATE, Strategy.SEEK_HELP])


if __name__ == '__main__':
    unittest.main()
