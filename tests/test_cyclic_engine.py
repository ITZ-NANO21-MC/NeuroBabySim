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


class TestLearn(unittest.TestCase):
    """Tests del aprendizaje (el motor ejecuta el 1-1)."""

    def setUp(self):
        self.agent = DummyAgent()
        self.agent.q_table.clear()  # estado conocido
        self.agent.energy["hunger"] = 0.5
        self.agent.energy["fatigue"] = 0.3
        self.agent.semantic_graph.clear()
        self.engine = CyclicEngine(self.agent)
        self.agent.q_table[(1, 1)]["eat"] = 5.0
        self.agent.q_table[(1, 1)]["rest"] = 2.0

    def test_bellman_numeric(self):
        # lr = 0.1*(1+0.5) = 0.15; reward = -(0.5+0.3)+0.4 = -0.4
        # next_state (1,1) → next_max = 5.0
        # new_q = 0 + 0.15 * (-0.4 + 0.9*5.0 - 0) = 0.15 * 4.1 = 0.615
        self.agent.energy["hunger"] = 0.5
        self.agent.energy["fatigue"] = 0.3
        self.agent.q_table[(0, 0)]["eat"] = 0.0
        outcome = Outcome(next_state=(1, 1), novelty=0.4, prediction_error=0.5)
        result = self.engine.learn((0, 0), "eat", outcome)
        self.assertAlmostEqual(self.agent.q_table[(0, 0)]["eat"], 0.615, places=3)
        self.assertAlmostEqual(result, -0.4, places=3)

    def test_reward_is_homeostasis_plus_novelty(self):
        # reward = -(hunger + fatigue) + novelty
        self.agent.energy["hunger"] = 0.2
        self.agent.energy["fatigue"] = 0.1
        self.agent.q_table[(0, 0)]["eat"] = 0.0
        outcome = Outcome(reward=99.0, novelty=0.8, next_state=None, prediction_error=0.0)
        result = self.engine.learn((0, 0), "eat", outcome)
        self.assertAlmostEqual(result, -(0.2 + 0.1) + 0.8, places=3)
        # next_state None → next_max=0 → new_q = 0.1 * (result - 0)
        self.assertAlmostEqual(
            self.agent.q_table[(0, 0)]["eat"], 0.1 * 0.5, places=3
        )

    def test_old_q_missing_starts_zero(self):
        # Sin valor previo, old_q=0 → new_q = lr * (reward + gamma*next_max - 0)
        self.agent.q_table[(0, 0)].clear()  # asegurar ausencia de "eat"
        outcome = Outcome(reward=1.0, next_state=(1, 1), novelty=1.0, prediction_error=0.0)
        self.engine.learn((0, 0), "eat", outcome)
        # lr=0.1, reward=-(0.5+0.3)+1.0=0.2, next_max=5.0
        # new_q = 0.1 * (0.2 + 0.9*5.0 - 0) = 0.1 * 4.7 = 0.47
        self.assertAlmostEqual(self.agent.q_table[(0, 0)]["eat"], 0.47, places=3)

    def test_next_state_missing_uses_zero(self):
        outcome = Outcome(reward=1.0, next_state=None, novelty=1.0, prediction_error=0.0)
        self.engine.learn((0, 0), "eat", outcome)
        # next_max=0 → new_q = 0.1 * (reward - 0) = 0.1*(-0.8+1.0) = 0.02
        self.assertAlmostEqual(self.agent.q_table[(0, 0)]["eat"], 0.02, places=3)

    def test_guard_outcome_none(self):
        before = dict(self.agent.q_table[(0, 0)])
        result = self.engine.learn((0, 0), "eat", None)
        self.assertEqual(result, 0.0)
        self.assertEqual(self.agent.q_table[(0, 0)], before)
        self.assertEqual(self.agent.semantic_graph.number_of_edges(), 0)

    def test_guard_state_none(self):
        before = dict(self.agent.q_table[(0, 0)])
        result = self.engine.learn(None, "eat", Outcome())
        self.assertEqual(result, 0.0)
        self.assertEqual(self.agent.q_table[(0, 0)], before)

    def test_semantic_edge_negative_reward_zero_weight(self):
        outcome = Outcome(reward=-2.0, novelty=0.0, next_state=None, prediction_error=0.0)
        self.engine.learn((0, 0), "eat", outcome)
        edge = self.agent.semantic_graph.get_edge_data((0, 0), "eat")
        self.assertIsNotNone(edge)
        self.assertEqual(edge["weight"], 0.0)


if __name__ == "__main__":
    unittest.main()
