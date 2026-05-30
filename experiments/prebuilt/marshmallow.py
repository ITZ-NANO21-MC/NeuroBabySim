# experiments/prebuilt/marshmallow.py
"""MarshmallowTest: Escenario de gratificación retrasada."""
from experiments.designer import ExperimentConfig

def get_config(max_ticks=300):
    return ExperimentConfig({
        "experiment_id": "marshmallow_delayed_gratification",
        "name": "Test del Malvavisco — Gratificación Retrasada",
        "description": "Mide si el bebé difiere recompensa inmediata por una mayor futura.",
        "max_ticks": max_ticks, "collect_interval": 5,
        "environment": {
            "world_width": 800, "world_height": 600,
            "initial_objects": [
                {"type": "apple", "position": [400, 300]},
                {"type": "bed",   "position": [700, 500]},
                {"type": "water", "position": [100, 500]},
            ]
        },
        "population": {"baby": 1, "caregiver": 0, "peer": 0, "stranger": 0},
        "scheduled_events": [
            {"tick": 200, "action": "add_object",
             "target_type": "apple", "position": [200, 200]}
        ]
    })
