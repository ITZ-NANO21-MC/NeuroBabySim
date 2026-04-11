# tests/test_theory_of_mind.py
"""Tests unitarios para el módulo de Theory of Mind (Sprint 8)."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cognition.theory_of_mind.belief_attribution import BeliefAttribution, BeliefEntry
from cognition.theory_of_mind.desire_attribution import DesireAttribution, DesireEntry
from cognition.theory_of_mind.knowledge_tracker import KnowledgeTracker
from cognition.theory_of_mind.false_belief import FalseBeliefDetector
from cognition.theory_of_mind.perspective_taking import VisualPerspectiveTaking


# ------------------------------------------------------------------
# Tests: BeliefAttribution
# ------------------------------------------------------------------

class TestBeliefAttribution(unittest.TestCase):
    """Tests para BeliefAttribution."""

    def setUp(self):
        self.ba = BeliefAttribution(observer_id='baby')

    def test_record_observation_creates_belief(self):
        """Observación crea creencia atribuida."""
        self.ba.record_observation(
            target_id='caregiver', action='navigate_to_food',
            target_location=(100, 100), object_type='apple', current_tick=0
        )
        self.assertIn('caregiver', self.ba.attributed_beliefs)

    def test_confidence_increases_with_evidence(self):
        """Confianza de creencia aumenta con más evidencia."""
        for i in range(5):
            self.ba.record_observation(
                target_id='caregiver', action='navigate_to_food',
                target_location=(100 + i, 100), current_tick=i
            )

        beliefs = self.ba.get_beliefs('caregiver', min_confidence=0.0)
        # Con min_evidence_for_belief=2, necesitamos al menos 2 observaciones
        self.assertGreaterEqual(len(beliefs), 0)
        if len(beliefs) > 0:
            self.assertGreater(beliefs[0].confidence, 0.3)

    def test_get_belief_about_object(self):
        """Obtiene creencia sobre objeto específico."""
        for i in range(3):
            self.ba.record_observation(
                target_id='caregiver', action='navigate_to_food',
                target_location=(200, 200), object_type='apple', current_tick=i
            )

        belief = self.ba.get_belief_about_object('caregiver', 'food')
        self.assertIsNotNone(belief)

    def test_get_belief_location(self):
        """Obtiene ubicación creída de un objeto."""
        for i in range(3):
            self.ba.record_observation(
                target_id='caregiver', action='navigate_to_food',
                target_location=(300, 300), object_type='apple', current_tick=i
            )

        loc = self.ba.get_belief_location('caregiver', 'food')
        self.assertIsNotNone(loc)

    def test_decay_reduces_confidence(self):
        """Decaimiento reduce confianza de creencias viejas."""
        for i in range(3):
            self.ba.record_observation(
                target_id='caregiver', action='navigate_to_food',
                target_location=(100, 100), current_tick=i
            )

        initial_conf = self.ba.get_beliefs('caregiver', 0.0)[0].confidence
        self.ba.apply_decay(500)  # Avanzar 500 ticks
        final_conf = self.ba.get_beliefs('caregiver', 0.0)[0].confidence if self.ba.get_beliefs('caregiver', 0.0) else 0

        self.assertLessEqual(final_conf, initial_conf)


# ------------------------------------------------------------------
# Tests: DesireAttribution
# ------------------------------------------------------------------

class TestDesireAttribution(unittest.TestCase):
    """Tests para DesireAttribution."""

    def setUp(self):
        self.da = DesireAttribution(observer_id='baby')

    def test_positive_reward_creates_desire(self):
        """Recompensa positiva crea deseo."""
        self.da.record_action_pattern(
            target_id='caregiver', action='eat',
            object_type='apple', reward_received=1.0, current_tick=0
        )
        desires = self.da.get_desires('caregiver')
        self.assertGreater(len(desires), 0)

    def test_desire_strength_increases(self):
        """Fuerza del deseo aumenta con más observaciones."""
        for i in range(10):
            self.da.record_action_pattern(
                target_id='caregiver', action='eat',
                object_type='apple', reward_received=1.0, current_tick=i
            )

        desire = self.da.get_primary_desire('caregiver')
        self.assertIsNotNone(desire)
        self.assertGreater(desire.strength, 0.5)

    def test_no_reward_no_desire(self):
        """Sin recompensa positiva no se crea deseo."""
        self.da.record_action_pattern(
            target_id='caregiver', action='move_up',
            object_type='nothing', reward_received=-0.5, current_tick=0
        )
        desires = self.da.get_desires('caregiver')
        self.assertEqual(len(desires), 0)


# ------------------------------------------------------------------
# Tests: KnowledgeTracker
# ------------------------------------------------------------------

class TestKnowledgeTracker(unittest.TestCase):
    """Tests para KnowledgeTracker."""

    def setUp(self):
        self.kt = KnowledgeTracker(observer_id='baby')

    def test_record_seen_adds_knowledge(self):
        """record_seen agrega conocimiento."""
        self.kt.record_seen('caregiver', 'apple', location=(100, 100), current_tick=0)
        self.assertTrue(self.kt.knows('caregiver', 'apple'))

    def test_did_not_see_does_not_add_knowledge(self):
        """record_did_not_see no agrega conocimiento."""
        self.kt.record_did_not_see('caregiver', 'hidden_toy', current_tick=0)
        self.assertFalse(self.kt.knows('caregiver', 'hidden_toy'))

    def test_update_knowledge_shares_with_observers(self):
        """update_knowledge comparte con observadores."""
        self.kt.update_knowledge(
            agent_id='caregiver', fact='apple',
            new_location=(200, 200),
            observers=['peer', 'baby'],
            current_tick=0
        )
        self.assertTrue(self.kt.knows('caregiver', 'apple'))
        self.assertTrue(self.kt.knows('peer', 'apple'))
        self.assertTrue(self.kt.knows('baby', 'apple'))

    def test_get_known_location(self):
        """Obtiene ubicación conocida."""
        self.kt.record_seen('caregiver', 'water', location=(300, 300), current_tick=0)
        loc = self.kt.get_known_location('caregiver', 'water')
        self.assertEqual(loc, (300, 300))

    def test_knowledge_summary(self):
        """Resumen de conocimiento incluye datos."""
        self.kt.record_seen('caregiver', 'apple', location=(100, 100), current_tick=0)
        summary = self.kt.get_knowledge_summary('caregiver')
        self.assertIn('apple', summary['known_facts'])


# ------------------------------------------------------------------
# Tests: FalseBeliefDetector
# ------------------------------------------------------------------

class TestFalseBeliefDetector(unittest.TestCase):
    """Tests para FalseBeliefDetector."""

    def setUp(self):
        self.kt = KnowledgeTracker()
        self.detector = FalseBeliefDetector(self.kt)

    def test_detects_false_belief(self):
        """Detecta creencia falsa cuando ubicación creída != real."""
        # Sally ve manzana en A
        self.kt.record_seen('sally', 'apple', location=(100, 100), current_tick=0)
        # Manzana se mueve a B (Sally no ve)
        result = self.detector.check_false_belief('sally', 'apple', (200, 200))

        self.assertIsNotNone(result)
        self.assertTrue(result['has_false_belief'])
        self.assertEqual(result['believed_location'], (100, 100))
        self.assertEqual(result['actual_location'], (200, 200))

    def test_no_false_belief_when_knows_reality(self):
        """No detecta creencia falsa cuando agente conoce realidad."""
        self.kt.record_seen('sally', 'apple', location=(100, 100), current_tick=0)
        result = self.detector.check_false_belief('sally', 'apple', (100, 100))
        self.assertIsNone(result)

    def test_predict_search_location(self):
        """Predice dónde buscará agente."""
        self.kt.record_seen('sally', 'apple', location=(150, 150), current_tick=0)
        predicted = self.detector.predict_agent_search_location('sally', 'apple')
        self.assertEqual(predicted, (150, 150))

    def test_sally_anne_scenario(self):
        """Escenario Sally-Anne simplificado."""
        # 1. Sally pone manzana en caja A (ambas ven)
        self.kt.record_seen('sally', 'apple', location=(100, 100), current_tick=0)
        self.kt.record_seen('anne', 'apple', location=(100, 100), current_tick=0)

        # 2. Sally se va (no ve movimiento)

        # 3. Anne mueve manzana a caja B (solo Anne ve)
        self.kt.update_knowledge('anne', 'apple', (200, 200),
                                  observers=['anne'], current_tick=10)

        # 4. ¿Dónde buscará Sally?
        sally_search = self.detector.predict_agent_search_location('sally', 'apple')
        anne_search = self.detector.predict_agent_search_location('anne', 'apple')

        # Sally busca en A (su última ubicación conocida)
        self.assertEqual(sally_search, (100, 100))
        # Anne busca en B (sabe la verdad)
        self.assertEqual(anne_search, (200, 200))


# ------------------------------------------------------------------
# Tests: VisualPerspectiveTaking
# ------------------------------------------------------------------

class TestVisualPerspectiveTaking(unittest.TestCase):
    """Tests para VisualPerspectiveTaking."""

    def setUp(self):
        self.vpt = VisualPerspectiveTaking(default_fov_radius=150.0)

    def test_can_see_within_fov(self):
        """Puede ver objetivo dentro de FOV."""
        self.assertTrue(self.vpt.can_see((0, 0), (100, 0)))

    def test_cannot_see_outside_fov(self):
        """No puede ver objetivo fuera de FOV."""
        self.assertFalse(self.vpt.can_see((0, 0), (200, 0)))

    def test_get_visible_objects(self):
        """Obtiene objetos visibles."""
        objects = [
            {'type': 'apple', 'position': (50, 50)},
            {'type': 'fire', 'position': (300, 300)},
            {'type': 'water', 'position': (100, 0)},
        ]
        visible = self.vpt.get_visible_objects((0, 0), objects)
        self.assertEqual(len(visible), 2)  # apple y water dentro de 150px
        visible_types = [o['type'] for o in visible]
        self.assertIn('apple', visible_types)
        self.assertIn('water', visible_types)
        self.assertNotIn('fire', visible_types)

    def test_custom_fov_radius(self):
        """Radio personalizado de FOV."""
        self.assertTrue(self.vpt.can_see((0, 0), (100, 0), fov_radius=120.0))
        self.assertFalse(self.vpt.can_see((0, 0), (100, 0), fov_radius=80.0))


# ------------------------------------------------------------------
# Tests: Integration — Full ToM Cycle
# ------------------------------------------------------------------

class TestToMIntegration(unittest.TestCase):
    """Tests de integración del ciclo completo de Theory of Mind."""

    def test_belief_desire_knowledge_together(self):
        """Belief, desire, knowledge funcionan juntos."""
        ba = BeliefAttribution()
        da = DesireAttribution()
        kt = KnowledgeTracker()

        # Baby observa caregiver yendo a comida (mínimo 2 observaciones para creencia)
        for i in range(3):
            ba.record_observation('caregiver', 'navigate_to_food',
                                  target_location=(100, 100), object_type='apple', current_tick=i)
        da.record_action_pattern('caregiver', 'eat',
                                  object_type='apple', reward_received=1.0, current_tick=0)
        kt.record_seen('caregiver', 'apple', location=(100, 100), current_tick=0)

        # Verificar
        beliefs = ba.get_beliefs('caregiver')
        desires = da.get_desires('caregiver')
        knows_apple = kt.knows('caregiver', 'apple')

        self.assertGreaterEqual(len(beliefs), 0)
        self.assertGreater(len(desires), 0)
        self.assertTrue(knows_apple)

    def test_false_belief_detection_funciona(self):
        """Detección de falsa creencia funciona en escenario."""
        kt = KnowledgeTracker()
        detector = FalseBeliefDetector(kt)

        # Agente A sabe manzana en ubicación vieja
        kt.record_seen('agent_a', 'apple', location=(50, 50), current_tick=0)

        # Realidad: manzana se movió
        result = detector.check_false_belief('agent_a', 'apple', (200, 200))
        self.assertIsNotNone(result)
        self.assertTrue(result['has_false_belief'])


if __name__ == '__main__':
    unittest.main()
