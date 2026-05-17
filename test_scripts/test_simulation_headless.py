#!/usr/bin/env python
# test_simulation_headless.py
"""Ejecuta la simulación en modo headless para verificar correcciones."""
import sys
import os
import time
import json
from datetime import datetime

# Agregar directorio raíz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock pygame ANTES de cualquier import que lo use
class MockPygame:
    class Rect:
        def __init__(self, x, y, w, h):
            self.x, self.y, self.w, self.h = x, y, w, h
    QUIT = 12
    KEYDOWN = 2
    MOUSEBUTTONDOWN = 4
    K_ESCAPE = 27
    K_SPACE = 32
    K_r = 114
    K_m = 109
    K_d = 100
    K_c = 99
    K_f = 102
    K_b = 98
    K_w = 119
    K_t = 116
    K_k = 107
    @staticmethod
    def time():
        class Clock:
            def tick(self, fps): return 60
            def get_fps(self): return 60.0
        return Clock()
    @staticmethod
    def init(): pass
    @staticmethod
    def display():
        class Display:
            @staticmethod
            def set_mode(size): return None
            @staticmethod
            def set_caption(title): pass
            @staticmethod
            def get_surface(): return None
        return Display()
    @staticmethod
    def font():
        class Font:
            @staticmethod
            def SysFont(name, size): return None
            @staticmethod
            def get_fonts(): return []
        return Font()
    @staticmethod
    def draw():
        class Draw:
            @staticmethod
            def circle(surface, color, center, radius): pass
            @staticmethod
            def rect(surface, color, rect): pass
            @staticmethod
            def line(surface, color, start, end, width=1): pass
        return Draw()
    @staticmethod
    def Surface(size): return None
    @staticmethod
    def Color(r, g, b, a=255): return (r, g, b, a)
    @staticmethod
    def event():
        class Event:
            @staticmethod
            def get(type=None): return []
            @staticmethod
            def pump(): pass
        return Event()
    @staticmethod
    def quit(): pass
    @staticmethod
    def mixer():
        class Mixer:
            @staticmethod
            def init(): pass
        return Mixer()

sys.modules['pygame'] = MockPygame

# Ahora importar los módulos de la simulación
from core.config import Config
from core.constants import ObjectType, AgentState
from world.environment import World
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3

