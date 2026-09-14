#!/usr/bin/env python
# test_cycle_headless.py
"""Ejecuta CyclicBabyAgent en modo headless: 1000 ticks de ciclo 0+1=1-1.

Compara contra la línea base V3 (doc/linea_base_v3.md): hambre 14.1 ≈ 0.141 en
escala [0,1], energía 87.5 ≈ 0.875, Q-table 65 estados.
"""
import sys
import os
from collections import Counter
from typing import Dict, List

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import CyclicBabyAgent, AVAILABLE_ACTIONS
from cognition.learning.outcome import Outcome

MAX_TICKS = 1000
APPLE_VISIBLE_EVERY = 10  # cada 10 ticks la manzana está cerca


def build_world(tick: int) -> List[Dict[str, float]]:
    """Mundo mínimo periódico: manzana cerca cada K ticks, lejos el resto."""
    if tick % APPLE_VISIBLE_EVERY == 0:
        return [{"type": "apple", "distance": 2.0}]
    return [{"type": "apple", "distance": 50.0}]


def energy_total(agent) -> float:
    return sum(agent.energy.values())


def main() -> Dict[str, object]:
    agent = CyclicBabyAgent(name="Baby-V4-Cyclic")
    action_counter = Counter()

    print("=" * 70)
    print("NeuroBabySim V4 Cíclico - Verificación Headless (0+1=1-1)")
    print("=" * 70)

    outcomes: List[Outcome] = []
    for tick in range(MAX_TICKS):
        world = build_world(tick)
        outcome = agent.run_tick(world)
        if outcome is not None:
            outcomes.append(outcome)
        # Acción elegida = último episodio registrado
        if agent.episodic_buffer:
            last = agent.episodic_buffer[-1]
            action_counter[last[1]] += 1

    n_states = len(agent.q_table)
    n_q_entries = sum(len(d) for d in agent.q_table.values())
    avg_newton = 0.0
    if outcomes:
        avg_newton = sum(o.novelty for o in outcomes) / len(outcomes)

    print("\n--- Estado final del agente ---")
    print(f"Hambre:      {agent.energy['hunger']:.3f}  (V3: 0.141 final)")
    print(f"Fatiga:      {agent.energy['fatigue']:.3f}")
    print(f"Curiosidad:  {agent.energy['curiosity']:.3f}")
    print(f"Error:       {agent.energy['error_arousal']:.3f}")
    print(f"Energía tot: {energy_total(agent):.3f}  (V3: 0.875 en {len(agent.energy)} drives)")

    print("\n--- Aprendizaje ---")
    print(f"Estados Q:        {n_states}  (V3: 65 en 6+ acciones)")
    print(f"Entradas Q:       {n_q_entries}")
    print(f"Episodios:        {len(agent.episodic_buffer)}")
    print(f"Novedad media:    {avg_newton:.3f}")

    print("\n--- Acciones (frecuencia) ---")
    for action, count in action_counter.most_common():
        print(f"  {action:12s}: {count:4d}")

    print("\n--- Objetos conocidos (grafo semántico) ---")
    print(f"  {list(agent.semantic_graph.nodes)}")

    print("\n⚠️  Comparativa: V4 usa 'eat/sleep/move_*' (autoaprendizaje); V3 usa "
          "'eat/rest/navigate_to_food' (heurística Q-learning). La comparación es "
          "orientativa: miden la misma hambre/energía en escala [0,1].")

    return {
        "max_ticks": MAX_TICKS,
        "energy": dict(agent.energy),
        "energy_total": energy_total(agent),
        "q_states": n_states,
        "q_entries": n_q_entries,
        "episodes": len(agent.episodic_buffer),
        "actions": dict(action_counter),
        "known_objects": list(agent.semantic_graph.nodes),
        "avg_novelty": avg_newton,
    }


if __name__ == "__main__":
    main()