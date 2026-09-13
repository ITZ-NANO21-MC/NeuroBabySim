# tests/test_cyclic_engine.py
"""
Pruebas unitarias para el motor cíclico (CyclicEngine).
"""

import sys
import os
import unittest

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from cognition.learning.cyclic_engine import CyclicEngine
from cognition.learning.outcome import Outcome


class DummyAgent:
    """Agente ficticio para pruebas, simula la interfaz de CyclicBabyAgent."""

    def __init__(self):
        self.energy = {
            "hunger": 0.5,
            "fatigue": 0.3,
            "curiosity": 0.8,
            "social_urge": 0.5,
            "error_arousal": 0.0,
        }
        self.energy_weights = {
            "hunger": 1.0,
            "fatigue": 0.8,
            "curiosity": 0.6,
            "social_urge": 0.5,
            "error_arousal": 0.9,
        }
        from collections import defaultdict
        self.q_table = defaultdict(lambda: defaultdict(float))
        self.q_table[(0, 0)]["eat"] = 5.0
        self.q_table[(0, 0)]["rest"] = 2.0
        self.q_table[(1, 1)]["move_up"] = 1.5

        import networkx as nx
        self.semantic_graph = nx.Graph()
        self.semantic_graph.add_node("food")
        self.semantic_graph.add_node("apple")
        self.semantic_graph.add_edge("food", "apple")


class TestCyclicEngine(unittest.TestCase):
    """Suite de pruebas para CyclicEngine."""

    def setUp(self):
        self.agent = DummyAgent()
        self.engine = CyclicEngine(self.agent)

    def test_total_energy(self):
        expected = 0.5*1.0 + 0.3*0.8 + 0.8*0.6 + 0.5*0.5 + 0.0*0.9
        expected = 0.5 + 0.24 + 0.48 + 0.25  # = 1.47
        self.assertAlmostEqual(self.engine.total_energy(), expected, places=3)

    def test_energy_breakdown(self):
        breakdown = self.engine.energy_breakdown()
        self.assertIn("hunger", breakdown)
        self.assertIn("fatigue", breakdown)
        self.assertEqual(breakdown["hunger"], 0.5 * 1.0)
        self.assertEqual(breakdown["fatigue"], 0.3 * 0.8)
        self.assertEqual(breakdown["curiosity"], 0.8 * 0.6)

    def test_potential_existing(self):
        self.assertEqual(self.engine.potential((0, 0), "eat"), 5.0)
        self.assertEqual(self.engine.potential((0, 0), "rest"), 2.0)
        self.assertEqual(self.engine.potential((1, 1), "move_up"), 1.5)

    def test_potential_missing(self):
        self.assertEqual(self.engine.potential((99, 99), "fly"), 0.0)
        self.assertEqual(self.engine.potential((0, 0), "fly"), 0.0)
        self.assertEqual(self.engine.potential((99, 99), "eat"), 0.0)

    def test_potential_summary(self):
        summary = self.engine.potential_summary()
        self.assertEqual(summary["q_table_size"], 2)
        self.assertEqual(summary["q_table_actions"], 3)
        self.assertEqual(summary["semantic_nodes"], 2)

    def test_validation_fails(self):
        class BadAgent:
            pass
        with self.assertRaises(ValueError):
            CyclicEngine(BadAgent())

    def test_repr(self):
        rep = repr(self.engine)
        self.assertIn("CyclicEngine", rep)
        self.assertIn("total_energy", rep)
        self.assertIn("q_states=2", rep)
        self.assertIn("semantic_nodes=2", rep)


class TestOutcome(unittest.TestCase):
    """Tests del dataclass Outcome (contrato de resultado de acción)."""

    def test_default_values(self):
        o = Outcome()
        self.assertEqual(o.reward, 0.0)
        self.assertIsNone(o.next_state)
        self.assertEqual(o.surprise, 0.0)
        self.assertEqual(o.prediction_error, 0.0)
        self.assertEqual(o.novelty, 0.0)

    def test_with_values(self):
        o = Outcome(reward=1.5, next_state=(0, 0), surprise=0.3,
                    prediction_error=0.75, novelty=1.0)
        self.assertEqual(o.reward, 1.5)
        self.assertEqual(o.next_state, (0, 0))
        self.assertEqual(o.surprise, 0.3)
        self.assertEqual(o.prediction_error, 0.75)
        self.assertEqual(o.novelty, 1.0)


if __name__ == "__main__":
    unittest.main()
