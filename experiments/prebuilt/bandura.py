# experiments/prebuilt/bandura.py
"""BanduraBoboDoll: Configura el escenario del test de Bandura."""
from experiments.designer import ExperimentConfig

def get_config_control(max_ticks=500):
    """Variante A (Control): Baby solo, sin modelo."""
    return ExperimentConfig({
        "experiment_id": "bandura_control",
        "name": "Bandura — Control (sin Cuidador)",
        "description": "Baby solo, sin agente modelo para imitar.",
        "max_ticks": max_ticks, "collect_interval": 10,
        "environment": {
            "world_width": 800, "world_height": 600,
            "initial_objects": [
                {"type": "apple", "position": [400, 300]},
                {"type": "water", "position": [200, 400]},
                {"type": "bed",   "position": [600, 100]},
            ]
        },
        "population": {"baby": 1, "caregiver": 0, "peer": 0, "stranger": 0},
        "scheduled_events": []
    })

def get_config_experimental(max_ticks=500):
    """Variante B (Experimental): Baby + Caregiver activo."""
    return ExperimentConfig({
        "experiment_id": "bandura_experimental",
        "name": "Bandura — Experimental (con Cuidador)",
        "description": "Baby con Caregiver como modelo de imitación.",
        "max_ticks": max_ticks, "collect_interval": 10,
        "environment": {
            "world_width": 800, "world_height": 600,
            "initial_objects": [
                {"type": "apple", "position": [400, 300]},
                {"type": "water", "position": [200, 400]},
                {"type": "bed",   "position": [600, 100]},
            ]
        },
        "population": {"baby": 1, "caregiver": 1, "peer": 0, "stranger": 0},
        "scheduled_events": []
    })
