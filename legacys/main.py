# main.py
import pygame
import sys
from core.config import Config
from core.constants import ObjectType
from world.environment import World
from neuro_baby_simulator.agents.legacys.baby_agent import BabyAgent
from ui.simulation_view import SimulationView

class NeuroBabySimulator:
    """Clase principal que coordina toda la simulación"""
    
    def __init__(self):
        # Configuración
        self.config = Config()
        
        # Mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)
        
        # Agente
        self.baby = BabyAgent(*self.config.AGENT_START_POSITION, "NeuroBaby-1")
        
        # Vista
        self.view = SimulationView(self.config, self.world, self.baby)
        
        # Estado de simulación
        self.running = True
        self.paused = False
        self.clock = pygame.time.Clock()
        self.tick_count = 0
        
        # Estadísticas
        self.stats = {
            'total_ticks': 0,
            'simulation_time': 0.0,
            'agent_deaths': 0,
            'objects_added': 0,
        }
        
        print("=== Neuro Baby Simulator - Phase 1 ===")
        print("Controls:")
        print("  SPACE: Pause/Resume")
        print("  R: Reset simulation")
        print("  D: Toggle debug view")
        print("  C: Add apple at cursor")
        print("  F: Add fire at cursor")
        print("  ESC: Quit")
        print("\nAgent starts with random behavior...")
    
    def run(self):
        """Bucle principal de la simulación"""
        while self.running:
            # Manejar eventos
            event_result = self.view.handle_events()
            self._handle_event_result(event_result)
            
            if not self.paused:
                # Actualizar simulación
                self._update()
                self.tick_count += 1
                self.stats['total_ticks'] += 1
            
            # Renderizar
            self.view.render()
            
            # Controlar FPS
            self.clock.tick(self.config.TICK_RATE)
            
            # Actualizar título con FPS
            if self.tick_count % 30 == 0:
                fps = self.clock.get_fps()
                pygame.display.set_caption(
                    f"Neuro Baby Simulator - FPS: {fps:.1f} | "
                    f"Tick: {self.tick_count} | "
                    f"Energy: {self.baby.energy:.1f}%"
                )
        
        pygame.quit()
        sys.exit()
    
    def _handle_event_result(self, result):
        """Procesa el resultado de los eventos"""
        if result is False:
            self.running = False
        elif result == "reset":
            self._reset_simulation()
        elif isinstance(result, tuple):
            if result[0] == "add_object":
                obj_type, position = result[1], result[2]
                self._add_object_by_type(obj_type, position)
    
    def _add_object_by_type(self, obj_type_str, position):
        """Añade un objeto al mundo basado en tipo string"""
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
            self.stats['objects_added'] += 1
            print(f"Added {obj_type_str} at {position}")
    
    def _update(self):
        """Actualiza la simulación por un tick"""
        # Actualizar mundo
        self.world.update()
        
        # Actualizar agente si está vivo
        if self.baby.state.value != "dead":
            success, action_msg = self.baby.update(self.world)
            self.view.update_action_message(action_msg)
            
            # Registrar si el agente murió
            if not success and "dead" in action_msg.lower():
                self.stats['agent_deaths'] += 1
                print(f"Agent died at tick {self.tick_count}")
        else:
            # Agente muerto - mostrar mensaje
            if self.tick_count % 60 == 0:  # Cada segundo aprox
                self.view.update_action_message("AGENT IS DEAD - Press R to reset")
    
    def _reset_simulation(self):
        """Reinicia la simulación a estado inicial"""
        print("\n" + "="*50)
        print("RESETTING SIMULATION...")
        print(f"Final Stats - Ticks: {self.tick_count}, "
              f"Apples Eaten: {self.baby.stats['apples_eaten']}, "
              f"Distance: {self.baby.stats['distance_traveled']:.1f}")
        print("="*50 + "\n")
        
        # Reiniciar mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)
        
        # Reiniciar agente
        self.baby = BabyAgent(*self.config.AGENT_START_POSITION, "NeuroBaby-1")
        
        # Reiniciar vista
        self.view = SimulationView(self.config, self.world, self.baby)
        
        # Reiniciar contadores
        self.tick_count = 0
        self.stats['total_ticks'] = 0
        self.stats['agent_deaths'] = 0
        
        print("Simulation reset complete!")
    
    def print_final_stats(self):
        """Imprime estadísticas finales al salir"""
        print("\n" + "="*50)
        print("FINAL SIMULATION STATISTICS")
        print("="*50)
        print(f"Total Ticks: {self.tick_count}")
        print(f"Simulation Time: {self.tick_count / self.config.TICK_RATE:.1f}s")
        print(f"Agent Deaths: {self.stats['agent_deaths']}")
        print(f"Objects Added: {self.stats['objects_added']}")
        print("\nAgent Statistics:")
        print(f"  Age: {self.baby.age} ticks")
        print(f"  Apples Eaten: {self.baby.stats['apples_eaten']}")
        print(f"  Steps Taken: {self.baby.stats['steps_taken']}")
        print(f"  Distance Traveled: {self.baby.stats['distance_traveled']:.1f}")
        print(f"  Times Cried: {self.baby.stats['times_cried']}")
        print(f"  Final Energy: {self.baby.energy:.1f}%")
        print(f"  Final Hunger: {self.baby.hunger:.1f}%")
        print("="*50)

if __name__ == "__main__":
    simulator = NeuroBabySimulator()
    try:
        simulator.run()
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    finally:
        simulator.print_final_stats()