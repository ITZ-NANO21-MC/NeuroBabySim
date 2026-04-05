# tests/test_social_systems.py
"""Tests unitarios para los modulos sociales de Sprint 1 (Phase 3)."""

import unittest
import sys
import os

# Anadir directorio principal al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Mock de pygame antes de importar cualquier modulo que lo use
import unittest.mock as mock
sys.modules['pygame'] = mock.MagicMock()

from cognition.social.social_sensor import SocialSensor, SocialPerception
from agents.role_profiles import RoleProfile
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3
from agents.caregiver_agent import CaregiverAgent
from agents.peer_agent import PeerAgent
from agents.stranger_agent import StrangerAgent


# ------------------------------------------------------------------
# Mock del mundo para tests
# ------------------------------------------------------------------

class MockWorld:
    """Mock minimal del mundo para tests de agentes."""
    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        self.objects = []

    def is_position_valid(self, x, y, agent_size=None):
        return 0 <= x <= self.width and 0 <= y <= self.height

    def get_nearby_objects(self, position, radius):
        return []

    def remove_object(self, obj):
        pass


class MockAgent:
    """Mock de agente minimo para SocialSensor."""
    def __init__(self, name, role, x, y, hunger=30, energy=70, state='normal'):
        self.name = name
        self.role = role
        self.x = x
        self.y = y
        self.hunger = hunger
        self.energy = energy
        self.state = mock.MagicMock()
        self.state.value = state
        self._last_action_msg = "test_action"


# ------------------------------------------------------------------
# Tests: RoleProfile
# ------------------------------------------------------------------

class TestRoleProfile(unittest.TestCase):

    def test_baby_profile(self):
        profile = RoleProfile.baby()
        self.assertEqual(profile.role, 'baby')
        self.assertFalse(profile.imitation_enabled)
        self.assertGreater(profile.curiosity_weight, 0)

    def test_caregiver_profile(self):
        profile = RoleProfile.caregiver()
        self.assertEqual(profile.role, 'caregiver')
        self.assertGreater(profile.teaching_propensity, 0.5)
        self.assertAlmostEqual(profile.speed_multiplier, 1.2)

    def test_peer_profile(self):
        profile = RoleProfile.peer()
        self.assertEqual(profile.role, 'peer')
        self.assertTrue(profile.imitation_enabled)
        self.assertGreater(profile.social_boldness, 0.5)

    def test_stranger_profile(self):
        profile = RoleProfile.stranger()
        self.assertEqual(profile.role, 'stranger')
        self.assertAlmostEqual(profile.action_noise, 0.1)
        self.assertAlmostEqual(profile.social_boldness, 0.1)

    def test_to_dict(self):
        profile = RoleProfile.baby()
        d = profile.to_dict()
        self.assertIn('role', d)
        self.assertIn('curiosity_weight', d)


# ------------------------------------------------------------------
# Tests: SocialSensor
# ------------------------------------------------------------------

class TestSocialSensor(unittest.TestCase):

    def setUp(self):
        self.sensor = SocialSensor(detection_radius=200.0)
        self.agent_a = MockAgent('Baby-1', 'baby', 100, 100)
        self.agent_b = MockAgent('Caregiver-1', 'caregiver', 150, 100)  # distance=50
        self.agent_c = MockAgent('Peer-1', 'peer', 500, 500)           # distance ~565 (fuera)

    def test_detect_nearby_agents(self):
        perceptions = self.sensor.perceive_agents(
            (100, 100), [self.agent_a, self.agent_b, self.agent_c]
        )
        # agent_a is at same position -> distance=0
        # agent_b is 50px away -> within 200
        # agent_c is ~565px away -> outside 200
        self.assertEqual(len(perceptions), 2)  # a and b
        self.assertEqual(perceptions[0].agent_id, 'Baby-1')  # closest first
        self.assertEqual(perceptions[1].agent_id, 'Caregiver-1')

    def test_detect_no_agents(self):
        perceptions = self.sensor.perceive_agents((0, 0), [])
        self.assertEqual(len(perceptions), 0)

    def test_get_nearest_by_role(self):
        perceptions = self.sensor.perceive_agents(
            (100, 100), [self.agent_a, self.agent_b]
        )
        nearest_caregiver = self.sensor.get_nearest_agent(
            perceptions, role_filter='caregiver'
        )
        self.assertIsNotNone(nearest_caregiver)
        self.assertEqual(nearest_caregiver.role, 'caregiver')

    def test_get_agents_by_role(self):
        perceptions = self.sensor.perceive_agents(
            (100, 100), [self.agent_a, self.agent_b]
        )
        babies = self.sensor.get_agents_by_role(perceptions, 'baby')
        self.assertEqual(len(babies), 1)
        self.assertEqual(babies[0].role, 'baby')

    def test_statistics(self):
        stats = self.sensor.get_statistics()
        self.assertIn('detection_radius', stats)
        self.assertEqual(stats['detection_radius'], 200.0)