def run_headless_simulation(max_ticks=2000, seed=None):
    """Ejecuta simulación headless y devuelve estadísticas."""
    import random
    if seed:
        random.seed(seed)

    print("=" * 60)
    print("NeuroBabySim - Prueba Headless de Correcciones")
    print("=" * 60)

    # Configuración
    config = Config()
    world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

    # Añadir objetos iniciales
    import numpy as np
    for _ in range(20):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.APPLE, (x, y))
    for _ in range(5):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.BED, (x, y))
    for _ in range(5):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.WATER, (x, y))

    # Población
    pop_config = {
        'baby': 1,
        'caregiver': 1,
        'peer': 1,
        'stranger': 0,
    }
    pop_manager = AgentPopulationManager(world, pop_config)
    pop_manager.initialize_population()

    baby = pop_manager.get_main_baby()
    if baby is None:
        raise RuntimeError("No baby agent found")

    print(f"\nPoblación: {pop_config}")
    print(f"Objetos: {len(world.objects)}")
    print(f"Baby: {baby.name} en {baby.get_position()}")
    print(f"\nIniciando simulación por {max_ticks} ticks...\n")

    # Estadísticas
    stats = {
        'total_ticks': 0,
        'agent_deaths': 0,
        'cognitive_updates': 0,
        'actions_taken': {},
        'rewards': [],
        'baby_survival_ticks': 0,
        'baby_hunger_history': [],
        'baby_energy_history': [],
        'baby_exploration_rate_history': [],
    }

    start_time = time.time()

    # Bucle principal
    for tick in range(max_ticks):
        # Actualizar mundo
        world.update(0.016)  # ~60fps delta

        # Obtener agentes vivos
        alive_agents = [a for a in pop_manager.agents if a.state.value != 'dead']

        for agent in alive_agents:
            # Percepción
            world_objects = [{'type': obj.type, 'position': obj.get_position(),
                            'properties': obj.properties}
                           for obj in world.objects]
            other_agents = [a for a in alive_agents if a is not agent]

            perception = agent.perceive(world_objects, other_agents)

            # Decisión
            result = agent.choose_action(perception)
            if isinstance(result, tuple):
                action = result[0]
            else:
                action = result

            # Ejecución
            if isinstance(agent, BabyAgentV3):
                success, action_msg, reward = agent.execute_action(action, world, other_agents)
            else:
                success, action_msg, reward = agent.execute_action(action, world)

            # Track actions
            stats['actions_taken'][action] = stats['actions_taken'].get(action, 0) + 1
            if agent is baby:
                stats['rewards'].append(reward)

            # Actualizar sistemas cognitivos (cada 10 ticks)
            if tick % 10 == 0 and hasattr(agent, 'update_cognitive_systems'):
                agent.update_cognitive_systems()
                if agent is baby:
                    stats['cognitive_updates'] += 1

        # Consolidación periódica
        if tick % 1000 == 0 and tick > 0:
            for agent in alive_agents:
                if hasattr(agent, 'consolidate_memories'):
                    agent.consolidate_memories()

        # Eliminar muertos cada 60 ticks
        if tick % 60 == 0:
            removed = pop_manager.remove_dead_agents()
            if removed:
                stats['agent_deaths'] += len(removed)

        # Track baby stats
        if baby.state.value != 'dead':
            stats['baby_survival_ticks'] += 1
            stats['baby_hunger_history'].append(baby.hunger)
            stats['baby_energy_history'].append(baby.energy)

            # Track exploration rate
            if hasattr(baby, 'q_learning'):
                stats['baby_exploration_rate_history'].append(
                    baby.q_learning.exploration_rate
                )

        stats['total_ticks'] = tick + 1

        # Progreso
        if tick % 500 == 0:
            elapsed = time.time() - start_time
            print(f"Tick {tick}/{max_ticks} ({elapsed:.1f}s) - "
                  f"Baby: hambre={baby.hunger:.1f}, energía={baby.energy:.1f}, "
                  f"estado={baby.state.value}")

    # Estadísticas finales
    elapsed = time.time() - start_time

    print("\n" + "=" * 60)
    print("ESTADÍSTICAS FINALES")
    print("=" * 60)

    # Baby final state
    print(f"\n--- Estado Final del Baby ---")
    print(f"Edad: {baby.age}")
    print(f"Hambre: {baby.hunger:.1f}")
    print(f"Energía: {baby.energy:.1f}")
    print(f"Estado: {baby.state.value}")
    print(f"Sobrevivió: {stats['baby_survival_ticks']}/{max_ticks} ticks ({100*stats['baby_survival_ticks']/max_ticks:.1f}%)")

    # Acciones
    print(f"\n--- Acciones Tomadas (top 10) ---")
    sorted_actions = sorted(stats['actions_taken'].items(), key=lambda x: x[1], reverse=True)
    for action, count in sorted_actions[:10]:
        print(f"  {action}: {count}")

    # Recompensas
    if stats['rewards']:
        import numpy as np
        rewards = np.array(stats['rewards'])
        print(f"\n--- Recompensas ---")
        print(f"Total: {rewards.sum():.2f}")
        print(f"Promedio: {rewards.mean():.4f}")
        print(f"Positivas: {np.sum(rewards > 0)} ({100*np.sum(rewards > 0)/len(rewards):.1f}%)")
        print(f"Negativas: {np.sum(rewards < 0)} ({100*np.sum(rewards < 0)/len(rewards):.1f}%)")

    # Exploración
    if stats['baby_exploration_rate_history']:
        import numpy as np
        exp_rates = np.array(stats['baby_exploration_rate_history'])
        print(f"\n--- Tasa de Exploración ---")
        print(f"Inicial: {exp_rates[0]:.3f}")
        print(f"Final: {exp_rates[-1]:.3f}")
        print(f"Promedio: {exp_rates.mean():.3f}")

    # Q-Learning stats
    if hasattr(baby, 'q_learning'):
        q_stats = baby.q_learning.get_statistics()
        print(f"\n--- Q-Learning ---")
        print(f"Q-table size: {q_stats['q_table_size']}")
        print(f"Total updates: {q_stats['total_updates']}")
        print(f"Exploration rate: {q_stats['exploration_rate']:.3f}")
        print(f"Success rate: {q_stats['success_rate']:.3f}")
        print(f"Convergence: {q_stats['convergence']:.3f}")
        print(f"Total reward: {q_stats['total_reward']:.2f}")

    # Guardar resultados
    results = {
        'simulation_type': 'headless_verification',
        'timestamp': datetime.now().isoformat(),
        'max_ticks': max_ticks,
        'elapsed_seconds': elapsed,
        'baby_final_state': {
            'age': baby.age,
            'hunger': baby.hunger,
            'energy': baby.energy,
            'state': baby.state.value,
            'survival_ticks': stats['baby_survival_ticks'],
            'survival_rate': stats['baby_survival_ticks'] / max_ticks,
        },
        'actions_taken': stats['actions_taken'],
        'rewards': {
            'total': float(np.array(stats['rewards']).sum()) if stats['rewards'] else 0,
            'avg': float(np.array(stats['rewards']).mean()) if stats['rewards'] else 0,
            'positive_pct': float(np.sum(np.array(stats['rewards']) > 0) / len(stats['rewards'])) if stats['rewards'] else 0,
        },
        'exploration_rate': {
            'initial': float(stats['baby_exploration_rate_history'][0]) if stats['baby_exploration_rate_history'] else 0,
            'final': float(stats['baby_exploration_rate_history'][-1]) if stats['baby_exploration_rate_history'] else 0,
            'avg': float(np.array(stats['baby_exploration_rate_history']).mean()) if stats['baby_exploration_rate_history'] else 0,
        },
        'q_learning': baby.q_learning.get_statistics() if hasattr(baby, 'q_learning') else {},
    }

    # Guardar a archivo
    filename = f"verification_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\n✅ Resultados guardados en: {filename}")
    print("=" * 60)

    return results

