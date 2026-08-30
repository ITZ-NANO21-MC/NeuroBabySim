import sys
import os
import unittest
import tempfile
import json
import pickle
import sqlite3

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.data_manager import DataManager

class TestDataManager(unittest.TestCase):
    """Pruebas unitarias para el motor de persistencia DataManager."""

    def setUp(self):
        """Se ejecuta antes de cada prueba. Crea un entorno aislado temporal."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dm = DataManager(save_dir=self.temp_dir.name, db_name="test_memory.db")
        self.agent_id = "TestBaby"

    def tearDown(self):
        """Se ejecuta al final de cada prueba. Limpia el entorno temporal."""
        self.temp_dir.cleanup()

    def test_json_save_load(self):
        """Prueba que el estado biológico se guarde y cargue intacto (JSON)."""
        original_state = {
            "age": 1500,
            "hunger": 0.5,
            "energy": 90.0,
            "state": "normal",
            "development_stage": "SENSORIMOTOR"
        }
        
        # Guardar
        self.dm.save_state_json(self.agent_id, original_state)
        
        # Cargar
        loaded_state = self.dm.load_state_json(self.agent_id)
        
        # Aserciones
        self.assertIsNotNone(loaded_state)
        self.assertEqual(loaded_state["age"], 1500)
        self.assertEqual(loaded_state["hunger"], 0.5)
        self.assertDictEqual(original_state, loaded_state)

    def test_pickle_save_load(self):
        """Prueba que estructuras matemáticas (diccionarios anidados) se preserven (Pickle)."""
        original_brain = {
            "q_table": {"state_1": [0.1, 0.5, -0.2], "state_2": [0.0, 1.0, 0.0]},
            "semantic_memory": "simulated_graph_object"
        }
        
        # Guardar
        self.dm.save_brain_pickle(self.agent_id, original_brain)
        
        # Cargar
        loaded_brain = self.dm.load_brain_pickle(self.agent_id)
        
        # Aserciones
        self.assertIsNotNone(loaded_brain)
        self.assertEqual(loaded_brain["q_table"]["state_1"][1], 0.5)
        self.assertEqual(loaded_brain["semantic_memory"], "simulated_graph_object")

    def test_sqlite_batch_insert(self):
        """Prueba la inserción y recuperación masiva de memoria episódica."""
        events_to_save = [
            {"tick": 1, "action": "eat", "object_id": "apple", "location": (10, 20), "emotion_context": "happy", "reward": 1.0},
            {"tick": 2, "action": "touch", "object_id": "fire", "location": (50, 50), "emotion_context": "pain", "reward": -1.0},
            {"tick": 3, "action": "sleep", "object_id": "bed", "location": (100, 100), "emotion_context": "rested", "reward": 0.5},
        ]
        
        # Guardar (simulando diccionarios como eventos)
        self.dm.save_episodic_events_batch(self.agent_id, events_to_save)
        
        # Cargar
        loaded_events = self.dm.load_episodic_events(self.agent_id, limit=10)
        
        # Aserciones
        self.assertEqual(len(loaded_events), 3)
        self.assertEqual(loaded_events[0]["tick"], 1)
        self.assertEqual(loaded_events[1]["type"], "touch")
        self.assertEqual(loaded_events[2]["reward"], 0.5)
        
        # Verificar otro agente que no tiene recuerdos
        empty_events = self.dm.load_episodic_events("OtherBaby")
        self.assertEqual(len(empty_events), 0)

    def test_corrupt_pickle_handling(self):
        """Prueba que el sistema no crashee al intentar leer un pickle corrupto, y que lo borre."""
        filepath = os.path.join(self.temp_dir.name, f"{self.agent_id}_brain.pkl")
        
        # Crear un archivo corrupto deliberadamente (texto en lugar de binario)
        with open(filepath, 'w') as f:
            f.write("Esto no es un pickle válido, es solo texto.")
            
        # Comprobar que existe antes de intentar cargar
        self.assertTrue(os.path.exists(filepath))
        
        # Cargar (debería fallar internamente, imprimir un error, devolver None y borrar el archivo)
        loaded_brain = self.dm.load_brain_pickle(self.agent_id)
        
        # Aserciones
        self.assertIsNone(loaded_brain)
        self.assertFalse(os.path.exists(filepath), "El archivo corrupto debió haber sido eliminado por seguridad.")

if __name__ == '__main__':
    unittest.main()