# ------------------------------------------------------------------
# Tests: Agent Creation
# ------------------------------------------------------------------

class TestAgentCreation(unittest.TestCase):

    def test_caregiver_creation(self):
        agent = CaregiverAgent(100, 100, "Caregiver-Test")
        self.assertEqual(agent.role, 'caregiver')
        self.assertEqual(agent.profile.role, 'caregiver')
        self.assertGreater(agent.profile.teaching_propensity, 0)

    def test_peer_creation(self):
        agent = PeerAgent(200, 200, "Peer-Test")
        self.assertEqual(agent.role, 'peer')
        self.assertTrue(agent.profile.imitation_enabled)

    def test_stranger_creation(self):
        agent = StrangerAgent(300, 300, "Stranger-Test")
        self.assertEqual(agent.role, 'stranger')
        self.assertGreater(agent.profile.action_noise, 0)

    def test_baby_v3_creation(self):
        agent = BabyAgentV3(100, 100, "BabyV3-Test")
        self.assertEqual(agent.role, 'baby')
        self.assertIsNotNone(agent.social_sensor)
        self.assertEqual(len(agent.observed_actions), 0)
        # Verify V2 cognitive systems are present
        self.assertIsNotNone(agent.episodic_memory)
        self.assertIsNotNone(agent.q_learning)


# ------------------------------------------------------------------
# Tests: PopulationManager
# ------------------------------------------------------------------

class TestPopulationManager(unittest.TestCase):

    def setUp(self):
        self.world = MockWorld()
        self.config = {
            'baby': 1,
            'caregiver': 1,
            'peer': 1,
            'stranger': 1,
        }
        self.manager = AgentPopulationManager(self.world, self.config)
        self.manager.initialize_population()

    def test_population_size(self):
        self.assertEqual(len(self.manager.agents), 4)

    def test_roles_present(self):
        roles = {getattr(a, 'role', None) for a in self.manager.agents}
        self.assertEqual(roles, {'baby', 'caregiver', 'peer', 'stranger'})

    def test_get_main_baby(self):
        baby = self.manager.get_main_baby()
        self.assertIsNotNone(baby)
        self.assertIsInstance(baby, BabyAgentV3)

    def test_get_agent_by_role(self):
        caregivers = self.manager.get_agent_by_role('caregiver')
        self.assertEqual(len(caregivers), 1)

    def test_get_others_for_agent(self):
        baby = self.manager.get_main_baby()
        others = self.manager.get_others_for_agent(baby)
        self.assertEqual(len(others), 3)

    def test_population_statistics(self):
        stats = self.manager.get_population_statistics()
        self.assertEqual(stats['total_agents'], 4)
        self.assertIn('baby', stats['by_role'])
        self.assertEqual(stats['by_role']['baby'], 1)

    def test_social_encounters(self):
        # Colocar agentes cercanos
        self.manager.agents[0].x, self.manager.agents[0].y = 100, 100
        self.manager.agents[1].x, self.manager.agents[1].y = 110, 100
        encounters = self.manager.get_social_encounters(radius=50)
        self.assertGreaterEqual(len(encounters), 1)

    def test_remove_dead_agents(self):
        # Marcar un agente como muerto (necesitamos mock el state.value correctamente)
        from core.constants import AgentState
        self.manager.agents[0].state = AgentState.DEAD
        removed = self.manager.remove_dead_agents()
        self.assertEqual(len(removed), 1)
        self.assertEqual(len(self.manager.agents), 3)


# ------------------------------------------------------------------
# Tests: BabyAgentV3 Social Perception
# ------------------------------------------------------------------

