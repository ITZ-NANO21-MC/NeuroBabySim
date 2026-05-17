# experiments/designer.py
"""
ExperimentDesigner: Define y carga configuraciones de experimentos científicos.
"""

import json
import yaml
import os

class ExperimentConfig:
    def __init__(self, config_dict):
        self.experiment_id = config_dict.get("experiment_id", "default_experiment")
        self.name = config_dict.get("name", "Unnamed Experiment")
        self.description = config_dict.get("description", "")
        self.max_ticks = config_dict.get("max_ticks", 1000)
        
        # Opciones de mundo
        env = config_dict.get("environment", {})
        self.world_width = env.get("world_width", 800)
        self.world_height = env.get("world_height", 600)
        self.initial_objects = env.get("initial_objects", [])
        
        # Opciones de poblacion
        self.population = config_dict.get("population", {
            "baby": 1,
            "caregiver": 1,
            "peer": 0,
            "stranger": 0
        })
        
        # Eventos programados (ej. en el tick 500, ocultar objeto)
        self.scheduled_events = config_dict.get("scheduled_events", [])
        
        # Configuracion del DataCollector
        self.collect_interval = config_dict.get("collect_interval", 10)

class ExperimentDesigner:
    @staticmethod
    def load_from_file(filepath):
        """Detecta la extensión (.json o .yaml/.yml) y carga el experimento adecuadamente."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"El archivo de configuración {filepath} no existe.")
            
        ext = os.path.splitext(filepath)[1].lower()
        if ext == '.json':
            return ExperimentDesigner.load_from_json(filepath)
        elif ext in ['.yaml', '.yml']:
            return ExperimentDesigner.load_from_yaml(filepath)
        else:
            raise ValueError(f"Extensión de archivo no soportada: {ext}. Utiliza .json, .yaml o .yml")

    @staticmethod
    def load_from_json(filepath):
        """Carga un experimento desde un archivo JSON."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return ExperimentConfig(data)

    @staticmethod
    def load_from_yaml(filepath):
        """Carga un experimento desde un archivo YAML."""
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
        return ExperimentConfig(data)
        
    @staticmethod
    def save_template(filepath):
        """Guarda una plantilla básica (JSON o YAML según extensión) para crear nuevos experimentos."""
        template = {
            "experiment_id": "template_01",
            "name": "Plantilla de Experimento",
            "description": "Describe el objetivo científico aquí",
            "max_ticks": 2000,
            "collect_interval": 10,
            "environment": {
                "world_width": 800,
                "world_height": 600,
                "initial_objects": [
                    {"type": "apple", "position": [400, 300]}
                ]
            },
            "population": {
                "baby": 1,
                "caregiver": 1,
                "peer": 0,
                "stranger": 0
            },
            "scheduled_events": [
                {
                    "tick": 1000,
                    "action": "move_object",
                    "target_type": "apple",
                    "new_position": [100, 100]
                }
            ]
        }
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext in ['.yaml', '.yml']:
            with open(filepath, 'w', encoding='utf-8') as f:
                yaml.dump(template, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            print(f"[ExperimentDesigner] Plantilla YAML guardada en {filepath}")
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(template, f, indent=4, ensure_ascii=False)
            print(f"[ExperimentDesigner] Plantilla JSON guardada en {filepath}")
