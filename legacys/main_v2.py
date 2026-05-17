# main_v2.py
"""NeuroBabySimulator V2 — Phase 2 (single agent).
Kept for backward compatibility. Use main_v3.py for Phase 3 multi-agent."""

import pygame
import sys
import time
import json
from datetime import datetime

from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.baby_agent_v2 import BabyAgentV2
from ui.simulation_view import SimulationView


class CognitiveLogger:
    """Logger especializado para eventos cognitivos"""

    def __init__(self):
        self.events = []
        self.max_events = 10000

    def log_cognitive_event(self, tick, agent, action, reward, decision_info):
        """Registra un evento cognitivo"""
        event = {
            'tick': tick,
            'agent_age': agent.age,
            'action': action,
            'reward': reward,
            'decision_info': decision_info,
            'agent_state': {
                'hunger': agent.hunger,
                'energy': agent.energy,
                'state': agent.state.value
            },
            'timestamp': time.time()
        }

        self.events.append(event)

        # Limitar tamanio
        if len(self.events) > self.max_events:
            self.events.pop(0)

    def save_to_file(self, filename):
        """Guarda los logs a un archivo"""
        import pickle
        with open(filename, 'wb') as f:
            pickle.dump(self.events, f)


class NeuroBabySimulatorV2:
    """Simulador principal con sistemas cognitivos — Phase 2 (single agent)"""

    def __init__(self):
        # Configuracion
        self.config = Config()

        # Mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)

        # Agente mejorado
        self.baby = BabyAgentV2(*self.config.AGENT_START_POSITION, "NeuroBaby-1")

        # Vista
        self.view = SimulationView(self.config, self.world, self.baby)

        # Estado de simulacion
        self.running = True
        self.paused = False
        self.clock = pygame.time.Clock()
        self.tick_count = 0

        # Sistema de logging mejorado
        self.logger = CognitiveLogger()

        # Estadisticas avanzadas
        self.stats = {
            'total_ticks': 0,
            'simulation_time': 0.0,
            'agent_deaths': 0,
            'objects_added': 0,
            'cognitive_updates': 0,
            'memory_consolidations': 0,
            'learning_episodes': 0
        }

        print("=== Neuro Baby Simulator - Phase 2 ===")
        print("Cognitive Systems Activated!")
        print("\nNew Features:")
        print("  - Episodic Memory (experiences)")
        print("  - Semantic Memory (concepts)")
        print("  - Working Memory (attention)")
        print("  - Visual Perception (object recognition)")
        print("  - Interoception (internal sensations)")
        print("  - Q-learning (reinforcement learning)")
        print("  - Curiosity Module (exploration)")
        print("\nControls: Same as Phase 1 + M to toggle cognitive panel")

    def run(self):
        """Bucle principal de la simulacion"""
        last_cognitive_update = 0
        cognitive_update_interval = 10  # Actualizar cada 10 ticks

        while self.running:
            # Manejar eventos
            event_result = self.view.handle_events()
            self._handle_event_result(event_result)

            if not self.paused:
                # Actualizar tick
                current_time = time.time()
                delta_time = min(0.1, current_time - getattr(self, '_last_time', current_time))
                self._last_time = current_time

                # Actualizar mundo
                self.world.update(delta_time)

                # Actualizar agente si esta vivo
                if self.baby.state.value != "dead":
                    # Percepcion
                    world_objects = [{'type': obj.type, 'position': obj.get_position(),
                                     'properties': obj.properties}
                                    for obj in self.world.objects]
                    perception = self.baby.perceive(world_objects)

                    # Decision
                    action, decision_info = self.baby.choose_action(perception)

                    # Ejecucion
                    success, action_msg, reward = self.baby.execute_action(action, self.world)

                    # Actualizar vista
                    full_msg = f"{action}: {action_msg} (reward: {reward:.2f})"
                    self.view.update_action_message(full_msg)

                    # Loggear evento cognitivo
                    self.logger.log_cognitive_event(
                        self.tick_count,
                        self.baby,
                        action,
                        reward,
                        decision_info
                    )

                    # Actualizar sistemas cognitivos periodicamente
                    if self.tick_count - last_cognitive_update >= cognitive_update_interval:
                        self.baby.update_cognitive_systems()
                        last_cognitive_update = self.tick_count
                        self.stats['cognitive_updates'] += 1

                    # Consolidacion periodica de memoria
                    if self.tick_count % 1000 == 0 and self.tick_count > 0:
                        self.baby.consolidate_memories()
                        self.stats['memory_consolidations'] += 1
                        print(f"[System] Memory consolidated at tick {self.tick_count}")

                    # Loggear estadisticas periodicamente
                    if self.tick_count % 500 == 0:
                        self._log_periodic_stats()

                else:
                    # Agente muerto
                    if self.tick_count % 60 == 0:
                        self.view.update_action_message("AGENT IS DEAD - Press R to reset")

                self.tick_count += 1
                self.stats['total_ticks'] += 1

            # Renderizar
            self.view.render()

            # Controlar FPS
            self.clock.tick(self.config.TICK_RATE)

            # Actualizar titulo con mas informacion
            if self.tick_count % 30 == 0:
                fps = self.clock.get_fps()
                cognitive_stats = self.baby.get_cognitive_statistics()
                mem_count = cognitive_stats['episodic_memory']['count']
                q_size = cognitive_stats['q_learning']['q_table_size']

                pygame.display.set_caption(
                    f"Neuro Baby Simulator v2 - "
                    f"FPS: {fps:.1f} | "
                    f"Tick: {self.tick_count} | "
                    f"Memories: {mem_count} | "
                    f"Q-table: {q_size}"
                )

        # Finalizar
        pygame.quit()
        self._save_final_logs()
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
        elif result == "toggle_cognitive":
            self.view.show_cognitive_panel = not self.view.show_cognitive_panel

    def _add_object_by_type(self, obj_type_str, position):
        """Anade un objeto al mundo basado en tipo string"""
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

    def _reset_simulation(self):
        """Reinicia la simulacion a estado inicial"""
        print("\n" + "="*50)
        print("RESETTING SIMULATION...")
        print(f"Final Stats - Ticks: {self.tick_count}, "
              f"Apples Eaten: {self.baby.stats['apples_eaten']}, "
              f"Distance: {self.baby.stats['distance_traveled']:.1f}")
        print("="*50 + "\n")

        # Reiniciar mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)

        # Reiniciar agente
        self.baby = BabyAgentV2(*self.config.AGENT_START_POSITION, "NeuroBaby-2")

        # Reiniciar vista
        self.view = SimulationView(self.config, self.world, self.baby)

        # Reiniciar contadores
        self.tick_count = 0
        self.stats['total_ticks'] = 0
        self.stats['agent_deaths'] = 0

        print("Simulation reset complete!")


    def _log_periodic_stats(self):
        """Loggear estadisticas periodicas"""
        stats = self.baby.get_cognitive_statistics()

        print(f"\n=== Periodic Stats - Tick {self.tick_count} ===")
        print(f"Agent: Age={stats['agent']['age']}, "
              f"Hunger={stats['agent']['hunger']:.1f}, "
              f"Energy={stats['agent']['energy']:.1f}")

        print(f"Memory: Episodic={stats['episodic_memory']['count']}, "
              f"Semantic={stats['semantic_memory']['total_concepts']}, "
              f"Working={stats['working_memory']['slot_count']}")

        print(f"Learning: Q-table={stats['q_learning']['q_table_size']}, "
              f"Success={stats['q_learning']['success_rate']:.2f}, "
              f"Curiosity={stats['curiosity']['current_curiosity']:.2f}")

    def _save_final_logs(self):
        """Guardar logs finales"""
        # Guardar estadisticas cognitivas
        cognitive_stats = self.baby.get_cognitive_statistics()

        log_data = {
            'simulation_stats': self.stats,
            'agent_stats': cognitive_stats['agent'],
            'cognitive_stats': {k: v for k, v in cognitive_stats.items() if k != 'agent'},
            'final_tick': self.tick_count,
            'timestamp': datetime.now().isoformat()
        }

        # Guardar a archivo JSON
        import os
        os.makedirs('logs', exist_ok=True)
        filename = f"logs/simulation_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(log_data, f, indent=2, default=str)

        print(f"\nLogs saved to {filename}")


if __name__ == "__main__":
    simulator = NeuroBabySimulatorV2()
    try:
        simulator.run()
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    finally:
        simulator._save_final_logs()
