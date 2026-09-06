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


if __name__ == "__main__":
    unittest.main()
