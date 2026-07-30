# test_scripts/run_baseline_v3.py
"""Ejecuta N simulaciones headless del agente V3 y guarda metricas de referencia."""

import sys
import os
import json
import time
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from runners.headless_runner import HeadlessSimulator
from core.constants import ObjectType

NUM_REPETITIONS = 10
MAX_TICKS = 1000


def run_single(sim_id: str) -> dict:
    """Ejecuta una repeticion y devuelve metricas."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sim = HeadlessSimulator(sim_id=sim_id, save_dir=tmpdir)

        # Poblar mundo con objetos
        world = sim.world
        world.add_object(ObjectType.APPLE, (200, 200))
        world.add_object(ObjectType.APPLE, (600, 200))
        world.add_object(ObjectType.WATER, (200, 400))
        world.add_object(ObjectType.BED, (600, 400))
        world.add_object(ObjectType.FIRE, (400, 100))
        world.add_object(ObjectType.FIRE, (400, 500))

        start = time.time()
        result = sim.run(max_ticks=MAX_TICKS)
        elapsed = time.time() - start

        baby = sim.baby
        action_counts = {}
        if hasattr(baby, 'episodic_memory') and baby.episodic_memory.memories:
            for m in baby.episodic_memory.memories:
                action = m.action
                action_counts[action] = action_counts.get(action, 0) + 1

        return {
            'sim_id': sim_id,
            'ticks_survived': result['stats']['total_ticks'],
            'final_hunger': baby.hunger,
            'final_energy': baby.energy,
            'development_stage': baby.development_tracker.current_stage.name,
            'q_table_size': len(baby.q_learning.q_table),
            'total_actions': action_counts,
            'execution_time_seconds': elapsed,
        }


def get_stage_order(stage_name: str) -> int:
    """Orden numerico de etapa de desarrollo para comparacion."""
    order = {'REFLEX': 0, 'SENSORIMOTOR': 1, 'PREOPERATIONAL': 2}
    return order.get(stage_name, -1)


def main():
    """Ejecuta el experimento de linea base."""
    results = []
    for i in range(NUM_REPETITIONS):
        sim_id = f"baseline_{i}"
        print(f"[Baseline] Ejecutando repeticion {i+1}/{NUM_REPETITIONS}...")
        r = run_single(sim_id)
        results.append(r)
        print(f"  ticks={r['ticks_survived']}, hambre={r['final_hunger']:.1f}, "
              f"energia={r['final_energy']:.1f}, etapa={r['development_stage']}, "
              f"q_size={r['q_table_size']}")

    # Guardar resultados
    os.makedirs('logs/experiments', exist_ok=True)
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    filename = f"logs/experiments/baseline_v3_{timestamp}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)

    # Resumen
    survival_rate = sum(1 for r in results if r['ticks_survived'] >= MAX_TICKS) / NUM_REPETITIONS * 100
    avg_hunger = sum(r['final_hunger'] for r in results) / NUM_REPETITIONS
    avg_energy = sum(r['final_energy'] for r in results) / NUM_REPETITIONS
    best_stage = max(results, key=lambda r: get_stage_order(r['development_stage']))['development_stage']
    avg_q_size = sum(r['q_table_size'] for r in results) / NUM_REPETITIONS

    print(f"\n=== RESULTADOS LÍNEA BASE V3 ===")
    print(f"Repeticiones: {NUM_REPETITIONS}")
    print(f"Tasa de supervivencia ({MAX_TICKS} ticks): {survival_rate:.0f}%")
    print(f"Hambre promedio final: {avg_hunger:.1f}")
    print(f"Energía promedio final: {avg_energy:.1f}")
    print(f"Etapa más avanzada: {best_stage}")
    print(f"Tamaño Q-Table promedio: {int(avg_q_size)} estados")
    print(f"Archivo guardado en: {filename}")


if __name__ == "__main__":
    main()
