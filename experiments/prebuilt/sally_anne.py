# experiments/prebuilt/sally_anne.py
"""SallyAnneTest: Escenario de Teoría de la Mente — Falsas Creencias."""
from experiments.designer import ExperimentConfig

HIDE_TICK  = 50
TOTAL_TICKS = 200
POS_A = (400, 300)   # Posición inicial (conocida por todos)
POS_B = (100, 500)   # Posición final (solo el Caregiver sabe)

def get_config(max_ticks=TOTAL_TICKS):
    return ExperimentConfig({
        "experiment_id": "sally_anne_false_belief",
        "name": "Test Sally-Anne — Falsas Creencias",
        "description": "Verifica si el bebé atribuye creencia falsa al Caregiver.",
        "max_ticks": max_ticks, "collect_interval": 5,
        "environment": {
            "world_width": 800, "world_height": 600,
            "initial_objects": [
                {"type": "apple", "position": list(POS_A)},
                {"type": "water", "position": [700, 100]},
                {"type": "bed",   "position": [100, 100]},
            ]
        },
        "population": {"baby": 1, "caregiver": 1, "peer": 0, "stranger": 0},
        "scheduled_events": [
            {"tick": HIDE_TICK, "action": "move_object",
             "target_type": "apple", "new_position": list(POS_B)}
        ]
    })
