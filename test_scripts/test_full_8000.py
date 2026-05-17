#!/usr/bin/env python
"""Headless 8000-tick simulation — Full Phase 3 + Phase 4 verification."""

import os, sys, time, json
import numpy as np
from datetime import datetime

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, '.')

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.population_manager import AgentPopulationManager

config = Config()
world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

# Objects
for i in range(20):
    world.add_object(ObjectType.APPLE, (50 + i * 40, 100 + (i % 5) * 100))
for i in range(5):
    world.add_object(ObjectType.WATER, (100 + i * 150, 50 + i * 120))
for i in range(5):
    world.add_object(ObjectType.BED, (200 + i * 120, 400 + i * 40))
for i in range(3):
    world.add_object(ObjectType.FIRE, (300 + i * 100, 200 + i * 150))

pop_config = {'baby': 1, 'caregiver': 1, 'peer': 1, 'stranger': 1}
pop_manager = AgentPopulationManager(world, pop_config)
pop_manager.initialize_population()
baby = pop_manager.get_main_baby()

print("=" * 70)
print("NeuroBabySim — 8000 Tick Full Verification (Phase 3 + Phase 4)")
print("=" * 70)
print(f"Population: {pop_config}")
print(f"Objects: {len(world.objects)}")

active_signals = []
start = time.time()
snapshots = []

print("\nRunning 8000 ticks...")

for tick in range(8000):
    world.update(0.1)
    alive = [a for a in pop_manager.agents if a.state.value != 'dead']
    active_signals = [s for s in active_signals if s.is_active(tick)]

    for agent in alive:
        world_objs = [{'type': obj.type, 'position': (obj.x, obj.y),
                      'properties': obj.properties} for obj in world.objects]
        others = [a for a in alive if a is not agent]

        if hasattr(agent, 'communication_system'):
            agent.communication_system.active_signals = active_signals.copy()

        perception = agent.perceive(world_objs, others)
        result = agent.choose_action(perception)
        action = result[0] if isinstance(result, tuple) else result

        if isinstance(agent, type(baby)):
            success, msg, reward = agent.execute_action(action, world, others)
        else:
            success, msg, reward = agent.execute_action(action, world)

    # Snapshot every 1000 ticks
    if tick > 0 and tick % 1000 == 0:
        elapsed = time.time() - start
        stats = baby.get_cognitive_statistics() if hasattr(baby, 'get_cognitive_statistics') else {}
        snap = {
            'tick': tick,
            'elapsed': f"{elapsed:.0f}s",
            'baby': {'hunger': baby.hunger, 'energy': baby.energy, 'state': baby.state.value},
            'stage': baby.development_tracker.current_stage.name,
            'alive': len(alive),
        }
        if 'metacognition' in stats:
            mc = stats['metacognition']
            snap['metacognition'] = {
                'strategy': mc.get('current_strategy', 'N/A'),
                'confidence': mc.get('confidence', {}).get('average_confidence', 0),
            }
        if 'theory_of_mind' in stats:
            tom = stats['theory_of_mind']
            snap['tom'] = {
                'beliefs': tom.get('beliefs', {}).get('total_attributed_beliefs', 0),
                'desires': tom.get('desires', {}).get('total_attributed_desires', 0),
                'knowledge': tom.get('knowledge', {}).get('total_facts_tracked', 0),
            }
        snapshots.append(snap)
        print(f"  Tick {tick}/{8000} ({elapsed:.0f}s) | "
              f"Alive: {len(alive)}/4 | "
              f"Baby: H={baby.hunger:.1f} E={baby.energy:.1f} | "
              f"Stage: {snap['stage']}")
        if 'metacognition' in snap:
            print(f"    Meta: strategy={snap['metacognition']['strategy']}, "
                  f"confidence={snap['metacognition']['confidence']:.2f}")
        if 'tom' in snap:
            print(f"    ToM: beliefs={snap['tom']['beliefs']}, "
                  f"desires={snap['tom']['desires']}, "
                  f"knowledge={snap['tom']['knowledge']}")

    for agent in alive:
        if hasattr(agent, 'communication_system'):
            agent.communication_system.update(tick)

