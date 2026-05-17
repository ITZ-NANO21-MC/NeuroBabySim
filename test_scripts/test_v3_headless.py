#!/usr/bin/env python
# test_v3_headless.py
"""Ejecuta BabyAgentV3 multi-agent en modo headless para verificar navegación."""
import sys
import os
import time
import json
import random
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock pygame
class MockPygame:
    class Rect:
        def __init__(self, x, y, w, h):
            self.x, self.y, self.w, self.h = x, y, w, h
            self.left, self.top = x, y
            self.right, self.bottom = x + w, y + h
        def colliderect(self, other):
            return not (self.right < other.left or self.left > other.right or 
                       self.bottom < other.top or self.top > other.bottom)
    QUIT, KEYDOWN, MOUSEBUTTONDOWN = 12, 2, 4
    K_ESCAPE, K_SPACE, K_r, K_m = 27, 32, 114, 109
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
        return Display()
    @staticmethod
    def font():
        class Font:
            @staticmethod
            def SysFont(name, size): return None
        return Font()
    @staticmethod
    def draw():
        class Draw:
            @staticmethod
            def circle(s, c, center, r): pass
            @staticmethod
            def rect(s, c, r): pass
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

import numpy as np
from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3

def run_v3_headless(max_ticks=2000, seed=42):
    """Ejecuta simulación V3 headless y devuelve estadísticas."""
    if seed:
        random.seed(seed)
        np.random.seed(seed)

    print("=" * 70)
    print("NeuroBabySim V3 - Verificación Headless de Navegación")
    print("=" * 70)

    config = Config()
    world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

    # Añadir objetos
    for _ in range(40):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.APPLE, (x, y))
    for _ in range(10):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.BED, (x, y))
    for _ in range(10):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.WATER, (x, y))
    for _ in range(5):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.FIRE, (x, y))
    for _ in range(8):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.TREE, (x, y))
    for _ in range(8):
        x = random.randint(50, config.WORLD_WIDTH - 50)
        y = random.randint(50, config.WORLD_HEIGHT - 50)
        world.add_object(ObjectType.ROCK, (x, y))

    # Población
    pop_config = {'baby': 1, 'caregiver': 1, 'peer': 1, 'stranger': 0}
    pop_manager = AgentPopulationManager(world, pop_config)
    pop_manager.initialize_population()

    baby = pop_manager.get_main_baby()
    if baby is None:
        raise RuntimeError("No baby agent found")

    print(f"\nPoblación: {pop_config}")
    print(f"Objetos: {len(world.objects)}")
    print(f"Baby: {baby.name} en {baby.get_position()}")
    print(f"Acciones V3 Q-learning: {baby.q_learning.action_space}")
    print(f"\nIniciando simulación por {max_ticks} ticks...\n")

    stats = {'actions': {}, 'rewards': [], 'baby_alive_ticks': 0}

    start_time = time.time()

    for tick in range(max_ticks):
        world.update(0.016)
        alive_agents = [a for a in pop_manager.agents if a.state.value != 'dead']

        for agent in alive_agents:
            world_objects = [{'type': obj.type, 'position': obj.get_position(),
                            'properties': obj.properties} for obj in world.objects]
            other_agents = [a for a in alive_agents if a is not agent]

            perception = agent.perceive(world_objects, other_agents)
            result = agent.choose_action(perception)
            action = result[0] if isinstance(result, tuple) else result

            if isinstance(agent, BabyAgentV3):
                success, msg, reward = agent.execute_action(action, world, other_agents)
            else:
                success, msg, reward = agent.execute_action(action, world)

            stats['actions'][action] = stats['actions'].get(action, 0) + 1
            if agent is baby:
                stats['rewards'].append(reward)

            if tick % 10 == 0 and hasattr(agent, 'update_cognitive_systems'):
                agent.update_cognitive_systems()

        if tick % 60 == 0:
            pop_manager.remove_dead_agents()

        if tick % 1000 == 0 and tick > 0:
            for agent in alive_agents:
                if hasattr(agent, 'consolidate_memories'):
                    agent.consolidate_memories()

        if baby.state.value != 'dead':
            stats['baby_alive_ticks'] += 1

        if tick % 500 == 0:
            elapsed = time.time() - start_time
            print(f"Tick {tick:4d}/{max_ticks} ({elapsed:5.1f}s) | "
                  f"Baby: H={baby.hunger:5.1f} E={baby.energy:5.1f} "
                  f"State={baby.state.value:8s}")

    elapsed = time.time() - start_time

    print("\n" + "=" * 70)
    print("ESTADÍSTICAS FINALES V3")
    print("=" * 70)

    print(f"\n--- Baby Final State ---")
    print(f"Age: {baby.age}")
    print(f"Hunger: {baby.hunger:.1f}")
    print(f"Energy: {baby.energy:.1f}")
    print(f"State: {baby.state.value}")
    print(f"Survived: {stats['baby_alive_ticks']}/{max_ticks} ({100*stats['baby_alive_ticks']/max_ticks:.1f}%)")

    # Acciones
    print(f"\n--- Acciones (top 15) ---")
    sorted_actions = sorted(stats['actions'].items(), key=lambda x: x[1], reverse=True)
    for action, count in sorted_actions[:15]:
        print(f"  {action:25s}: {count:4d}")

    # Navegación específicamente
    nav_actions = {k: v for k, v in stats['actions'].items() if 'navigate' in k.lower()}
    if nav_actions:
        print(f"\n--- Navegación ---")
        for action, count in sorted(nav_actions.items(), key=lambda x: x[1], reverse=True):
            print(f"  {action:25s}: {count:4d}")
    else:
        print(f"\n--- Navegación ---")
        print(f"  ❌ NO se usaron acciones de navegación")

    # Recompensas
    if stats['rewards']:
        rewards = np.array(stats['rewards'])
        print(f"\n--- Recompensas ---")
        print(f"  Total: {rewards.sum():8.2f}")
        print(f"  Promedio: {rewards.mean():8.4f}")
        print(f"  Positivas: {np.sum(rewards > 0):4d} ({100*np.sum(rewards > 0)/len(rewards):.1f}%)")
        print(f"  Negativas: {np.sum(rewards < 0):4d} ({100*np.sum(rewards < 0)/len(rewards):.1f}%)")

    # Q-Learning
    q_stats = baby.q_learning.get_statistics()
    print(f"\n--- Q-Learning ---")
    print(f"  Q-table size: {q_stats['q_table_size']}")
    print(f"  Total updates: {q_stats['total_updates']}")
    print(f"  Exploration rate: {q_stats['exploration_rate']:.3f}")
    print(f"  Success rate: {q_stats['success_rate']:.3f}")
    print(f"  Total reward: {q_stats['total_reward']:.2f}")

    # Verificación de navegación
    print(f"\n{'=' * 70}")
    print("VERIFICACIÓN DE NAVEGACIÓN V3")
    print(f"{'=' * 70}")

    nav_total = sum(nav_actions.values()) if nav_actions else 0
    total_actions = sum(stats['actions'].values())

    if nav_total > 0:
        print(f"  ✅ Navegación usada: {nav_total} veces ({100*nav_total/total_actions:.1f}%)")
        for action, count in sorted(nav_actions.items(), key=lambda x: x[1], reverse=True):
            print(f"     - {action}: {count}")
    else:
        print(f"  ❌ NO se usó navegación ({total_actions} acciones totales)")
        print(f"     Acciones del Q-learning: {baby.q_learning.action_space}")

    # Guardar
    results = {
        'type': 'v3_headless_verification',
        'timestamp': datetime.now().isoformat(),
        'max_ticks': max_ticks,
        'elapsed': elapsed,
        'baby_final': {'hunger': baby.hunger, 'energy': baby.energy, 'state': baby.state.value},
        'actions': stats['actions'],
        'navigation': nav_actions,
        'navigation_total': nav_total,
        'q_learning': q_stats,
    }
    filename = f"verification_v3_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n📄 Guardado en: {filename}")

    return results

if __name__ == '__main__':
    try:
        run_v3_headless(max_ticks=2000, seed=42)
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrumpido")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
