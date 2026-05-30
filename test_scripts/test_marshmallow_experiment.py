# test_scripts/test_marshmallow_experiment.py
"""
Script de validación — Test del Malvavisco: Gratificación Retrasada.
Ejecutar: python test_scripts/test_marshmallow_experiment.py
"""
import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments.ab_test_runner import ABTestRunner, ABVariant
from experiments.prebuilt.marshmallow import get_config

MAX_TICKS = 300
SEED      = 99

class TestMarshmallowDelayedGratification(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        config_a = get_config(MAX_TICKS)
        config_b = get_config(MAX_TICKS)

        # Variante A: Hambre alta → come rápido (gratificación inmediata)
        var_a = ABVariant("Alta_Hambre_Inmediato", config_a,
                          agent_overrides={"hunger": 75.0})
        # Variante B: Hambre baja → puede esperar (gratificación retrasada)
        var_b = ABVariant("Baja_Hambre_Diferido",  config_b,
                          agent_overrides={"hunger": 10.0})

        runner = ABTestRunner(var_a, var_b, seed=SEED, num_runs=1)
        cls.results = runner.run()
        cls.summary_a = cls.results[0].summary_a
        cls.summary_b = cls.results[0].summary_b
        cls.comparison = cls.results[0].get_comparison()

    def test_high_hunger_has_higher_mean_hunger(self):
        """Variante A (alta hambre) debe tener promedio de hambre mayor."""
        hunger_a = self.summary_a.get('metrics', {}).get('hunger', {}).get('mean', 0)
        hunger_b = self.summary_b.get('metrics', {}).get('hunger', {}).get('mean', 0)
        self.assertGreater(hunger_a, hunger_b,
            f"Alta hambre A={hunger_a:.1f} debe ser > baja hambre B={hunger_b:.1f}")

    def test_both_babies_survive(self):
        """Ambos bebés deben sobrevivir."""
        hunger_a = self.summary_a.get('metrics', {}).get('hunger', {}).get('final', 100)
        hunger_b = self.summary_b.get('metrics', {}).get('hunger', {}).get('final', 100)
        self.assertLess(hunger_a, 100, "Baby A no debe morir de hambre")
        self.assertLess(hunger_b, 100, "Baby B no debe morir de hambre")

    def test_q_learning_active_in_both(self):
        """Q-learning debe estar activo en ambas condiciones."""
        q_a = self.summary_a.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        q_b = self.summary_b.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        self.assertGreater(q_a, 0, "Q-table A vacía")
        self.assertGreater(q_b, 0, "Q-table B vacía")

    def test_comparison_generated(self):
        """El runner AB debe generar una comparación de métricas."""
        self.assertIn('metrics_comparison', self.comparison)
        self.assertIn('seed', self.comparison)

if __name__ == '__main__':
    unittest.main(verbosity=2)