elapsed = time.time() - start

# Final stats
final_stats = baby.get_cognitive_statistics() if hasattr(baby, 'get_cognitive_statistics') else {}
hunger_vals = [s['baby']['hunger'] for s in snapshots]
energy_vals = [s['baby']['energy'] for s in snapshots]

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)
print(f"\n⏱️  {elapsed:.0f}s | {8000/elapsed:.0f} ticks/sec")
print(f"\n🍼 Baby: alive {8000}/8000 ticks | Final: H={baby.hunger:.1f}, E={baby.energy:.1f}, "
      f"State={baby.state.value}")
print(f"   Stage: {baby.development_tracker.current_stage.name}")

if 'metacognition' in final_stats:
    mc = final_stats['metacognition']
    print(f"\n🧠 Metacognition:")
    print(f"   Current strategy: {mc.get('current_strategy', 'N/A')}")
    conf = mc.get('confidence', {})
    print(f"   Avg confidence: {conf.get('average_confidence', 0):.3f}")
    print(f"   Actions tracked: {conf.get('total_actions_tracked', 0)}")
    strat = mc.get('strategy', {})
    print(f"   Strategy distribution: {strat.get('strategy_distribution', {})}")

if 'theory_of_mind' in final_stats:
    tom = final_stats['theory_of_mind']
    print(f"\n🧩 Theory of Mind:")
    beliefs = tom.get('beliefs', {})
    print(f"   Beliefs attributed: {beliefs.get('total_attributed_beliefs', 0)}")
    desires = tom.get('desires', {})
    print(f"   Desires attributed: {desires.get('total_attributed_desires', 0)}")
    knowledge = tom.get('knowledge', {})
    print(f"   Knowledge facts tracked: {knowledge.get('total_facts_tracked', 0)}")

if 'social' in final_stats:
    social = final_stats['social']
    print(f"\n👥 Social:")
    print(f"   Imitation: {social.get('imitation', {}).get('total_imitations', 0)} events")
    print(f"   Communication: {social.get('communication', {}).get('active_signals_count', 0)} signals")

if 'emotional' in final_stats:
    emotional = final_stats['emotional']
    current = emotional.get('current_emotion', {})
    print(f"\n❤  Emotion: {current.get('primary_emotion', 'N/A')} "
          f"(intensity={current.get('intensity', 0):.2f})")

# Snapshots timeline
print(f"\n📊 Timeline:")
for s in snapshots:
    meta_str = f" strategy={s['metacognition']['strategy']}" if 'metacognition' in s else ""
    tom_str = f" beliefs={s['tom']['beliefs']}" if 'tom' in s else ""
    print(f"  Tick {s['tick']:>5}: H={s['baby']['hunger']:>5.1f} E={s['baby']['energy']:>5.1f} "
          f"Stage={s['stage']:<16}{meta_str}{tom_str}")

# Save
result = {
    'test': 'full_verification_8000_ticks',
    'ticks': 8000,
    'time_elapsed': elapsed,
    'baby_final': {'hunger': baby.hunger, 'energy': baby.energy,
                   'state': baby.state.value,
                   'stage': baby.development_tracker.current_stage.name},
    'metacognition': final_stats.get('metacognition', {}),
    'theory_of_mind': final_stats.get('theory_of_mind', {}),
    'social': final_stats.get('social', {}),
    'timeline': snapshots,
    'timestamp': datetime.now().isoformat(),
}

filename = f"full_verification_8000_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, 'w') as f:
    json.dump(result, f, indent=2, default=str)

print(f"\n💾 Results: {filename}")
print("=" * 70)

pygame.quit()
