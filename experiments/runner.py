# experiments/runner.py
"""
ExperimentRunner: Ejecuta un experimento configurado en modo headless.
"""

import time
import os
from datetime import datetime

from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.population_manager import AgentPopulationManager
from experiments.data_collector import DataCollector

class ExperimentRunner:
    def __init__(self, config):
        """Inicializa el runner con un objeto ExperimentConfig."""
        self.exp_config = config
        self.sim_config = Config()
        
        # Opcional: ajustar parametros del config global si es necesario
        self.sim_config.WORLD_WIDTH = config.world_width
        self.sim_config.WORLD_HEIGHT = config.world_height
        
        # Mundo y Poblacion
        self.world = World(self.sim_config.WORLD_WIDTH, self.sim_config.WORLD_HEIGHT)
        self.population_manager = AgentPopulationManager(self.world, config.population)
        self.population_manager.initialize_population()
        
        # Objetos Iniciales
        self._setup_initial_objects()
        
        # Recolector de Datos
        self.data_collector = DataCollector(
            target_agent_name="Baby-1", 
            collect_interval=config.collect_interval
        )
        
    def _setup_initial_objects(self):
        """Coloca los objetos iniciales segun la configuracion."""
        type_map = {
            'apple': ObjectType.APPLE,
            'fire': ObjectType.FIRE,
            'bed': ObjectType.BED,
            'water': ObjectType.WATER,
            'tree': ObjectType.TREE,
            'rock': ObjectType.ROCK,
        }
        
        for obj in self.exp_config.initial_objects:
            obj_type = type_map.get(obj.get("type"))
            position = tuple(obj.get("position", [400, 300]))
            if obj_type:
                self.world.add_object(obj_type, position)
                
    def _handle_scheduled_events(self, tick):
        """Ejecuta eventos programados para un tick especifico."""
        for event in self.exp_config.scheduled_events:
            if event.get("tick") == tick:
                action = event.get("action")
                print(f"[ExperimentRunner] Tick {tick}: Ejecutando evento -> {action}")
                
                if action == "add_object":
                    obj_type_str = event.get("target_type")
                    position = tuple(event.get("position", [400, 300]))
                    
                    type_map = {
                        'apple': ObjectType.APPLE,
                        'fire': ObjectType.FIRE,
                        'bed': ObjectType.BED,
                        'water': ObjectType.WATER,
                        'tree': ObjectType.TREE,
                        'rock': ObjectType.ROCK,
                    }
                    obj_type = type_map.get(obj_type_str)
                    if obj_type:
                        self.world.add_object(obj_type, position)
                        
                elif action == "move_object":
                    # Mueve el primer objeto de ese tipo que encuentre
                    obj_type_str = event.get("target_type")
                    new_pos = tuple(event.get("new_position", [100, 100]))
                    type_map = { 'apple': ObjectType.APPLE, 'fire': ObjectType.FIRE, 'bed': ObjectType.BED, 'water': ObjectType.WATER, 'tree': ObjectType.TREE, 'rock': ObjectType.ROCK }
                    target_type = type_map.get(obj_type_str)
                    
                    if target_type:
                        for obj in self.world.objects:
                            if obj.type == target_type:
                                obj.x, obj.y = new_pos
                                break # Solo mueve uno

    def run(self):
        """Ejecuta el experimento completo."""
        print(f"\n=============================================")
        print(f"🚀 INICIANDO EXPERIMENTO: {self.exp_config.name}")
        print(f"=============================================")
        
        alive_agents = [a for a in self.population_manager.agents if a.state.value != 'dead']
        
        start_time = time.time()
        
        for tick in range(1, self.exp_config.max_ticks + 1):
            # 1. Update World (Delta time dummy for headless)
            self.world.update(0.1)
            
            # 2. Manejar eventos programados (Ej. esconder la manzana)
            self._handle_scheduled_events(tick)
            
            # 3. Update Agents
            for agent in alive_agents:
                if agent.state.value == 'dead':
                    continue
                    
                world_objects = [{'type': obj.type, 'position': obj.get_position(), 'properties': obj.properties}
                                for obj in self.world.objects]
                other_agents = [a for a in alive_agents if a is not agent]
                
                # Perceive, Decide, Execute
                perception = agent.perceive(world_objects, other_agents)
                result = agent.choose_action(perception)
                action = result[0] if isinstance(result, tuple) else result
                
                # Ejecucion adaptada a BabyAgentV3 u otros
                if hasattr(agent, "update_cognitive_systems"): # BabyAgentV3/V2
                    if hasattr(agent, "social_sensor"):
                        agent.execute_action(action, self.world, other_agents)
                    else:
                        agent.execute_action(action, self.world)
                        
                    # Actualizacion de sistemas internos (metacognicion, etc.)
                    if tick % 10 == 0:
                        agent.update_cognitive_systems()
                        
                    # Consolidacion de memoria (cada 1000 ticks)
                    if tick % 1000 == 0:
                        agent.consolidate_memories()
                else:
                    agent.execute_action(action, self.world)
            
            # 4. Recolectar datos
            self.data_collector.collect(tick, alive_agents)
            
            # 5. Progreso por consola
            if tick % (self.exp_config.max_ticks // 10) == 0:
                print(f"Progreso: {tick}/{self.exp_config.max_ticks} ticks ({(tick/self.exp_config.max_ticks)*100:.0f}%)")
                
        end_time = time.time()
        print(f"\n✅ Experimento Completado en {end_time - start_time:.2f} segundos.")
        
        # 6. Exportar Resultados
        os.makedirs("logs/experiments", exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"logs/experiments/{self.exp_config.experiment_id}_{timestamp}.json"
        
        self.data_collector.export_to_json(filename)
        return filename
