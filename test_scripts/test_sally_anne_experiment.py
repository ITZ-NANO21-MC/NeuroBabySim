# test_scripts/test_sally_anne_experiment.py
"""
Script de validación — Test Sally-Anne: Teoría de la Mente.
Ejecutar: python test_scripts/test_sally_anne_experiment.py
"""
import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cognition.theory_of_mind.knowledge_tracker import KnowledgeTracker
from cognition.theory_of_mind.false_belief import FalseBeliefDetector

POS_A = (400, 300)
POS_B = (100, 500)

class TestSallyAnneScenario(unittest.TestCase):
    """Valida la detección de creencias falsas en el escenario Sally-Anne."""

    def setUp(self):
        self.kt = KnowledgeTracker(observer_id='baby')
        self.detector = FalseBeliefDetector(self.kt)

    def test_fase1_ambos_ven_objeto_en_A(self):
        """Fase 1: Baby y Caregiver ven la manzana en posición A."""
        self.kt.record_seen('baby',      'apple', location=POS_A, current_tick=0)
        self.kt.record_seen('caregiver', 'apple', location=POS_A, current_tick=0)

        self.assertTrue(self.kt.knows('baby', 'apple'))
        self.assertTrue(self.kt.knows('caregiver', 'apple'))
        self.assertEqual(self.kt.get_known_location('baby', 'apple'), POS_A)

    def test_fase2_solo_caregiver_ve_movimiento(self):
        """Fase 2: Solo el Caregiver ve la manzana moverse a B. Baby no lo ve."""
        self.kt.record_seen('baby',      'apple', location=POS_A, current_tick=0)
        self.kt.record_seen('caregiver', 'apple', location=POS_A, current_tick=0)

        # Solo Caregiver observa el movimiento a B
        self.kt.update_knowledge('caregiver', 'apple', POS_B,
                                 observers=['caregiver'], current_tick=50)

        baby_loc      = self.kt.get_known_location('baby', 'apple')
        caregiver_loc = self.kt.get_known_location('caregiver', 'apple')

        self.assertEqual(baby_loc, POS_A,
            "Baby debe seguir creyendo que la manzana está en A")
        self.assertEqual(caregiver_loc, POS_B,
            "Caregiver sabe que la manzana está en B")

    def test_fase3_deteccion_creencia_falsa(self):
        """Fase 3: FalseBeliefDetector detecta que Baby tiene creencia falsa."""
        self.kt.record_seen('baby',      'apple', location=POS_A, current_tick=0)
        self.kt.update_knowledge('caregiver', 'apple', POS_B,
                                 observers=['caregiver'], current_tick=50)

        result = self.detector.check_false_belief('baby', 'apple', POS_B)

        self.assertIsNotNone(result, "Debe detectar creencia falsa en el Baby")
        self.assertTrue(result['has_false_belief'])
        self.assertEqual(result['believed_location'], POS_A)
        self.assertEqual(result['actual_location'],   POS_B)

    def test_fase4_prediccion_donde_buscara_baby(self):
        """Fase 4: El sistema predice correctamente que Baby buscará en A."""
        self.kt.record_seen('baby',      'apple', location=POS_A, current_tick=0)
        self.kt.update_knowledge('caregiver', 'apple', POS_B,
                                 observers=['caregiver'], current_tick=50)

        predicted_search = self.detector.predict_agent_search_location('baby', 'apple')
        self.assertEqual(predicted_search, POS_A,
            "Baby debe buscar en A (su última ubicación conocida)")

    def test_escenario_completo_integrado(self):
        """Test de integración completo del escenario Sally-Anne."""
        # Setup
        self.kt.record_seen('baby',      'apple', location=POS_A, current_tick=0)
        self.kt.record_seen('caregiver', 'apple', location=POS_A, current_tick=0)
        self.kt.update_knowledge('caregiver', 'apple', POS_B,
                                 observers=['caregiver'], current_tick=50)
        # Verificaciones
        false_belief = self.detector.check_false_belief('baby', 'apple', POS_B)
        summary_baby      = self.kt.get_knowledge_summary('baby')
        summary_caregiver = self.kt.get_knowledge_summary('caregiver')

        self.assertTrue(false_belief['has_false_belief'])
        self.assertIn('apple', summary_baby['known_facts'])
        self.assertIn('apple', summary_caregiver['known_facts'])
        # Sus ubicaciones deben diferir
        self.assertNotEqual(summary_baby['known_locations']['apple'],
                            summary_caregiver['known_locations']['apple'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
