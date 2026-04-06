# tests/test_survival_learning.py
"""Tests para verificar las correcciones de supervivencia y aprendizaje"""
import unittest
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Mock pygame antes de importar el agente
class MockPygame:
    pass
sys.modules['pygame'] = MockPygame()

class TestSurvivalRewards(unittest.TestCase):
    """Test del sistema de recompensas de supervivencia"""

    def test_hunger_critical_reward(self):
        """Verifica que el hambre crítica genera recompensas altas por comer"""
        from agents.baby_agent_v2 import BabyAgentV2
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Simular estado de hambre extrema
        agent.hunger = 90
        agent.energy = 50
        agent.previous_hunger = 90
        agent.previous_energy = 50
        
        # Test: comer exitosamente con hambre extrema
        reward = agent._calculate_reward('eat', True, "Ate an apple")
        self.assertGreater(reward, 10.0, 
            "Recompensa debería ser > 10 cuando se come con hambre extrema")
        
        # Test: intentar comer y fallar con hambre extrema
        reward = agent._calculate_reward('eat', False, "Failed to eat")
        self.assertLess(reward, -2.0,
            "Recompensa debería ser < -2 cuando fallas al comer con hambre extrema")
        
        # Test: vagar con hambre extrema
        reward = agent._calculate_reward('move_up', True, "Moving up")
        self.assertLess(reward, -0.5,
            "Recompensa debería ser negativa por vagar con hambre extrema")

    def test_energy_critical_reward(self):
        """Verifica que la energía crítica genera recompensas altas por descansar"""
        from agents.baby_agent_v2 import BabyAgentV2
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Simular estado de energía crítica
        agent.hunger = 30
        agent.energy = 10
        agent.previous_hunger = 30
        agent.previous_energy = 10
        
        # Test: descansar exitosamente con energía crítica
        reward = agent._calculate_reward('rest', True, "Resting")
        self.assertGreater(reward, 8.0,
            "Recompensa debería ser > 8 cuando descansas con energía crítica")
        
        # Test: moverse con energía crítica
        reward = agent._calculate_reward('move_up', True, "Moving up")
        self.assertLess(reward, -0.5,
            "Recompensa debería ser negativa por moverse con energía crítica")

    def test_hunger_improvement_bonus(self):
        """Verifica que reducir el hambre da bonificación"""
        from agents.baby_agent_v2 import BabyAgentV2
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Simular que comió (hambre bajó de 80 a 50)
        agent.hunger = 50
        agent.energy = 60
        agent.previous_hunger = 80
        agent.previous_energy = 60
        
        reward = agent._calculate_reward('eat', True, "Ate an apple")
        
        # Debería tener bonificación por reducción de hambre
        self.assertGreater(reward, 5.0,
            "Debería haber bonificación significativa por reducir hambre")

    def test_normal_state_rewards(self):
        """Verifica que en estado normal los rewards son balanceados"""
        from agents.baby_agent_v2 import BabyAgentV2
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Estado normal (ni hambre ni cansancio)
        agent.hunger = 40
        agent.energy = 60
        agent.previous_hunger = 40
        agent.previous_energy = 60
        
        # Test: comer en estado normal
        reward = agent._calculate_reward('eat', True, "Ate an apple")
        self.assertGreater(reward, 1.0,
            "Comer en estado normal debería dar recompensa positiva")
        
        # Test: explorar en estado normal
        reward = agent._calculate_reward('explore', True, "Exploring")
        self.assertGreaterEqual(reward, 0.0,
            "Explorar en estado normal debería ser neutro o positivo")


