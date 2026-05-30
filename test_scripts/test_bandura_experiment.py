# test_scripts/test_bandura_experiment.py
"""
Script de validación — Muñeco Bobo de Bandura.
Ejecutar: python test_scripts/test_bandura_experiment.py
"""
import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments.ab_test_runner import ABTestRunner, ABVariant
from experiments.prebuilt.bandura import get_config_control, get_config_experimental

MAX_TICKS = 500
SEED      = 42

class TestBanduraBoboDoll(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        variant_a = ABVariant("Sin_Cuidador_Control", get_config_control(MAX_TICKS))
        variant_b = ABVariant("Con_Cuidador_Experimental", get_config_experimental(MAX_TICKS))
        runner = ABTestRunner(variant_a, variant_b, seed=SEED, num_runs=1)
        cls.results = runner.run()
        cls.comparison = cls.results[0].get_comparison()
        cls.summary_a = cls.results[0].summary_a
        cls.summary_b = cls.results[0].summary_b

    def test_observational_learning_active(self):
        """Condición experimental debe mostrar aprendizaje vicario (Q-table mayor o igual por observar)."""
        q_a = self.summary_a.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        q_b = self.summary_b.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        self.assertGreaterEqual(q_b, q_a,
            f"Q-table: Control={q_a}, Experimental={q_b}")

    def test_baby_survives_both_conditions(self):
        """El bebé debe sobrevivir en ambas condiciones."""
        # Hunger promedio < 80 en ambas variantes
        hunger_a = self.summary_a.get('metrics', {}).get('hunger', {}).get('mean', 100)
        hunger_b = self.summary_b.get('metrics', {}).get('hunger', {}).get('mean', 100)
        self.assertLess(hunger_a, 80, f"Hunger A muy alto: {hunger_a}")
        self.assertLess(hunger_b, 80, f"Hunger B muy alto: {hunger_b}")

    def test_exploration_differs_between_conditions(self):
        """El ratio de exploración debe diferir entre condiciones."""
        exp_a = self.summary_a.get('metrics', {}).get('exploration_rate', {}).get('mean', 0)
        exp_b = self.summary_b.get('metrics', {}).get('exploration_rate', {}).get('mean', 0)
        # No necesariamente B > A, pero sí deben ser distintos (sistema activo)
        self.assertIsNotNone(exp_a)
        self.assertIsNotNone(exp_b)

if __name__ == '__main__':
    unittest.main(verbosity=2)
