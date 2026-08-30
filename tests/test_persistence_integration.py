import sys
import os
import unittest
import tempfile
import numpy as np

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.baby_agent_v3 import BabyAgentV3

class TestPersistenceIntegration(unittest.TestCase):
    """Pruebas de integración para comprobar que el cerebro del agente se guarda y carga intacto."""

    def setUp(self):
        """Prepara el entorno aislado temporal y los agentes."""
        self.temp_dir = tempfile.TemporaryDirectory()
        
        # Crear dos agentes en el mismo lugar
        self.agent1 = BabyAgentV3(0, 0, name="AgentTest_Source")
        self.agent2 = BabyAgentV3(0, 0, name="AgentTest_Dest")
        
        # Forzar a usar la carpeta temporal
        self.agent1.save_dir = self.temp_dir.name
        self.agent1.db_name = "test_integration.db"
        
        self.agent2.save_dir = self.temp_dir.name
        self.agent2.db_name = "test_integration.db"

    def tearDown(self):
        """Limpia el entorno temporal."""
        self.temp_dir.cleanup()

    def test_state_and_brain_restoration(self):
        """Prueba que los atributos, Q-Table y Grafo se transfieran exactamente iguales al cargar."""
        
        # 1. Modificar Agent1
        self.agent1.age = 555
        self.agent1.hunger = 0.8
        
        # Modificar Q-Table (simulando aprendizaje)
        # Aseguramos un tamaño que concuerde con el action_space, por convención de np.array
        dummy_q_values = np.zeros(len(self.agent1.q_learning.action_space))
        dummy_q_values[0] = 0.9
        dummy_q_values[-1] = -0.5
        self.agent1.q_learning.q_table['test_state_123'] = dummy_q_values
        
        # Modificar Grafo Semántico
        self.agent1.semantic_memory.graph.add_node("TEST_NODE", type="abstract")
        
        # 2. Guardar Agent1
        self.agent1.save_state()
        
        # 3. Cargar en Agent2
        # Engañamos al agent2 para que busque los archivos del agent1
        self.agent2.name = self.agent1.name
        success = self.agent2.load_state()
        
        # 4. Verificaciones
        self.assertTrue(success, "El load_state() debería devolver True si tuvo éxito.")
        self.assertEqual(self.agent2.age, 555, "La edad no se restauró correctamente.")
        self.assertAlmostEqual(self.agent2.hunger, 0.8, places=2, msg="El hambre no se restauró correctamente.")
        
        # Verificar Q-Table
        self.assertIn('test_state_123', self.agent2.q_learning.q_table, "El estado de prueba no está en la Q-table cargada.")
        loaded_q_values = self.agent2.q_learning.q_table['test_state_123']
        np.testing.assert_array_almost_equal(loaded_q_values, dummy_q_values, err_msg="Los valores de la Q-table no coinciden.")
        
        # Verificar Grafo
        self.assertTrue(self.agent2.semantic_memory.graph.has_node("TEST_NODE"), "El grafo semántico no restauró el nodo añadido.")

if __name__ == '__main__':
    unittest.main()
