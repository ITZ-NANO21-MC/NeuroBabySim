#!/usr/bin/env python
# test_v2_headless.py
"""Ejecuta BabyAgentV2 en modo headless para verificar correcciones."""
import sys
import os
import time
import json
import random
from datetime import datetime

# Agregar directorio raíz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock pygame ANTES de cualquier import que lo use
class MockPygame:
    class Rect:
        def __init__(self, x, y, w, h):
            self.x, self.y, self.w, self.h = x, y, w, h
            self.left = x
            self.top = y
            self.right = x + w
            self.bottom = y + h
        
        def colliderect(self, other):
            """Check if this rect collides with another rect."""
            return not (self.right < other.left or 
                       self.left > other.right or 
                       self.bottom < other.top or 
                       self.top > other.bottom)
    QUIT = 12
    KEYDOWN = 2
    MOUSEBUTTONDOWN = 4
    K_ESCAPE = 27
    K_SPACE = 32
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
            def circle(surface, color, center, radius): pass
            @staticmethod
            def rect(surface, color, rect): pass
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

# Importar módulos V2
import numpy as np
from core.config import Config
from core.constants import ObjectType, AgentState
from world.environment import World
from agents.baby_agent_v2 import BabyAgentV2

def run_v2_headless(max_ticks=3000, seed=42):
    """Ejecuta BabyAgentV2 headless y devuelve estadísticas."""
    if seed:
        random.seed(seed)
        np.random.seed(seed)

    print("=" * 70)
    print("NeuroBabySim V2 - Verificación Headless de Correcciones")
    print("=" * 70)

    # Configuración
    config = Config()
    world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

    # Añadir objetos abundantes
    for _ in range(50):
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

    # Crear agente V2
    baby = BabyAgentV2(
        x=config.WORLD_WIDTH // 2,
        y=config.WORLD_HEIGHT // 2,
        name="TestBaby-V2"
    )

    print(f"\nConfiguración:")
    print(f"  Mundo: {config.WORLD_WIDTH}x{config.WORLD_HEIGHT}")
    print(f"  Objetos: {len(world.objects)} (50 manzanas, 10 camas, 10 agua)")
    print(f"  Baby: {baby.name} en {baby.get_position()}")
    print(f"  Hambre inicial: {baby.hunger}")
    print(f"  Energía inicial: {baby.energy}")
    print(f"\nIniciando simulación por {max_ticks} ticks...\n")

    # Estadísticas
    stats = {
        'actions': {},
        'rewards': [],
        'hunger_history': [],
        'energy_history': [],
        'exploration_history': [],
        'success_eat': 0,
        'fail_eat': 0,
        'success_rest': 0,
        'fail_rest': 0,
    }

    start_time = time.time()

    # Bucle principal
    for tick in range(max_ticks):
        # Actualizar mundo (metabolismo del agente se llama en update_internal_state)
        world.update(0.016)
        baby.update_internal_state()  # Esto llama a metabolismo

        # Verificar si está muerto
        if baby.state.value == 'dead':
            print(f"⚠️ Baby murió en tick {tick}")
            break

        # Percepción
        world_objects = [{'type': obj.type, 'position': obj.get_position(),
                        'properties': obj.properties}
                       for obj in world.objects]
        perception = baby.perceive(world_objects)

        # Decisión
        action, decision_info = baby.choose_action(perception)

        # Ejecución
        success, msg, reward = baby.execute_action(action, world)

        # Stats
        stats['actions'][action] = stats['actions'].get(action, 0) + 1
        stats['rewards'].append(reward)
        stats['hunger_history'].append(baby.hunger)
        stats['energy_history'].append(baby.energy)
        stats['exploration_history'].append(baby.q_learning.exploration_rate)

        if action == 'eat':
            if success:
                stats['success_eat'] += 1
            else:
                stats['fail_eat'] += 1
        elif action == 'rest':
            if success:
                stats['success_rest'] += 1
            else:
                stats['fail_rest'] += 1

        # Actualizar sistemas cognitivos
        if tick % 10 == 0:
            baby.update_cognitive_systems()

        # Consolidación
        if tick % 1000 == 0 and tick > 0:
            baby.consolidate_memories()

        # Progreso
        if tick % 500 == 0:
            elapsed = time.time() - start_time
            print(f"Tick {tick:4d}/{max_ticks} ({elapsed:5.1f}s) | "
                  f"Hambre: {baby.hunger:5.1f} | Energía: {baby.energy:5.1f} | "
                  f"Estado: {baby.state.value:8s} | "
                  f"Exploración: {baby.q_learning.exploration_rate:.3f}")

    # Estadísticas finales
    elapsed = time.time() - start_time
    survived = baby.state.value != 'dead'

    print("\n" + "=" * 70)
    print("ESTADÍSTICAS FINALES")
    print("=" * 70)

    print(f"\n--- Estado Final ---")
    print(f"Edad: {baby.age}")
    print(f"Hambre: {baby.hunger:.1f}")
    print(f"Energía: {baby.energy:.1f}")
    print(f"Estado: {baby.state.value}")
    print(f"Sobrevivió: {'✅' if survived else '❌'}")

    # Acciones (top 10)
    print(f"\n--- Acciones (top 10) ---")
    sorted_actions = sorted(stats['actions'].items(), key=lambda x: x[1], reverse=True)
    for action, count in sorted_actions[:10]:
        print(f"  {action:15s}: {count:4d}")

    # Comer éxito/fracaso
    total_eat = stats['success_eat'] + stats['fail_eat']
    if total_eat > 0:
        eat_success_rate = stats['success_eat'] / total_eat
        print(f"\n--- Comer ---")
        print(f"  Exitosos: {stats['success_eat']}")
        print(f"  Fallidos: {stats['fail_eat']}")
        print(f"  Tasa éxito: {eat_success_rate:.1%}")

    # Recompensas
    if stats['rewards']:
        rewards = np.array(stats['rewards'])
        print(f"\n--- Recompensas ---")
        print(f"  Total: {rewards.sum():8.2f}")
        print(f"  Promedio: {rewards.mean():8.4f}")
        print(f"  Positivas: {np.sum(rewards > 0):4d} ({100*np.sum(rewards > 0)/len(rewards):.1f}%)")
        print(f"  Negativas: {np.sum(rewards < 0):4d} ({100*np.sum(rewards < 0)/len(rewards):.1f}%)")

    # Exploración
    if stats['exploration_history']:
        exp_rates = np.array(stats['exploration_history'])
        print(f"\n--- Tasa de Exploración ---")
        print(f"  Inicial: {exp_rates[0]:.3f}")
        print(f"  Final: {exp_rates[-1]:.3f}")
        print(f"  Promedio: {exp_rates.mean():.3f}")

    # Q-Learning
    q_stats = baby.q_learning.get_statistics()
    print(f"\n--- Q-Learning ---")
    print(f"  Q-table size: {q_stats['q_table_size']}")
    print(f"  Total updates: {q_stats['total_updates']}")
    print(f"  Exploration rate: {q_stats['exploration_rate']:.3f}")
    print(f"  Success rate: {q_stats['success_rate']:.3f}")
    print(f"  Convergence: {q_stats['convergence']:.3f}")
    print(f"  Total reward: {q_stats['total_reward']:.2f}")

    # Hambre y energía promedio
    hunger_arr = np.array(stats['hunger_history'])
    energy_arr = np.array(stats['energy_history'])
    print(f"\n--- Historial ---")
    print(f"  Hambre promedio: {hunger_arr.mean():.1f} (máx: {hunger_arr.max():.1f})")
    print(f"  Energía promedio: {energy_arr.mean():.1f} (mín: {energy_arr.min():.1f})")

    # Guardar resultados
    results = {
        'simulation_type': 'v2_headless_verification',
        'timestamp': datetime.now().isoformat(),
        'max_ticks': max_ticks,
        'elapsed_seconds': elapsed,
        'survived': survived,
        'baby_final_state': {
            'age': baby.age,
            'hunger': baby.hunger,
            'energy': baby.energy,
            'state': baby.state.value,
        },
        'actions': stats['actions'],
        'eat_success_rate': stats['success_eat'] / (stats['success_eat'] + stats['fail_eat']) if (stats['success_eat'] + stats['fail_eat']) > 0 else 0,
        'rewards': {
            'total': float(rewards.sum()),
            'avg': float(rewards.mean()),
            'positive_pct': float(np.sum(rewards > 0) / len(rewards)),
        },
        'exploration': {
            'initial': float(exp_rates[0]),
            'final': float(exp_rates[-1]),
            'avg': float(exp_rates.mean()),
        },
        'hunger_avg': float(hunger_arr.mean()),
        'hunger_max': float(hunger_arr.max()),
        'energy_avg': float(energy_arr.mean()),
        'energy_min': float(energy_arr.min()),
        'q_learning': q_stats,
    }

    filename = f"verification_v2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\n📄 Resultados guardados en: {filename}")

    # Verificación de correcciones
    print("\n" + "=" * 70)
    print("VERIFICACIÓN DE CORRECCIONES")
    print("=" * 70)

    checks = []

    # 1. Supervivencia
    if survived:
        checks.append(("✅ Supervivencia", "Sobrevivió los {max_ticks} ticks"))
    else:
        checks.append(("❌ Supervivencia", f"Murió en algún momento"))

    # 2. Exploración decae
    if exp_rates[-1] < exp_rates[0]:
        checks.append(("✅ Exploración decae", f"{exp_rates[0]:.3f} → {exp_rates[-1]:.3f}"))
    else:
        checks.append(("❌ Exploración fija", f"{exp_rates[0]:.3f} → {exp_rates[-1]:.3f}"))

    # 3. Success rate > 30%
    if q_stats['success_rate'] > 0.3:
        checks.append(("✅ Success rate", f"{q_stats['success_rate']:.1%} > 30%"))
    elif q_stats['success_rate'] > 0.1:
        checks.append(("⚠️ Success rate", f"{q_stats['success_rate']:.1%} (mejorable)"))
    else:
        checks.append(("❌ Success rate bajo", f"{q_stats['success_rate']:.1%} < 10%"))

    # 4. Hambre promedio controlada
    if hunger_arr.mean() < 70:
        checks.append(("✅ Hambre promedio", f"{hunger_arr.mean():.1f} < 70"))
    else:
        checks.append(("❌ Hambre alta", f"{hunger_arr.mean():.1f} >= 70"))

    # 5. Hambre máxima
    if hunger_arr.max() < 100:
        checks.append(("✅ Hambre máxima controlada", f"{hunger_arr.max():.1f} < 100"))
    else:
        checks.append(("⚠️ Hambre llegó a 100", "El agente llegó al máximo de hambre"))

    # 6. Recompensas positivas > 40%
    pos_pct = np.sum(rewards > 0) / len(rewards)
    if pos_pct > 0.4:
        checks.append(("✅ Recompensas+", f"{pos_pct:.1%} > 40%"))
    else:
        checks.append(("⚠️ Pocas recompensas+", f"{pos_pct:.1%} < 40%"))

    # 7. Tasa de éxito al comer
    total_eat = stats['success_eat'] + stats['fail_eat']
    if total_eat > 0:
        eat_rate = stats['success_eat'] / total_eat
        if eat_rate > 0.5:
            checks.append(("✅ Comer exitoso", f"{eat_rate:.1%}"))
        else:
            checks.append(("❌ Comer fallido", f"{eat_rate:.1%} de éxito"))

    for label, result in checks:
        print(f"  {label}: {result}")

    print("=" * 70)

    return results

if __name__ == '__main__':
    try:
        results = run_v2_headless(max_ticks=3000, seed=42)
    except KeyboardInterrupt:
        print("\n\n⚠️ Simulación interrumpida")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
