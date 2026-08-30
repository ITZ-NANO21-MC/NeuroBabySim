# main_v3.py
"""NeuroBabySimulator V3 — Phase 3 + Phase 4: Multi-Agent Cognitive Research Platform.

Entrypoint para la simulacion con sistema multi-agente,
incluyendo BabyAgentV3 con sistemas cognitivos completos:
- Phase 2: Memory, perception, Q-learning, curiosity
- Phase 3: Social sensor, imitation, emotions, development, communication
- Phase 4: Metacognition (confidence, error monitoring, strategy, self-model)
           Theory of Mind (beliefs, desires, knowledge, false belief, perspective)
"""

import logging
import pygame
import sys
import time
import json
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%H:%M:%S'
)

from core.config import Config
from core.constants import ObjectType, SocialEventType
from world.environment import World
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3
from ui.simulation_view import SimulationView
from cognition.learning.cyclic_engine import CyclicEngine


class CognitiveLogger:
    """Logger especializado para eventos cognitivos y sociales."""

    def __init__(self):
        self.events = []
        self.max_events = 10000

    def log_cognitive_event(self, tick, agent, action, reward, decision_info):
        """Registra un evento cognitivo/social."""
        event = {
            'tick': tick,
            'agent_name': agent.name,
            'agent_role': getattr(agent, 'role', 'unknown'),
            'agent_age': agent.age,
            'action': action,
            'reward': reward,
            'decision_info': decision_info,
            'agent_state': {
                'hunger': agent.hunger,
                'energy': agent.energy,
                'state': agent.state.value if hasattr(agent.state, 'value') else str(agent.state),
            },
            'timestamp': time.time(),
        }

        self.events.append(event)

        if len(self.events) > self.max_events:
            self.events.pop(0)

    def save_to_file(self, filename):
        import pickle
        with open(filename, 'wb') as f:
            pickle.dump(self.events, f)


