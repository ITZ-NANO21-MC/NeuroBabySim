# tests/test_cyclic_baby_agent.py
"""Pruebas unitarias del agente cíclico (CyclicBabyAgent) - Tarea 1.3."""

import sys
import os
import unittest

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import CyclicBabyAgent


class TestDeriveState(unittest.TestCase):
    """Tests de derive_state (tupla binarizada del estado de energía)."""

    def test_hunger_high_curiosity_low(self):
        agent = CyclicBabyAgent()
        agent.energy["hunger"] = 0.7
        agent.energy["fatigue"] = 0.3
        agent.energy["curiosity"] = 0.2
        self.assertEqual(agent.derive_state(), (1, 0, 0))

    def test_all_high(self):
        agent = CyclicBabyAgent()
        agent.energy["hunger"] = 0.9
        agent.energy["fatigue"] = 0.8
        agent.energy["curiosity"] = 0.6
        self.assertEqual(agent.derive_state(), (1, 1, 1))

    def test_all_low(self):
        agent = CyclicBabyAgent()
        agent.energy["hunger"] = 0.1
        agent.energy["fatigue"] = 0.2
        agent.energy["curiosity"] = 0.3
        self.assertEqual(agent.derive_state(), (0, 0, 0))

    def test_empty_energy_guard(self):
        agent = CyclicBabyAgent()
        agent.energy = {}
        self.assertEqual(agent.derive_state(), (0, 0, 0))


class TestComputeActivation(unittest.TestCase):
    """Tests de compute_activation (potencial × energía)."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.current_state = (0, 0, 0)
        # Potencial conocido: hambre baja, aprende que 'eat' vale 5.0
        self.agent.q_table[(0, 0, 0)]["eat"] = 5.0
        self.agent.q_table[(0, 0, 0)]["move_up"] = 2.0

    def test_known_action_scales_with_total_energy(self):
        acts = {"eat", "move_up", "sleep"}
        activ = self.agent.compute_activation(acts)
        expected = 5.0 * self.agent.cyclic_engine.total_energy()
        self.assertAlmostEqual(activ["eat"], expected, places=5)

    def test_unknown_action_default_with_curiosity(self):
        # 'sleep' no está en la Q-table → default 0.1 * (1 + curiosidad)
        activ = self.agent.compute_activation({"sleep", "eat"})
        curiosity = self.agent.energy["curiosity"]
        expected = 0.1 * (1 + curiosity) * self.agent.cyclic_engine.total_energy()
        self.assertAlmostEqual(activ["sleep"], expected, places=5)

    def test_empty_actions_returns_empty_dict(self):
        self.assertEqual(self.agent.compute_activation([]), {})
        self.assertEqual(self.agent.compute_activation(None), {})

    def test_none_state_derives_before_read(self):
        self.agent.current_state = None
        activ = self.agent.compute_activation({"eat"})
        # current_state None → derive_state() → hambre 0.5>=0.5=1, fatiga 0.3<0.5=0,
        # curiosidad 0.8>=0.5=1 → (1, 0, 1)
        self.assertEqual(self.agent.current_state, (1, 0, 1))
        self.assertIn("eat", activ)


class TestPerceive(unittest.TestCase):
    """Tests de perceive mínimo viable (actualiza energía y estado)."""

    def test_none_world_state_is_noop(self):
        agent = CyclicBabyAgent()
        energy_before = dict(agent.energy)
        agent.perceive(None)
        self.assertEqual(agent.energy, energy_before)
        self.assertIsNone(agent.current_state)

    def test_apple_nearby_boosts_curiosity(self):
        agent = CyclicBabyAgent()
        agent.energy["curiosity"] = 0.2
        agent.perceive([{"type": "apple", "distance": 3.0}])
        self.assertAlmostEqual(agent.energy["curiosity"], 0.25, places=5)

    def test_apple_far_no_boost(self):
        agent = CyclicBabyAgent()
        agent.energy["curiosity"] = 0.2
        agent.perceive([{"type": "apple", "distance": 50.0}])
        self.assertAlmostEqual(agent.energy["curiosity"], 0.2, places=5)

    def test_hunger_fatigue_decay_and_state_set(self):
        agent = CyclicBabyAgent()
        hunger_before = agent.energy["hunger"]
        fatigue_before = agent.energy["fatigue"]
        agent.perceive([{"type": "water", "distance": 10.0}])
        self.assertAlmostEqual(
            agent.energy["hunger"], hunger_before + 0.01, places=5
        )
        self.assertAlmostEqual(
            agent.energy["fatigue"], fatigue_before + 0.01, places=5
        )
        self.assertIsInstance(agent.current_state, tuple)
        self.assertEqual(len(agent.current_state), 3)


class TestSelectAction(unittest.TestCase):
    """Tests de select_action (decide usando la activación)."""

    def test_action_in_possible_set(self):
        agent = CyclicBabyAgent()
        actions = ["eat", "move_up", "move_left"]
        chosen = agent.select_action(actions)
        self.assertIn(chosen, actions)

    def test_prefers_highest_activation_when_deterministic(self):
        agent = CyclicBabyAgent()
        # Quitar caos: curiosidad 0 anula el umbral de exploración
        agent.energy["curiosity"] = 0.0
        agent.current_state = (1, 1, 0)  # hambre alta, fatiga alta
        agent.q_table[(1, 1, 0)]["eat"] = 10.0
        agent.q_table[(1, 1, 0)]["move_up"] = 0.1
        # Repetir 20 veces: con curiosidad 0 nunca habrá caos
        for _ in range(20):
            self.assertEqual(agent.select_action(["eat", "move_up"]), "eat")


if __name__ == "__main__":
    unittest.main()