class TestBabyAgentV3Social(unittest.TestCase):

    def setUp(self):
        self.baby = BabyAgentV3(100, 100, "TestBaby")
        self.other1 = CaregiverAgent(120, 100, "TestCaregiver")
        self.other1._last_action_msg = "eat"
        self.other2 = PeerAgent(500, 500, "TestPeer")  # fuera de rango
        self.other2._last_action_msg = "explore"
        self.world = MockWorld()

    def test_perceive_social(self):
        world_objs = []
        other_agents = [self.other1, self.other2]
        perception = self.baby.perceive(world_objs, other_agents)

        self.assertIn('social', perception)
        # other1 esta a 20px (dentro de 200), other2 a ~565 (fuera)
        self.assertGreaterEqual(len(perception['social']), 1)

    def test_observed_actions_buffer(self):
        world_objs = []
        other_agents = [self.other1]
        self.baby.perceive(world_objs, other_agents)

        # other1 tiene _last_action_msg = "eat"
        self.assertGreater(len(self.baby.observed_actions), 0)
        obs = self.baby.observed_actions[0]
        self.assertEqual(obs['action'], 'eat')
        self.assertEqual(obs['model_role'], 'caregiver')

    def test_social_statistics(self):
        world_objs = []
        other_agents = [self.other1]
        self.baby.perceive(world_objs, other_agents)

        stats = self.baby.get_social_statistics()
        self.assertGreaterEqual(stats['nearby_agents'], 1)
        self.assertGreaterEqual(stats['observed_actions_count'], 1)

    def test_cognitive_stats_includes_social(self):
        stats = self.baby.get_cognitive_statistics()
        self.assertIn('social', stats)


# ------------------------------------------------------------------
# Integration: Multi-agent update cycle
# ------------------------------------------------------------------

class TestMultiAgentCycle(unittest.TestCase):
    """Verifica que el ciclo percepcion-decision-accion funciona para todos los roles."""

    def setUp(self):
        self.world = MockWorld()
        self.config = {'baby': 1, 'caregiver': 1, 'peer': 1, 'stranger': 1}
        self.manager = AgentPopulationManager(self.world, self.config)
        self.manager.initialize_population()

    def test_full_cycle_no_crash(self):
        """Ejecutar 100 ticks simulados sin crash."""
        for tick in range(100):
            alive = [a for a in self.manager.agents if a.state.value != 'dead']
            for agent in alive:
                others = [a for a in alive if a is not agent]
                perception = agent.perceive(self.world.objects, others)
                result = agent.choose_action(perception)
                # V2/V3 choose_action puede retornar tuple (action, info) o str
                if isinstance(result, tuple):
                    action = result[0]
                else:
                    action = result
                if isinstance(agent, BabyAgentV3):
                    agent.execute_action(action, self.world, others)
                else:
                    agent.execute_action(action, self.world)
        # Si llegamos aqui, no hubo crash
        self.assertTrue(True)


if __name__ == '__main__':
    unittest.main(verbosity=2)


# ==================================================================
# Sprint 2: Social Learning by Imitation Tests
# ==================================================================

class TestEpisodicMemoryVicarious(unittest.TestCase):
    """Tests para memoria episódica con flag vicario."""

    def setUp(self):
        from cognition.memory.episodic_memory import EpisodicMemory, MemoryEvent
        self.EpisodicMemory = EpisodicMemory
        self.MemoryEvent = MemoryEvent

    def test_memory_event_has_vicarious_flag(self):
        event = self.MemoryEvent(
            timestamp=1.0,
            state_before={'hunger': 50},
            action='eat',
            reward=1.0,
            state_after={'hunger': 40},
            importance=1.0,
            is_vicarious=False
        )
        self.assertFalse(event.is_vicarious)

    def test_vicarious_event_importance(self):
        event = self.MemoryEvent(
            timestamp=1.0,
            state_before={'hunger': 50},
            action='eat',
            reward=0.3,  # Below 0.5 threshold, so no importance boost
            state_after={'hunger': 40},
            importance=1.0,
            is_vicarious=True
        )
        # Vicarious events have importance reduced to 80%
        self.assertLessEqual(event.importance, 1.0)

    def test_add_vicarious_memory(self):
        memory = self.EpisodicMemory(max_size=100)
        event = self.MemoryEvent(
            timestamp=1.0,
            state_before={'hunger': 50},
            action='eat',
            reward=1.0,
            state_after={'hunger': 40},
            is_vicarious=True
        )
        memory.add(event)
        self.assertEqual(len(memory.memories), 1)
        self.assertTrue(memory.memories[0].is_vicarious)

    def test_to_dict_includes_vicarious(self):
        event = self.MemoryEvent(
            timestamp=1.0,
            state_before={'hunger': 50},
            action='eat',
            reward=1.0,
            state_after={'hunger': 40},
            is_vicarious=True
        )
        d = event.to_dict()
        self.assertIn('is_vicarious', d)
        self.assertTrue(d['is_vicarious'])


