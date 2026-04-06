# tests/test_cognitive_systems.py
import unittest
import numpy as np
import sys
import os

# Añadir directorio principal al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cognition.memory.episodic_memory import EpisodicMemory, MemoryEvent
from cognition.memory.semantic_memory import SemanticMemory
from cognition.memory.working_memory import WorkingMemory
from cognition.learning.reinforcement import QLearning

class TestCognitiveSystems(unittest.TestCase):
    
    def test_episodic_memory_basic(self):
        """Test básico de memoria episódica"""
        memory = EpisodicMemory(max_size=100)
        
        # Crear evento de memoria
        event = MemoryEvent(
            timestamp=123.456,
            state_before={'hunger': 50, 'energy': 70},
            action='eat',
            reward=1.0,
            state_after={'hunger': 20, 'energy': 90}
        )
        
        # Añadir evento
        memory.add(event)
        
        # Verificar que se añadió
        self.assertEqual(len(memory.memories), 1)
        
        # Recuperar por estado similar
        similar = memory.retrieve_by_state({'hunger': 55, 'energy': 65})
        self.assertEqual(len(similar), 1)
        
        # Verificar estadísticas
        stats = memory.get_statistics()
        self.assertEqual(stats['count'], 1)
        self.assertGreater(stats['avg_importance'], 0)
    
    def test_semantic_memory_concepts(self):
        """Test de memoria semántica y conceptos"""
        memory = SemanticMemory()
        
        # Añadir concepto
        memory.add_concept('apple', {'is_food': True, 'color': 'red'})
        
        # Verificar que se añadió
        self.assertIn('apple', memory.graph)
        
        # Añadir relación
        memory.add_relation('apple', 'food', 'is_a', strength=0.9)
        
        # Consultar relaciones
        relations = memory.query('apple', 'is_a')
        self.assertEqual(len(relations), 1)
        self.assertEqual(relations[0]['concept'], 'food')
        
        # Buscar conceptos similares
        similar = memory.find_similar_concepts({'is_food': True})
        self.assertGreaterEqual(len(similar), 1)
    
    def test_working_memory_capacity(self):
        """Test de capacidad de memoria de trabajo"""
        wm = WorkingMemory(capacity=5)
        
        # Añadir ítems
        for i in range(7):
            wm.add(f'item_{i}', importance=i/10)
        
        # Verificar que no excede capacidad
        self.assertLessEqual(len(wm.slots), 5)
        
        # Actualizar y verificar decaimiento
        wm.update()
        contents = wm.get_contents()
        self.assertLessEqual(len(contents), 5)
    
    def test_q_learning_basic(self):
        """Test básico de Q-learning"""
        actions = ['left', 'right', 'up', 'down']
        q_learner = QLearning(state_size=4, action_space=actions)
        
        # Estado inicial
        state = (0, 0, 0, 0)
        
        # Elegir acción
        action_idx, action_str, is_exploration = q_learner.choose_action(state)
        
        # Verificar que la acción es válida
        self.assertIn(action_str, actions)
        
        # Aprender
        next_state = (0, 0, 1, 0)
        reward = 1.0
        delta = q_learner.learn(state, action_idx, reward, next_state, False)
        
        # Verificar que aprendió
        self.assertNotEqual(delta, 0)
        
        # Verificar estadísticas
        stats = q_learner.get_statistics()
        self.assertEqual(stats['total_updates'], 1)
    
    def test_curiosity_module(self):
        """Test del módulo de curiosidad"""
        from cognition.learning.curiosity import CuriosityModule
        
        curiosity = CuriosityModule()
        
        # Estado inicial
        state1 = {'hunger': 50, 'energy': 70}
        
        # Calcular novedad
        novelty1 = curiosity.calculate_novelty(state1)
        self.assertEqual(novelty1, 1.0)  # Debería ser completamente nuevo
        
        # Actualizar con estado
        reward1 = curiosity.update(state1, 0.5)
        self.assertGreater(reward1, 0)  # Debería dar recompensa por novedad
        
        # Mismo estado debería tener menor novedad
        novelty2 = curiosity.calculate_novelty(state1)
        self.assertLess(novelty2, novelty1)
        
        # Verificar estadísticas
        stats = curiosity.get_statistics()
        self.assertEqual(stats['unique_states'], 1)
    
    def test_integrated_agent(self):
        """Test de integración del agente completo"""
        from agents.baby_agent_v2 import BabyAgentV2
        from core.config import Config

        # Crear agente
        agent = BabyAgentV2(100, 100, "TestAgent")

        # Verificar que todos los sistemas se inicializaron
        self.assertIsNotNone(agent.episodic_memory)
        self.assertIsNotNone(agent.semantic_memory)
        self.assertIsNotNone(agent.working_memory)
        self.assertIsNotNone(agent.q_learning)
        self.assertIsNotNone(agent.curiosity_module)

        # Verificar estado inicial (usar valores de configuración)
        stats = agent.get_cognitive_statistics()
        self.assertEqual(stats['agent']['age'], 0)
        self.assertEqual(stats['agent']['hunger'], Config.AGENT_START_HUNGER)
        self.assertEqual(stats['agent']['energy'], Config.AGENT_START_ENERGY)

        # Verificar que hay conceptos innatos
        self.assertGreater(stats['semantic_memory']['total_concepts'], 0)

if __name__ == '__main__':
    unittest.main(verbosity=2)