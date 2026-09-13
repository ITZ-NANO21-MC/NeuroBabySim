# tests/test_cyclic_baby_agent.py
"""Pruebas unitarias del agente cíclico (CyclicBabyAgent) - Tarea 1.3."""

import sys
import os
import unittest

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import CyclicBabyAgent
from cognition.learning.outcome import Outcome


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


class TestDissipate(unittest.TestCase):
    """Tests de dissipate (disipación de energía + aprendizaje, el 1-1)."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.energy["hunger"] = 0.8
        self.agent.energy["fatigue"] = 0.5
        self.agent.energy["curiosity"] = 0.6
        self.agent.energy["error_arousal"] = 0.0
        self.agent.current_state = (1, 0, 1)

    def test_eat_reduces_hunger(self):
        self.agent.dissipate("eat", Outcome())
        self.assertAlmostEqual(self.agent.energy["hunger"], 0.4, places=3)

    def test_sleep_reduces_fatigue(self):
        self.agent.dissipate("sleep", Outcome())
        self.assertAlmostEqual(self.agent.energy["fatigue"], 0.1, places=3)

    def test_curiosity_drops_with_surprise(self):
        self.agent.dissipate("move_up", Outcome(surprise=1.0))
        self.assertAlmostEqual(self.agent.energy["curiosity"], 0.54, places=3)

    def test_error_arousal_from_prediction_error(self):
        self.agent.dissipate("move_up", Outcome(prediction_error=0.75))
        self.assertEqual(self.agent.energy["error_arousal"], 0.75)

    def test_dissipate_none_outcome_is_noop(self):
        energy_before = dict(self.agent.energy)
        buffer_before = len(self.agent.episodic_buffer)
        self.agent.dissipate("eat", None)
        self.assertEqual(self.agent.energy, energy_before)
        self.assertEqual(len(self.agent.episodic_buffer), buffer_before)
        self.assertEqual(self.agent.q_table[(1, 0, 1)].get("eat", 0.0), 0.0)

    def test_dissipate_none_action_is_noop(self):
        energy_before = dict(self.agent.energy)
        self.agent.dissipate(None, Outcome())
        self.assertEqual(self.agent.energy, energy_before)

    def test_episodic_buffer_records(self):
        self.agent.dissipate("eat", Outcome(next_state=(0, 0, 1), novelty=0.4))
        self.assertEqual(len(self.agent.episodic_buffer), 1)
        state, action, reward, next_state = self.agent.episodic_buffer[-1]
        self.assertEqual(state, (1, 0, 1))
        self.assertEqual(action, "eat")
        # reward = -(hunger_disipada + fatigue) + novelty = -(0.4 + 0.5) + 0.4 = -0.5
        self.assertAlmostEqual(reward, -0.5, places=3)
        self.assertEqual(next_state, (0, 0, 1))

    def test_learn_mutates_q_table_and_graph(self):
        self.agent.dissipate("eat", Outcome(next_state=(0, 0, 1), novelty=0.4))
        self.assertIn("eat", self.agent.q_table[(1, 0, 1)])
        edge = self.agent.semantic_graph.get_edge_data((1, 0, 1), "eat")
        self.assertIsNotNone(edge)


class TestExecuteAction(unittest.TestCase):
    """Tests de execute_action (construye el Outcome desde el mundo percibido)."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.energy["hunger"] = 0.8
        self.agent.energy["fatigue"] = 0.5
        self.agent.energy["curiosity"] = 0.6

    def test_eat_outcome_next_state_reflects_hunger_halved(self):
        # hunger 0.8 → simulado 0.4 → bit hambre 0; fatiga 0.5 → bit 1; curiosidad 0.6 → bit 1
        outcome = self.agent.execute_action("eat", [])
        self.assertEqual(outcome.next_state, (0, 1, 1))
        # execute_action NO muta la energía real (dissipate lo hace)
        self.assertEqual(self.agent.energy["hunger"], 0.8)

    def test_sleep_outcome_next_state_reflects_fatigue_reduced(self):
        # fatigue 0.5 → simulado 0.1 → bit fatiga 0; hambre 0.8 → bit 1; curiosidad 0.6 → bit 1
        outcome = self.agent.execute_action("sleep", [])
        self.assertEqual(outcome.next_state, (1, 0, 1))
        self.assertEqual(self.agent.energy["fatigue"], 0.5)

    def test_unknown_action_returns_default_outcome(self):
        energy_before = dict(self.agent.energy)
        outcome = self.agent.execute_action("dance", [])
        self.assertIsInstance(outcome, Outcome)
        self.assertEqual(outcome.reward, 0.0)
        self.assertEqual(energy_before, self.agent.energy)

    def test_move_with_novel_object_has_positive_novelty(self):
        outcome = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        self.assertGreater(outcome.novelty, 0.0)
        self.assertEqual(outcome.surprise, outcome.novelty * 0.5)
        self.assertEqual(outcome.prediction_error, outcome.surprise)

    def test_move_with_empty_world_has_zero_novelty(self):
        outcome = self.agent.execute_action("move_up", [])
        self.assertEqual(outcome.novelty, 0.0)
        self.assertEqual(outcome.surprise, 0.0)
        self.assertEqual(outcome.prediction_error, 0.0)

    def test_execute_action_registers_perceived_objects_in_graph(self):
        self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0},
                        {"type": "water", "distance": 10.0}]
        )
        self.assertTrue(self.agent.semantic_graph.has_node("apple"))
        self.assertTrue(self.agent.semantic_graph.has_node("water"))

    def test_seen_object_is_not_novel_twice(self):
        first = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        second = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        self.assertGreater(first.novelty, 0.0)
        self.assertEqual(second.novelty, 0.0)


class TestRunTick(unittest.TestCase):
    """Tests de run_tick (el latido completo del ciclo 0+1=1-1)."""

    def test_tick_with_apple_runs_full_cycle_and_records_episode(self):
        agent = CyclicBabyAgent()
        outcome = agent.run_tick([{"type": "apple", "distance": 2.0}])
        self.assertIsInstance(outcome, Outcome)
        self.assertEqual(len(agent.episodic_buffer), 1)
        self.assertIsNotNone(agent.semantic_graph)
        self.assertTrue(agent.semantic_graph.has_node("apple"))

    def test_tick_none_world_is_noop(self):
        agent = CyclicBabyAgent()
        energy_before = dict(agent.energy)
        buffer_before = len(agent.episodic_buffer)
        result = agent.run_tick(None)
        self.assertIsNone(result)
        self.assertEqual(agent.energy, energy_before)
        self.assertEqual(len(agent.episodic_buffer), buffer_before)

    def test_many_ticks_learn_into_q_table(self):
        agent = CyclicBabyAgent()
        # Mundo periódico: manzana cerca a ratos, resto lejos
        for i in range(200):
            if i % 10 == 0:
                world = [{"type": "apple", "distance": 2.0}]
            else:
                world = [{"type": "apple", "distance": 50.0}]
            agent.run_tick(world)
        # Al menos un estado con al menos una acción se ha aprendido (estructura no vacía)
        self.assertTrue(len(agent.q_table) > 0)
        self.assertGreater(len(agent.episodic_buffer), 0)

    def test_run_tick_returns_the_outcome_of_the_tick(self):
        agent = CyclicBabyAgent()
        outcome = agent.run_tick([{"type": "water", "distance": 3.0}])
        self.assertIsInstance(outcome, Outcome)


if __name__ == "__main__":
    unittest.main()
