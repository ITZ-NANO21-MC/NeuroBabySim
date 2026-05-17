#!/usr/bin/env python
"""Headless 3500-tick simulation — Sprint 8 (Theory of Mind) verification."""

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
from agents.baby_agent_v3 import BabyAgentV3

config = Config()
world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

# Add objects
for i in range(15):
    world.add_object(ObjectType.APPLE, (50 + i * 50, 100 + (i % 4) * 120))
for i in range(4):
    world.add_object(ObjectType.WATER, (100 + i * 180, 50 + i * 140))
for i in range(4):
    world.add_object(ObjectType.BED, (200 + i * 140, 400 + i * 50))
for i in range(2):
    world.add_object(ObjectType.FIRE, (300 + i * 150, 250 + i * 100))

pop_config = {'baby': 1, 'caregiver': 1, 'peer': 1, 'stranger': 0}
pop_manager = AgentPopulationManager(world, pop_config)
pop_manager.initialize_population()
baby = pop_manager.get_main_baby()
caregiver = [a for a in pop_manager.agents if a.role == 'caregiver'][0]

print("=" * 70)
print("Sprint 8 Verification — 3500 Tick Simulation")
print("=" * 70)
print(f"Baby at ({baby.x:.0f}, {baby.y:.0f}), Caregiver at ({caregiver.x:.0f}, {caregiver.y:.0f})")
print(f"Baby stage: {baby.development_tracker.current_stage.name}")

metrics = {
    'ticks': 0, 'baby_alive_ticks': 0,
    'hunger': [], 'energy': [],
    'emotions': {}, 'stage_transitions': [],
    'beliefs_attributed': 0, 'desires_attributed': 0,
    'knowledge_facts': 0, 'false_beliefs_detected': 0,
    'confidence_avg': 0, 'strategy_distribution': {},
    'signals_emitted': 0, 'imitation_events': 0,
    'actions': {},
}

active_signals = []
start = time.time()

print("\nRunning 3500 ticks...")

for tick in range(3500):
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

        if isinstance(agent, BabyAgentV3):
            success, msg, reward = agent.execute_action(action, world, others)
        else:
            success, msg, reward = agent.execute_action(action, world)

        metrics['actions'][action] = metrics['actions'].get(action, 0) + 1

        if agent is baby:
            if baby.state.value != 'dead':
                metrics['baby_alive_ticks'] += 1
                metrics['hunger'].append(baby.hunger)
                metrics['energy'].append(baby.energy)
                em = baby.emotional_machine.state.primary_emotion.value
                metrics['emotions'][em] = metrics['emotions'].get(em, 0) + 1

            # ToM metrics
            if hasattr(baby, 'belief_attribution'):
                total_beliefs = sum(len(b) for b in baby.belief_attribution.attributed_beliefs.values())
                metrics['beliefs_attributed'] = total_beliefs
                metrics['desires_attributed'] = sum(len(d) for d in baby.desire_attribution.desires.values())
                metrics['knowledge_facts'] = sum(len(k) for k in baby.knowledge_tracker.agent_knowledge.values())

            # Confidence
            if tick % 100 == 0 and hasattr(baby, 'confidence_estimator'):
                metrics['confidence_avg'] = baby.confidence_estimator.get_average_confidence(baby.age)

            # Signals
            if hasattr(baby, 'communication_system'):
                metrics['signals_emitted'] += len(baby.communication_system.active_signals)

    if tick % 500 == 0 and tick > 0:
        elapsed = time.time() - start
        print(f"  Tick {tick}/{3500} ({elapsed:.0f}s) | "
              f"Baby: H={baby.hunger:.1f} E={baby.energy:.1f} | "
              f"Stage: {baby.development_tracker.current_stage.name} | "
              f"Beliefs: {metrics['beliefs_attributed']} | "
              f"Knowledge: {metrics['knowledge_facts']}")

    for agent in alive:
        if hasattr(agent, 'communication_system'):
            agent.communication_system.update(tick)

    metrics['ticks'] = tick + 1

elapsed = time.time() - start

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

avg_h = np.mean(metrics['hunger']) if metrics['hunger'] else 0
avg_e = np.mean(metrics['energy']) if metrics['energy'] else 0

print(f"\n⏱️  Time: {elapsed:.1f}s ({metrics['ticks']/elapsed:.0f} ticks/sec)")
print(f"\n🍼 Baby: alive {metrics['baby_alive_ticks']}/{metrics['ticks']} ticks")
print(f"   Hunger avg: {avg_h:.1f} | Energy avg: {avg_e:.1f}")
print(f"   Final: H={baby.hunger:.1f}, E={baby.energy:.1f}, State={baby.state.value}")

print(f"\n📈 Development: {baby.development_tracker.current_stage.name}")

print(f"\n🧠 Theory of Mind:")
print(f"   Beliefs attributed: {metrics['beliefs_attributed']}")
print(f"   Desires attributed: {metrics['desires_attributed']}")
print(f"   Knowledge facts tracked: {metrics['knowledge_facts']}")
if metrics['beliefs_attributed'] > 0:
    print(f"   ✅ ToM systems ACTIVE and tracking")
else:
    print(f"   ⚠️  No beliefs attributed (agents may be too far apart)")

print(f"\n😊 Emotions: {sorted(metrics['emotions'].items(), key=lambda x: -x[1])[:5]}")

print(f"\n🎯 Top actions:")
for a, c in sorted(metrics['actions'].items(), key=lambda x: -x[1])[:8]:
    print(f"   {a}: {c}")

# Save results
result = {
    'test': 'sprint8_verification_3500_ticks',
    'ticks': metrics['ticks'],
    'time_elapsed': elapsed,
    'baby': {
        'alive_ticks': metrics['baby_alive_ticks'],
        'avg_hunger': float(avg_h),
        'avg_energy': float(avg_e),
        'final_hunger': baby.hunger,
        'final_energy': baby.energy,
        'final_state': baby.state.value,
        'stage': baby.development_tracker.current_stage.name,
    },
    'theory_of_mind': {
        'beliefs_attributed': metrics['beliefs_attributed'],
        'desires_attributed': metrics['desires_attributed'],
        'knowledge_facts': metrics['knowledge_facts'],
    },
    'emotions': metrics['emotions'],
    'timestamp': datetime.now().isoformat(),
}

filename = f"sprint8_verification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, 'w') as f:
    json.dump(result, f, indent=2)

print(f"\n💾 Results: {filename}")
print("=" * 70)

pygame.quit()
