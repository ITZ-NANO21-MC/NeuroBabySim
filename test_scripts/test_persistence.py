# test_scripts/test_persistence.py
"""Test para validar el motor de persistencia del NeuroBaby."""

import unittest
import sys
import os
import time
from unittest.mock import MagicMock

# Evitar que Pygame falle en entornos sin display
sys.modules['pygame'] = MagicMock()

# Añadir el root del proyecto al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_manager import DataManager
from agents.baby_agent_v3 import BabyAgentV3
from cognition.social.developmental_stages import DevelopmentalStage
from cognition.memory.episodic_memory import MemoryEvent
from unittest.mock import patch

class TestPersistence(unittest.TestCase):
    def setUp(self):
        """Inicializa y limpia el entorno de guardado."""
        self.dm = DataManager(save_dir="saves_test")
        self.dm.clear_all_saves()
        
        # Interceptar DataManager.__init__ para forzar "saves_test"
        self.original_init = DataManager.__init__
        def patched_init(self_obj, save_dir="saves_test"):
            self.original_init(self_obj, save_dir)
        DataManager.__init__ = patched_init
        
    def test_persistence_full_lifecycle(self):
        """Valida que un agente puede guardar su cerebro y otro lo puede recuperar exacto."""
        # 1. Crear el agente original y simular aprendizaje
        agent1 = BabyAgentV3(x=100, y=100, name="TestBaby")
        
        # Simular desarrollo biológico
        agent1.age = 1500
        agent1.hunger = 85.5
        agent1.energy = 12.0
        agent1.development_tracker.current_stage = DevelopmentalStage.PREOPERATIONAL
        
        # Simular aprendizaje en la Q-Table
        mock_state = ((0.5, 0.5), 'explore')
        agent1.q_learning.q_table = {
            mock_state: 0.99,
            ((1.0, 0.0), 'eat'): 0.85
        }
        
        # Simular memoria semántica
        agent1.semantic_memory.add_concept('apple', {'is_food': True})
        agent1.semantic_memory.add_relation('apple', 'hunger', 'satisfies', 1.0)
        
        # Simular memoria episódica
        event1 = MemoryEvent(
            timestamp=time.time(),
            state_before={'hunger': 80.0},
            action='eat',
            reward=1.0,
            state_after={'hunger': 0.0},
            importance=1.5
        )
        event1.tick = 1450
        agent1.episodic_memory.memories.append(event1)
        
        # Modificamos temporalmente el manager del agente para usar el directorio de test
        # (Guardado de archivos usará el DataManager dentro de save_state que no sabe
        # del test, así que sobreescribimos la creación del DataManager mediante mock
        # o inyectando la ruta. Para simplificar, la clase usa "saves" por defecto.
        # Mejor cambiamos temporalmente el save_dir del agente o el DataManager).
        
        # 2. Guardar el estado
        agent1.save_state()
        
        # 3. Crear agente nuevo y cargar estado
        agent2 = BabyAgentV3(x=0, y=0, name="TestBaby")
        # Agent2 inicia con valores por defecto (edad=0, Q-table vacía, etapa REFLEX)
        self.assertEqual(agent2.age, 0)
        self.assertEqual(len(agent2.q_learning.q_table), 0)
        self.assertEqual(agent2.development_tracker.current_stage, DevelopmentalStage.REFLEX)
        
        # Realizamos la carga
        success = agent2.load_state()
        self.assertTrue(success, "El método load_state devolvió False")
        
        # 4. Validar aserciones biológicas
        self.assertEqual(agent2.age, 1500)
        self.assertAlmostEqual(agent2.hunger, 85.5)
        self.assertAlmostEqual(agent2.energy, 12.0)
        self.assertEqual(agent2.development_tracker.current_stage, DevelopmentalStage.PREOPERATIONAL)
        
        # Validar aserciones matemáticas (Q-Table)
        self.assertIn(mock_state, agent2.q_learning.q_table)
        self.assertEqual(agent2.q_learning.q_table[mock_state], 0.99)
        self.assertEqual(agent2.q_learning.q_table[((1.0, 0.0), 'eat')], 0.85)
        
        # Validar memoria semántica
        self.assertTrue(agent2.semantic_memory.graph.has_node('apple'))
        
        # Validar memoria episódica recuperada de SQLite
        self.assertEqual(len(agent2.episodic_memory.memories), 1)
        rec_event = agent2.episodic_memory.memories[0]
        self.assertEqual(rec_event.action, 'eat')
        self.assertEqual(rec_event.reward, 1.0)
        self.assertEqual(rec_event.tick, 1450)

    def tearDown(self):
        """Limpieza final."""
        DataManager.__init__ = self.original_init
        self.dm.clear_all_saves()

if __name__ == '__main__':
    unittest.main()