if __name__ == '__main__':
    try:
        results = run_headless_simulation(max_ticks=2000, seed=42)

        # Verificar correcciones
        print("\n" + "=" * 60)
        print("VERIFICACIÓN DE CORRECCIONES")
        print("=" * 60)

        baby = results['baby_final_state']
        qlearn = results['q_learning']
        exp = results['exploration_rate']
        rewards = results['rewards']

        checks = []

        # Check 1: Supervivencia
        survival_rate = baby['survival_rate']
        if survival_rate > 0.8:
            checks.append(("✅ Supervivencia", f"{survival_rate:.1%} > 80%"))
        elif survival_rate > 0.5:
            checks.append(("⚠️ Supervivencia", f"{survival_rate:.1%} (mejorable)"))
        else:
            checks.append(("❌ Supervivencia", f"{survival_rate:.1%} < 50%"))

        # Check 2: Hambre final controlada
        if baby['hunger'] < 70:
            checks.append(("✅ Hambre controlada", f"{baby['hunger']:.1f} < 70"))
        else:
            checks.append(("❌ Hambre alta", f"{baby['hunger']:.1f} >= 70"))

        # Check 3: Exploración decay
        if exp['final'] < exp['initial']:
            checks.append(("✅ Exploración decae", f"{exp['initial']:.3f} → {exp['final']:.3f}"))
        else:
            checks.append(("❌ Exploración fija", f"{exp['initial']:.3f} → {exp['final']:.3f}"))

        # Check 4: Success rate
        if qlearn.get('success_rate', 0) > 0.3:
            checks.append(("✅ Success rate", f"{qlearn['success_rate']:.1%} > 30%"))
        elif qlearn.get('success_rate', 0) > 0.1:
            checks.append(("⚠️ Success rate", f"{qlearn['success_rate']:.1%} (mejorable)"))
        else:
            checks.append(("❌ Success rate bajo", f"{qlearn['success_rate']:.1%} < 10%"))

        # Check 5: Recompensas positivas
        if rewards['positive_pct'] > 0.4:
            checks.append(("✅ Recompensas+", f"{rewards['positive_pct']:.1%} > 40%"))
        else:
            checks.append(("❌ Pocas recompensas+", f"{rewards['positive_pct']:.1%} < 40%"))

        for label, result in checks:
            print(f"{label}: {result}")

        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n⚠️ Simulación interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