class TestExplorationDecay(unittest.TestCase):
    """Test del decaimiento de la tasa de exploración"""

    def test_exploration_rate_decays(self):
        """Verifica que la tasa de exploración decae con el tiempo"""
        from cognition.learning.reinforcement import QLearning
        
        ql = QLearning(
            state_size=10,
            action_space=['move_up', 'eat', 'rest'],
            exploration_rate=0.3
        )
        
        initial_rate = ql.exploration_rate
        
        # Simular muchas actualizaciones
        for _ in range(1000):
            ql._decay_exploration_rate()
        
        # Debería haber decaído
        self.assertLess(ql.exploration_rate, initial_rate,
            "La tasa de exploración debería decaer")
        
        # Pero no debería ser menor que el mínimo
        self.assertGreaterEqual(ql.exploration_rate, ql.min_exploration_rate,
            "La tasa no debería bajar del mínimo")

    def test_exploration_rate_params(self):
        """Verifica que los parámetros de decaimiento están configurados"""
        from cognition.learning.reinforcement import QLearning
        
        ql = QLearning(
            state_size=10,
            action_space=['move_up', 'eat', 'rest'],
            exploration_rate=0.3
        )
        
        self.assertTrue(hasattr(ql, 'exploration_decay_rate'))
        self.assertTrue(hasattr(ql, 'min_exploration_rate'))
        self.assertTrue(hasattr(ql, 'initial_exploration_rate'))
        self.assertEqual(ql.initial_exploration_rate, 0.3)
        self.assertEqual(ql.min_exploration_rate, 0.05)


class TestIntegratedSurvivalLearning(unittest.TestCase):
    """Test integrado de supervivencia y aprendizaje"""

    def test_agent_learns_to_eat_when_hungry(self):
        """Verifica que el agente aprende a comer cuando tiene hambre"""
        from agents.baby_agent_v2 import BabyAgentV2
        from cognition.learning.reinforcement import QLearning
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Simular estado con hambre extrema
        state_hungry = (9, 5, 0)  # hambre=90, energía=50, no crítico
        agent.hunger = 90
        agent.energy = 50
        agent.previous_hunger = 90
        agent.previous_energy = 50
        
        # Simular que come exitosamente
        action_idx = agent.q_learning.action_space.index('eat')
        reward = agent._calculate_reward('eat', True, "Ate an apple")
        
        # Verificar que la recompensa es alta
        self.assertGreater(reward, 10.0, 
            "La recompensa por comer con hambre extrema debería ser > 10")
        
        # Aprender de esta experiencia múltiples veces
        next_state = (5, 5, 0)  # hambre bajó a 50
        for _ in range(10):
            agent.q_learning.learn(state_hungry, action_idx, reward, next_state, done=False)
        
        # Verificar que el Q-value para 'eat' en estado de hambre es positivo
        q_value = agent.q_learning.q_table[str(state_hungry)][action_idx]
        self.assertGreater(q_value, 0.0,
            "Q-value para comer con hambre debería ser positivo después de aprender")

    def test_agent_learns_to_rest_when_tired(self):
        """Verifica que el agente aprende a descansar cuando está cansado"""
        from agents.baby_agent_v2 import BabyAgentV2
        
        agent = BabyAgentV2(100, 100, "TestAgent")
        
        # Simular estado con energía crítica
        state_tired = (3, 1, 0)  # hambre=30, energía=10, no crítico
        agent.hunger = 30
        agent.energy = 10
        agent.previous_hunger = 30
        agent.previous_energy = 10
        
        # Simular que descansa exitosamente
        action_idx = agent.q_learning.action_space.index('rest')
        reward = agent._calculate_reward('rest', True, "Resting")
        
        # Verificar que la recompensa es alta
        self.assertGreater(reward, 8.0,
            "La recompensa por descansar con energía crítica debería ser > 8")
        
        # Aprender de esta experiencia múltiples veces
        next_state = (3, 5, 0)  # energía subió a 50
        for _ in range(10):
            agent.q_learning.learn(state_tired, action_idx, reward, next_state, done=False)
        
        # Verificar que el Q-value para 'rest' en estado de cansancio es positivo
        q_value = agent.q_learning.q_table[str(state_tired)][action_idx]
        self.assertGreater(q_value, 0.0,
            "Q-value para descansar con energía crítica debería ser positivo después de aprender")


if __name__ == '__main__':
    unittest.main(verbosity=2)