class TestImitationLearner(unittest.TestCase):
    """Tests para el modulo de aprendizaje por imitacion."""

    def setUp(self):
        from cognition.social.imitation_learner import ImitationLearner
        self.learner = ImitationLearner(agent_role='baby')

    def test_initialization(self):
        self.assertEqual(self.learner.agent_role, 'baby')
        self.assertEqual(len(self.learner.observations), 0)
        self.assertEqual(self.learner.imitation_count, 0)

    def test_add_observation(self):
        self.learner.add_observation('caregiver', 'eat', 1.0)
        self.assertEqual(len(self.learner.observations), 1)
        self.assertEqual(self.learner.observations[0]['model_role'], 'caregiver')
        self.assertEqual(self.learner.observations[0]['action'], 'eat')

    def test_imitation_value_formula(self):
        """Test: imitation_value = reward × trust × consistency"""
        # Agregar observaciones consistentes
        for _ in range(5):
            self.learner.add_observation('caregiver', 'eat', 1.0)

        imitation_value = self.learner.calculate_imitation_value('caregiver', 'eat')
        
        # trust[caregiver] = 1.0, consistency = 1.0 (5/5 exitosas), avg_reward = 1.0
        # imitation_value = 1.0 * 1.0 * 1.0 = 1.0
        self.assertGreater(imitation_value, 0.5)

    def test_trust_affects_imitation(self):
        """Caregiver should have higher trust than stranger."""
        for _ in range(3):
            self.learner.add_observation('caregiver', 'eat', 1.0)
            self.learner.add_observation('stranger', 'eat', 1.0)

        caregiver_value = self.learner.calculate_imitation_value('caregiver', 'eat')
        stranger_value = self.learner.calculate_imitation_value('stranger', 'eat')

        self.assertGreater(caregiver_value, stranger_value)

    def test_consistency_calculation(self):
        """Actions with mixed rewards should have consistency < 1.0."""
        self.learner.add_observation('caregiver', 'eat', 1.0)
        self.learner.add_observation('caregiver', 'eat', -0.5)
        self.learner.add_observation('caregiver', 'eat', 1.0)

        consistency = self.learner._get_action_consistency('eat')
        # 2 éxitos de 3 intentos
        self.assertAlmostEqual(consistency, 2/3, places=2)

    def test_social_bonus_positive(self):
        """Social bonus should be positive for valuable imitations."""
        for _ in range(5):
            self.learner.add_observation('caregiver', 'eat', 1.0)

        bonus = self.learner.get_social_bonus('caregiver', 'eat')
        self.assertGreater(bonus, 0)

    def test_should_imitate_threshold(self):
        """Should imitate when value exceeds threshold."""
        for _ in range(5):
            self.learner.add_observation('caregiver', 'eat', 1.0)

        should = self.learner.should_imitate('caregiver', 'eat', threshold=0.2)
        self.assertTrue(should)

    def test_should_not_imitate_low_value(self):
        """Should not imitate when value is below threshold."""
        for _ in range(3):
            self.learner.add_observation('stranger', 'eat', -0.5)

        should = self.learner.should_imitate('stranger', 'eat', threshold=0.2)
        self.assertFalse(should)

    def test_record_imitation_result(self):
        self.learner.record_imitation_result('eat', 0.8)
        self.assertEqual(self.learner.imitation_count, 1)
        self.assertEqual(len(self.learner.imitation_rewards), 1)

    def test_update_trust(self):
        initial_trust = self.learner.get_model_trust('caregiver')
        self.learner.update_trust('caregiver', -0.2)
        new_trust = self.learner.get_model_trust('caregiver')
        self.assertAlmostEqual(new_trust, initial_trust - 0.2, places=2)

    def test_trust_bounds(self):
        self.learner.update_trust('caregiver', -2.0)  # Should clamp to 0
        self.assertGreaterEqual(self.learner.get_model_trust('caregiver'), 0.0)
        
        self.learner.update_trust('stranger', 2.0)  # Should clamp to 1
        self.assertLessEqual(self.learner.get_model_trust('stranger'), 1.0)

    def test_statistics(self):
        self.learner.add_observation('caregiver', 'eat', 1.0)
        self.learner.record_imitation_result('eat', 0.8)

        stats = self.learner.get_statistics()
        self.assertIn('total_observations', stats)
        self.assertIn('imitation_count', stats)
        self.assertIn('trust_by_role', stats)

    def test_max_observations_limit(self):
        """Observations should be limited to max_observations."""
        for i in range(600):
            self.learner.add_observation('caregiver', f'action_{i}', 0.5)
        
        self.assertLessEqual(len(self.learner.observations), self.learner.max_observations)


