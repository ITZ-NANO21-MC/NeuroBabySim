# runners/headless_runner.py
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import time
import uuid

from core.config import Config
from world.environment import World
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3
from core.constants import SocialEventType

class HeadlessSimulator:
    """
    Simulador que corre sin Pygame ni interfaz gráfica.
    Permite ejecutar simulaciones masivas y recolectar datos a la máxima velocidad de la CPU.
    """
    def __init__(self, population_config=None, sim_id=None, save_dir="saves", config_overrides=None):
        self.sim_id = sim_id or str(uuid.uuid4())[:8]
        self.db_name = f"memory_{self.sim_id}.db"
        self.save_dir = save_dir
        
        self.config = Config()
        if config_overrides:
            for k, v in config_overrides.items():
                setattr(self.config, k, v)
                
        self.world = World(Config.WORLD_WIDTH, Config.WORLD_HEIGHT)
        
        self.population_config = population_config or {
            'baby': 1,
            'caregiver': 1,
            'peer': 1,
            'stranger': 0,
        }
        self.population_manager = AgentPopulationManager(self.world, self.population_config)
        self.population_manager.initialize_population()
        
        self.baby = self.population_manager.get_main_baby()
        if self.baby is None:
            raise RuntimeError("No baby agent found in population")
            
        # === OPCIÓN A: Universos Independientes ===
        # Cada bebé recibe un nombre único basado en sim_id para que
        # sus archivos de cerebro (.pkl/.json) no colisionen entre procesos.
        self.baby_universe_name = f"Baby-Sim{self.sim_id}"
        self.baby.name = self.baby_universe_name
        
        # Inyectar el nombre de la base de datos y carpeta a todos los agentes para persistencia segura
        for agent in self.population_manager.agents:
            agent.db_name = self.db_name
            agent.save_dir = self.save_dir
            
        self.active_signals = []
        self.tick_count = 0
        self.stats = {
            'total_ticks': 0,
            'simulation_time': 0.0,
            'agent_deaths': 0,
            'social_encounters': 0,
        }

    def _update_global_signals(self):
        """Actualiza buffer global de señales (limpia expiradas y recoge nuevas)."""
        self.active_signals = [
            s for s in self.active_signals
            if s.is_active(self.tick_count)
        ]
        # Recoger señales emitidas por agentes
        for agent in self.population_manager.agents:
            if hasattr(agent, 'communication_system'):
                for signal in agent.communication_system.active_signals:
                    if signal not in self.active_signals:
                        self.active_signals.append(signal)

    def _apply_emotional_contagion(self, alive_agents):
        for agent in alive_agents:
            if not hasattr(agent, 'apply_emotional_contagion'):
                continue
            others = [a for a in alive_agents if a is not agent]
            agent.apply_emotional_contagion(others)

    def _update_all_agents(self):
        alive_agents = [a for a in self.population_manager.agents if a.state.name != 'DEAD']
        
        self._update_global_signals()

        for agent in alive_agents:
            world_objects = [{'type': obj.type, 'position': obj.get_position(),
                             'properties': obj.properties}
                            for obj in self.world.objects]
            other_agents = [a for a in alive_agents if a is not agent]

            if hasattr(agent, 'communication_system'):
                agent.communication_system.active_signals = self.active_signals.copy()

            perception = agent.perceive(world_objects, other_agents)

            result = agent.choose_action(perception)
            if isinstance(result, tuple):
                action = result[0]
            else:
                action = result

            if isinstance(agent, BabyAgentV3):
                success, action_msg, reward = agent.execute_action(action, self.world, other_agents)
            else:
                success, action_msg, reward = agent.execute_action(action, self.world)

            if hasattr(agent, 'update_internal_state'):
                agent.update_internal_state()

        self._apply_emotional_contagion(alive_agents)

    def run(self, max_ticks=1000):
        start_time = time.time()
        print(f"[Sim {self.sim_id}] Iniciando por {max_ticks} ticks. DB: {self.db_name}")
        
        while self.tick_count < max_ticks:
            delta_time = 0.1
            self.world.update(delta_time)
            self._update_all_agents()
            
            if self.tick_count % 60 == 0:
                removed = self.population_manager.remove_dead_agents()
                if removed:
                    self.stats['agent_deaths'] += len(removed)
                    
            if self.baby.state.name == 'DEAD':
                print(f"[Sim {self.sim_id}] El bebé murió prematuramente en el tick {self.tick_count}.")
                break
                
            self.tick_count += 1
            self.stats['total_ticks'] += 1
            
        # Forzar guardado al final
        if hasattr(self.baby, 'save_state'):
            self.baby.save_state()
            
        self.stats['simulation_time'] = time.time() - start_time
        print(f"[Sim {self.sim_id}] Finalizada en {self.stats['simulation_time']:.2f}s. Cerebro: {self.baby_universe_name}")
        
        return {
            'sim_id': self.sim_id,
            'baby_name': self.baby_universe_name,
            'db_name': self.db_name,
            'brain_files': {
                'pkl': f"{self.baby_universe_name}_brain.pkl",
                'json': f"{self.baby_universe_name}_state.json",
            },
            'stats': self.stats,
            'final_age': self.baby.age,
            'final_hunger': self.baby.hunger,
            'final_state': self.baby.state.name
        }