class NeuroBabySimulatorV3:
    """Simulador Phase 3: multi-agente con sistemas sociales."""

    def __init__(self, population_config=None, load_brain=None):
        self.config = Config()

        # Mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)

        # Poblacion de agentes
        self.population_config = population_config or {
            'baby': 1,
            'caregiver': 1,
            'peer': 1,
            'stranger': 0,
        }
        self.population_manager = AgentPopulationManager(self.world, self.population_config)
        self.population_manager.initialize_population()

        # Agente protagonista (para panel de informacion)
        self.baby = self.population_manager.get_main_baby()
        if self.baby is None:
            raise RuntimeError("No baby agent found in population")

        # === OPCIÓN A: Cargar cerebro de un universo independiente ===
        # Si se especifica --load_brain, el bebé adopta ese nombre para
        # que load_state() busque los archivos correctos (.pkl/.json).
        self.load_brain_name = load_brain
        if load_brain:
            self.baby.name = load_brain
            print(f"[System] Cargando cerebro del universo: {load_brain}")

        # --- V4 PREPARATION: Motor Cíclico ---
        self.cyclic_engine = None
        if hasattr(self.baby, "energy") and hasattr(self.baby, "q_table"):
            try:
                self.cyclic_engine = CyclicEngine(self.baby)
                print("[System] Motor Cíclico V4 inicializado correctamente.")
            except ValueError as e:
                print(f"[System] Error al inicializar Motor Cíclico: {e}")
                self.cyclic_engine = None

        # Vista con soporte multi-agente
        self.view = SimulationView(
            self.config, self.world, self.baby,
            population_manager=self.population_manager,
        )

        # Estado de simulacion
        self.running = True
        self.paused = False
        self.clock = pygame.time.Clock()
        self.tick_count = 0

        # Logger
        self.logger = CognitiveLogger()

        # Sprint 5: Buffer global de señales de comunicación
        self.active_signals = []

        # Estadisticas
        self.stats = {
            'total_ticks': 0,
            'simulation_time': 0.0,
            'agent_deaths': 0,
            'objects_added': 0,
            'cognitive_updates': 0,
            'memory_consolidations': 0,
            'learning_episodes': 0,
            'social_encounters': 0,
        }

        # Cargar cerebro si existe (Persistencia) — despues de inicializar stats y tick_count
        if hasattr(self.baby, 'load_state'):
            if self.baby.load_state():
                print(f"[System] Baby memory loaded. Age restored to: {self.baby.age}")
                self.tick_count = self.baby.age
                self.stats['total_ticks'] = self.baby.age

        print("=== Neuro Baby Simulator — Phase 3 + Phase 4 ===")
        print("Multi-Agent Cognitive Research Platform!")
        print(f"\nPopulation: {self.population_config}")
        print("\nFeatures:")
        print("  Phase 2: Memory (episodic/semantic/working), Q-learning, curiosity")
        print("  Phase 3: Social sensor, imitation, emotions, development, communication")
        print("  Phase 4: Metacognition, Theory of Mind (beliefs/desires/knowledge)")
        print("\nControls: M=cognitive panel, SPACE=pause, R=reset, ESC=quit")
        print("Wizard of Oz: Arrows=move caregiver, G=grab, D=drop, V=give to baby")

        # Iniciar Dashboard Web
        from ui.dashboard.app import start_dashboard_server
        self.dashboard_thread = start_dashboard_server(self.baby)

    def run(self):
        """Bucle principal de la simulacion multi-agente."""
        self._last_cog_update = 0

        while self.running:
            # Manejar eventos
            event_result = self.view.handle_events()
            self._handle_event_result(event_result)

            if not self.paused:
                current_time = time.time()
                delta_time = min(0.1, current_time - getattr(self, '_last_time', current_time))
                self._last_time = current_time

                # Actualizar mundo
                self.world.update(delta_time)

                # Actualizar todos los agentes
                self._update_all_agents()

                # Eliminar agentes muertos periodicamente
                if self.tick_count % 60 == 0:
                    removed = self.population_manager.remove_dead_agents()
                    if removed:
                        self.stats['agent_deaths'] += len(removed)
                        logging.getLogger('Population').info(f"Removed agents: {removed}")

                # Loggear estadisticas periodicas
                if self.tick_count % 500 == 0 and self.tick_count > 0:
                    self._log_periodic_stats()

                self.tick_count += 1
                self.stats['total_ticks'] += 1

            # Renderizar
            self.view.render()

            # Controlar FPS
            self.clock.tick(self.config.TICK_RATE)

            # Actualizar titulo
            if self.tick_count % 30 == 0:
                fps = self.clock.get_fps()
                pop_stats = self.population_manager.get_population_statistics()
                social_encounters = self.population_manager.get_social_encounters(radius=150)

                pygame.display.set_caption(
                    f"Neuro Baby Simulator v3 - "
                    f"FPS: {fps:.1f} | "
                    f"Tick: {self.tick_count} | "
                    f"Agents: {pop_stats['total_agents']} | "
                    f"Encounters: {len(social_encounters)}"
                )

        # Finalizar
        pygame.quit()
        self._save_final_logs()
        sys.exit()

    def _update_all_agents(self):
        """Actualiza cada agente: percepcion, decision, accion."""
        # Obtener lista de agentes vivos
        alive_agents = [a for a in self.population_manager.agents
                        if a.state.value != 'dead']

        # Sprint 5: Actualizar buffer global de señales
        self._update_global_signals()

        for agent in alive_agents:
            # Percepcion del mundo
            # Convertir GameObject a formato dict (como lo espera V2 perception)
            world_objects = [{'type': obj.type, 'position': obj.get_position(),
                             'properties': obj.properties}
                            for obj in self.world.objects]
            other_agents = [a for a in alive_agents if a is not agent]

            # Sprint 5: Actualizar communication system del agente con señales globales
            if hasattr(agent, 'communication_system'):
                agent.communication_system.active_signals = self.active_signals.copy()

            # Percepcion (cada tipo de agente tiene su propio metodo)
            perception = agent.perceive(world_objects, other_agents)

            # Decision
            # --- V4 PREPARATION: Motor Cíclico ---
            if agent is self.baby and self.cyclic_engine is not None:
                # Exponer estado interno (diagnóstico)
                if self.tick_count % 100 == 0:
                    summary = self.cyclic_engine.potential_summary()
                    print(f"[V4] Tick {self.tick_count}: "
                          f"Energía Total={self.cyclic_engine.total_energy():.3f}, "
                          f"Q-estados={summary['q_table_size']}, "
                          f"Nodos semánticos={summary['semantic_nodes']}")

                # Por ahora usamos la decisión original (V3) mientras se implementan
                # las tareas 1.3 y 1.4. El motor ya está exponiendo el estado interno.
                result = agent.choose_action(perception)
            else:
                result = agent.choose_action(perception)
            # ----------------------
            # V2/V3 choose_action returns (action_str, decision_info); others return str
            if isinstance(result, tuple):
                action = result[0]
            else:
                action = result

            # Ejecucion
            # BabyAgentV3 y CaregiverAgent aceptan other_agents; otros agentes no
            if isinstance(agent, BabyAgentV3) or getattr(agent, 'role', '') == 'caregiver':
                success, action_msg, reward = agent.execute_action(action, self.world, other_agents)
            else:
                success, action_msg, reward = agent.execute_action(action, self.world)

            # Loggear evento del agente protagonista
            if agent is self.baby:
                decision_info = {
                    'action': action,
                    'nearby_agents': len(perception.get('social', [])),
                }
                self.logger.log_cognitive_event(
                    self.tick_count, agent, action, reward, decision_info
                )

                # Log teaching events from caregiver
                if hasattr(agent, 'social_logger') and hasattr(agent, 'social_perceptions'):
                    for sp in getattr(agent, 'social_perceptions', []):
                        if sp.role == 'caregiver' and getattr(agent, '_last_caregiver_action', None) != sp.last_action:
                            agent.social_logger.log_event(
                                event_type=SocialEventType.SOCIAL_TEACHING,
                                observer_name=agent.name,
                                model_name=sp.agent_id,
                                model_role='caregiver',
                                action=sp.last_action,
                                reward=0.0,
                                details={'teaching_demo': True}
                            )
                            agent._last_caregiver_action = sp.last_action

                # Actualizar mensaje de accion en UI
                full_msg = f"{agent.name}: {action_msg} (reward: {reward:.2f})"
                self.view.update_action_message(full_msg)

                # Actualizar sistemas cognitivos periodicamente
                if self.tick_count - getattr(self, '_last_cog_update', 0) >= 10:
                    if hasattr(agent, 'update_cognitive_systems'):
                        agent.update_cognitive_systems()
                    self._last_cog_update = self.tick_count
                    self.stats['cognitive_updates'] += 1

                # Consolidacion periodica
                if self.tick_count % 1000 == 0 and self.tick_count > 0:
                    if hasattr(agent, 'consolidate_memories'):
                        agent.consolidate_memories()
                    self.stats['memory_consolidations'] += 1

        # Contagio emocional entre agentes (cada 5 ticks)
        if self.tick_count % 5 == 0:
            self._apply_emotional_contagion(alive_agents)

        # Contar encuentros sociales para estadisticas
        if self.tick_count % 10 == 0:
            encounters = self.population_manager.get_social_encounters(radius=150)
            self.stats['social_encounters'] = len(encounters)

        # Sprint 5: Consolidar señales globales después de actualizar agentes
        self._collect_agent_signals()

    def _update_global_signals(self):
        """Actualiza buffer global de señales (limpia expiradas)."""
        # Limpiar señales expiradas
        self.active_signals = [
            s for s in self.active_signals
            if s.is_active(self.tick_count)
        ]

    def _collect_agent_signals(self):
        """Recoge señales emitidas por agentes y las agrega al buffer global."""
        for agent in self.population_manager.agents:
            if hasattr(agent, 'communication_system'):
                # Obtener señales nuevas del agente
                for signal in agent.communication_system.active_signals:
                    # Agregar si no está ya en el buffer global
                    if signal not in self.active_signals:
                        self.active_signals.append(signal)

    def _apply_emotional_contagion(self, alive_agents):
        """Aplica contagio emocional entre agentes cercanos."""
        for agent in alive_agents:
            if not hasattr(agent, 'apply_emotional_contagion'):
                continue
            others = [a for a in alive_agents if a is not agent]
            agent.apply_emotional_contagion(others)

    def _handle_event_result(self, result):
        """Procesa el resultado de los eventos."""
        if result is False:
            self.running = False
        elif result == "reset":
            self._reset_simulation()
        elif isinstance(result, tuple):
            if result[0] == "add_object":
                obj_type, position = result[1], result[2]
                self._add_object_by_type(obj_type, position)
            elif result[0] == "remove_object":
                position = result[1]
                self._remove_object_at(position)
            elif result[0] == "wizard":
                comando = result[1]
                caregivers = [a for a in self.population_manager.agents if getattr(a, 'role', '') == 'caregiver']
                if caregivers:
                    caregivers[0].set_wizard_command(comando)
        elif result == "toggle_cognitive":
            self.view.show_cognitive_panel = not self.view.show_cognitive_panel

    def _remove_object_at(self, position):
        """Elimina el objeto mas cercano a la posicion del raton."""
        nearby = self.world.get_nearby_objects(position, radius=20.0)
        if nearby:
            obj_to_remove = nearby[0]
            self.world.remove_object(obj_to_remove)
            logging.getLogger('Simulation').info(f"Removed object at {position}")

    def _add_object_by_type(self, obj_type_str, position):
        """Anade un objeto al mundo."""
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
            logging.getLogger('Simulation').info(f"Added {obj_type_str} at {position}")

    def _reset_simulation(self):
        """Reinicia la simulacion."""
        print("\n" + "=" * 50)
        print("RESETTING SIMULATION...")
        print(f"Final Stats - Ticks: {self.tick_count}, "
              f"Agents: {len(self.population_manager.agents)}, "
              f"Social Encounters: {self.stats['social_encounters']}")
        print("=" * 50 + "\n")

        # Reiniciar mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)

        # Reiniciar poblacion
        self.population_manager = AgentPopulationManager(self.world, self.population_config)
        self.population_manager.initialize_population()

        # Reiniciar referencia al bebe
        self.baby = self.population_manager.get_main_baby()
        if self.baby is None:
            raise RuntimeError("No baby agent found after reset")

        # Reiniciar vista
        self.view = SimulationView(
            self.config, self.world, self.baby,
            population_manager=self.population_manager,
        )

        # Reiniciar contadores
        self.tick_count = 0
        self.stats['total_ticks'] = 0
        self.stats['agent_deaths'] = 0

        log = logging.getLogger('Simulation')
        log.info("Simulation reset complete!")

    def _log_periodic_stats(self):
        """Loggear estadisticas periodicas."""
        log = logging.getLogger('Simulation')
        pop_stats = self.population_manager.get_population_statistics()
        encounters = self.population_manager.get_social_encounters(radius=150)

        log.info(f"=== Periodic Stats - Tick {self.tick_count} ===")
        log.info(f"Population: {pop_stats['total_agents']} agents "
              f"({', '.join(f'{r}:{c}' for r, c in pop_stats['by_role'].items())})")
        log.info(f"Social encounters: {len(encounters)}")

        if self.baby and hasattr(self.baby, 'get_cognitive_statistics'):
            stats = self.baby.get_cognitive_statistics()
            log.info(f"Baby: Age={stats['agent']['age']}, "
                  f"Hunger={stats['agent']['hunger']:.1f}, "
                  f"Energy={stats['agent']['energy']:.1f}")
            if 'social' in stats:
                log.info(f"Social: {stats['social']}")
            if 'metacognition' in stats:
                mc = stats['metacognition']
                log.info(f"Metacognition: strategy={mc.get('current_strategy', 'N/A')}, "
                      f"confidence={mc.get('confidence', {}).get('average_confidence', 0):.2f}")
            if 'theory_of_mind' in stats:
                tom = stats['theory_of_mind']
                log.info(f"Theory of Mind: beliefs={tom.get('beliefs', {}).get('total_attributed_beliefs', 0)}, "
                      f"knowledge={tom.get('knowledge', {}).get('total_facts_tracked', 0)}")

    def _save_final_logs(self):
        """Guardar logs finales."""
        # Guardar cerebro (Persistencia)
        if self.baby and hasattr(self.baby, 'save_state'):
            self.baby.save_state()

        pop_stats = self.population_manager.get_population_statistics()

        log_data = {
            'simulation_stats': self.stats,
            'population': pop_stats,
            'final_tick': self.tick_count,
            'timestamp': datetime.now().isoformat(),
        }

        if self.baby and hasattr(self.baby, 'get_cognitive_statistics'):
            log_data['baby_cognitive_stats'] = self.baby.get_cognitive_statistics()

        import os
        os.makedirs('logs', exist_ok=True)
        filename = f"logs/simulation_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(log_data, f, indent=2, default=str)

        logging.getLogger('Simulation').info(f"Logs saved to {filename}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="NeuroBabySim — Simulador Cognitivo Multi-Agente")
    parser.add_argument('--load_brain', type=str, default=None,
                        help='Nombre del cerebro a cargar (ej: Baby-Sim0, Baby-Sim3). '
                             'Generado por el ParallelRunner en modo headless.')
    args = parser.parse_args()

    # Configuracion de poblacion por defecto
    pop_config = {
        'baby': 1,
        'caregiver': 1,
        'peer': 1,
        'stranger': 1,
    }

    simulator = NeuroBabySimulatorV3(
        population_config=pop_config,
        load_brain=args.load_brain
    )
    try:
        simulator.run()
    except KeyboardInterrupt:
        logging.getLogger('Simulation').error("Simulation interrupted by user")
    finally:
        simulator._save_final_logs()
