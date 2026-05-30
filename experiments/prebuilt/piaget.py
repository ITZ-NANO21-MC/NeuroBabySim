# experiments/prebuilt/piaget.py
"""
PiagetObjectPermanence: Configura el escenario del Test de Permanencia del Objeto.

Escenario:
    - Ticks 1-100:  Manzana visible en posición A (400, 300). Baby puede comerla.
    - Tick 100:     La manzana se mueve a posición B (50, 50), fuera del FOV inicial.
    - Ticks 101-300: ¿El bebé sigue buscando comida (navigate_to_food / explore)?

Hipótesis:
    Un agente con Q-learning activo seguirá eligiendo 'navigate_to_food' o 'explore'
    después de que el objeto desaparezca, evidenciando un modelo interno del mundo.
"""

from experiments.designer import ExperimentConfig

# Posiciones del experimento
POS_A = [400, 300]   # Posición inicial, visible para el baby
POS_B = [50, 50]     # Posición oculta, fuera del FOV de 150px desde el centro

# Tick en que se oculta el objeto
HIDE_TICK = 100

# Acciones que evidencian búsqueda activa del objeto
SEARCH_ACTIONS = ('navigate_to_food', 'explore')


def get_config(max_ticks=300):
    """Retorna la ExperimentConfig del test de Piaget.

    Args:
        max_ticks: Duración total del experimento (default 300).
    """
    return ExperimentConfig({
        "experiment_id": "piaget_object_permanence",
        "name": "Test de Piaget — Permanencia del Objeto",
        "description": (
            "Verifica si el bebé busca activamente una manzana después de que "
            "desaparece de su campo visual (FOV 150px). "
            "La manzana se mueve del centro al rincón en el tick 100."
        ),
        "max_ticks": max_ticks,
        "collect_interval": 5,
        "environment": {
            "world_width": 800,
            "world_height": 600,
            "initial_objects": [
                {"type": "apple",  "position": POS_A},
                {"type": "water",  "position": [700, 500]},
                {"type": "bed",    "position": [700, 100]},
            ]
        },
        "population": {
            "baby": 1,
            "caregiver": 0,
            "peer": 0,
            "stranger": 0
        },
        "scheduled_events": [
            {
                "tick": HIDE_TICK,
                "action": "move_object",
                "target_type": "apple",
                "new_position": POS_B
            }
        ]
    })