class TestSocialLearningLogger(unittest.TestCase):
    """Tests para el logger de aprendizaje social."""

    def setUp(self):
        from cognition.social.social_learning_logger import SocialLearningLogger
        from core.constants import SocialEventType
        self.logger = SocialLearningLogger(max_events=100)
        self.SocialEventType = SocialEventType

    def test_log_observation_event(self):
        self.logger.log_event(
            event_type=self.SocialEventType.SOCIAL_OBSERVATION,
            observer_name='Baby',
            model_name='Caregiver',
            model_role='caregiver',
            action='eat',
            reward=0.0
        )
        self.assertEqual(len(self.logger.events), 1)
        self.assertEqual(self.logger.event_counts[self.SocialEventType.SOCIAL_OBSERVATION], 1)

    def test_log_imitation_event(self):
        self.logger.log_event(
            event_type=self.SocialEventType.SOCIAL_IMITATION,
            observer_name='Baby',
            model_name='Caregiver',
            model_role='caregiver',
            action='eat',
            reward=0.8
        )
        self.assertEqual(len(self.logger.imitation_results), 1)
        self.assertAlmostEqual(self.logger.imitation_results[0]['reward'], 0.8)

    def test_imitation_efficiency(self):
        # Agregar resultados de imitación
        for r in [0.5, 0.7, 0.8, -0.2, 0.9]:
            self.logger.log_event(
                event_type=self.SocialEventType.SOCIAL_IMITATION,
                observer_name='Baby',
                model_name='Caregiver',
                model_role='caregiver',
                action='eat',
                reward=r
            )

        eff = self.logger.get_imitation_efficiency()
        self.assertGreater(eff['total_imitations'], 0)
        self.assertGreater(eff['avg_reward'], 0)
        self.assertGreater(eff['success_rate'], 0.5)  # 4/5 positivas

    def test_learning_speed_comparison(self):
        # Agregar imitaciones tempranas (baja recompensa)
        for r in [0.1, 0.2, 0.15]:
            self.logger.log_event(
                event_type=self.SocialEventType.SOCIAL_IMITATION,
                observer_name='Baby',
                model_name='Caregiver',
                model_role='caregiver',
                action='eat',
                reward=r
            )

        # Agregar imitaciones tardías (alta recompensa)
        for r in [0.8, 0.9, 0.85]:
            self.logger.log_event(
                event_type=self.SocialEventType.SOCIAL_IMITATION,
                observer_name='Baby',
                model_name='Caregiver',
                model_role='caregiver',
                action='eat',
                reward=r
            )

        speed = self.logger.get_learning_speed_comparison()
        self.assertGreater(speed['learned_avg_reward'], speed['trial_and_error_avg_reward'])

    def test_max_events_limit(self):
        for i in range(150):
            self.logger.log_event(
                event_type=self.SocialEventType.SOCIAL_OBSERVATION,
                observer_name='Baby',
                model_name='Caregiver',
                model_role='caregiver',
                action=f'action_{i}',
                reward=0.5
            )
        
        self.assertLessEqual(len(self.logger.events), 100)

    def test_statistics_includes_all_metrics(self):
        self.logger.log_event(
            event_type=self.SocialEventType.SOCIAL_IMITATION,
            observer_name='Baby',
            model_name='Caregiver',
            model_role='caregiver',
            action='eat',
            reward=0.8
        )

        stats = self.logger.get_statistics()
        self.assertIn('event_counts', stats)
        self.assertIn('imitation_efficiency', stats)
        self.assertIn('learning_speed', stats)


class TestBabyAgentV3Imitation(unittest.TestCase):
    """Tests de integracion de imitacion en BabyAgentV3."""

    def setUp(self):
        self.baby = BabyAgentV3(100, 100, "TestBaby")
        self.world = MockWorld()
        self.caregiver = CaregiverAgent(120, 100, "TestCaregiver")
        self.caregiver._last_action_msg = 'eat'

    def test_imitation_learner_initialized(self):
        self.assertIsNotNone(self.baby.imitation_learner)
        self.assertEqual(self.baby.imitation_learner.agent_role, 'baby')

    def test_social_logger_initialized(self):
        self.assertIsNotNone(self.baby.social_logger)

    def test_perceive_adds_observations(self):
        """Perceive should register observations en imitation learner."""
        other_agents = [self.caregiver]
        perception = self.baby.perceive(self.world.objects, other_agents)

        self.assertGreater(len(self.baby.observed_actions), 0)
        self.assertGreater(len(self.baby.imitation_learner.observations), 0)

    def test_social_statistics_includes_imitation(self):
        other_agents = [self.caregiver]
        self.baby.perceive(self.world.objects, other_agents)

        stats = self.baby.get_social_statistics()
        self.assertIn('imitation', stats)
        self.assertIn('social_learning', stats)
