#!/usr/bin/env python
"""Headless test script to run NeuroBabySimulator V3 for 6000 ticks with Sprint 5 communication analysis."""

import os
import sys
import time
import json
import numpy as np
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

# Set SDL to use dummy video driver (no display needed)
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame

from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.population_manager import AgentPopulationManager
from agents.baby_agent_v3 import BabyAgentV3


def run_headless_simulation(ticks=6000):
    """Run the simulation headlessly for specified number of ticks."""
    
    print("=" * 70)
    print("NeuroBabySim V3 - Sprint 5 Communication Test Run")
    print(f"Running {ticks} ticks with communication system...")
    print("=" * 70)
    
    # Initialize pygame (headless)
    pygame.init()
    pygame.display.init()
    
    # Create a tiny surface for dummy driver
    try:
        screen = pygame.display.set_mode((1, 1))
    except:
        print("Warning: Could not create display, continuing without display")
    
    config = Config()
    
    # Population config
    pop_config = {
        'baby': 1,
        'caregiver': 1,
        'peer': 1,
        'stranger': 1,
    }
    
    # Initialize world
    world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)
    
    # Initialize world with some objects for communication testing
    world.add_object(ObjectType.APPLE, (200, 200))
    world.add_object(ObjectType.APPLE, (400, 300))
    world.add_object(ObjectType.APPLE, (600, 400))
    world.add_object(ObjectType.WATER, (300, 500))
    world.add_object(ObjectType.BED, (500, 200))
    world.add_object(ObjectType.FIRE, (350, 350))  # Fire for danger signals
    world.add_object(ObjectType.FIRE, (650, 250))  # Another fire
    
    print(f"\nWorld objects added: apples, water, bed, 2 fires")
    
    # Initialize population
    pop_manager = AgentPopulationManager(world, pop_config)
    pop_manager.initialize_population()
    
    # Get main baby agent
    baby = pop_manager.get_main_baby()
    if baby is None:
        raise RuntimeError("No baby agent found")
    
    print(f"\nInitial Population:")
    for agent in pop_manager.agents:
        print(f"  - {agent.name} ({agent.role}): State={agent.state.value}")
    
    # Simulation state
    stats = {
        'total_ticks': 0,
        'actions_taken': 0,
        'agent_deaths': 0,
        'social_encounters': 0,
        'cognitive_updates': 0,
        'rewards_sum': 0.0,
        'actions_distribution': {},
        'communication_signals': {
            'emitted': 0,
            'received': 0,
            'by_type': {'food_here': 0, 'danger': 0, 'help': 0, 'play': 0},
            'emotion_inductions': {'fear': 0, 'curiosity': 0, 'joy': 0, 'sadness': 0, 'anger': 0},
        },
        'development_transitions': [],
        'baby_metrics': {
            'hunger_values': [],
            'energy_values': [],
            'emotions_observed': {},
        },
    }
    
    # Global signal buffer
    active_signals = []
    
    print(f"\nRunning simulation...")
    start_time = time.time()
    
    for tick in range(ticks):
        # Update world
        delta_time = 0.1
        world.update(delta_time)
        
        # Get alive agents
        alive_agents = [a for a in pop_manager.agents if a.state.value != 'dead']
        
        # Update global signal buffer (clear expired)
        active_signals = [s for s in active_signals if s.is_active(tick)]
        
        for agent in alive_agents:
            # Get world objects
            world_objects = [{'type': obj.type, 'position': obj.get_position(),
                             'properties': obj.properties}
                            for obj in world.objects]
            other_agents = [a for a in alive_agents if a is not agent]
            
            # Sprint 5: Update agent communication system with global signals
            if hasattr(agent, 'communication_system'):
                agent.communication_system.active_signals = active_signals.copy()
            
            # Perception
            perception = agent.perceive(world_objects, other_agents)
            
            # Choose action
            result = agent.choose_action(perception)
            if isinstance(result, tuple):
                action = result[0]
            else:
                action = result
            
            # Execute action
            if isinstance(agent, BabyAgentV3):
                success, action_msg, reward = agent.execute_action(action, world, other_agents)
            else:
                success, action_msg, reward = agent.execute_action(action, world)
            
            # Track stats
            stats['actions_taken'] += 1
            stats['rewards_sum'] += reward
            stats['actions_distribution'][action] = stats['actions_distribution'].get(action, 0) + 1
            
            # Sprint 5: Track communication signals
            if hasattr(agent, 'communication_system'):
                # Collect new signals from agent
                for signal in agent.communication_system.active_signals:
                    if signal not in active_signals:
                        active_signals.append(signal)
                        stats['communication_signals']['emitted'] += 1
                        sig_type = signal.signal_type.value
                        if sig_type in stats['communication_signals']['by_type']:
                            stats['communication_signals']['by_type'][sig_type] += 1
                
                # Track received signals
                if hasattr(agent, 'received_signal_effects'):
                    for effect in agent.received_signal_effects:
                        stats['communication_signals']['received'] += 1
                        if effect.get('emotion_induced'):
                            emotion = effect['emotion_induced']['emotion']
                            if emotion in stats['communication_signals']['emotion_inductions']:
                                stats['communication_signals']['emotion_inductions'][emotion] += 1
            
            # Track baby metrics
            if agent is baby:
                stats['baby_metrics']['hunger_values'].append(baby.hunger)
                stats['baby_metrics']['energy_values'].append(baby.energy)
                
                # Track emotions
                if hasattr(baby, 'emotional_machine'):
                    emotion = baby.emotional_machine.state.primary_emotion.value
                    stats['baby_metrics']['emotions_observed'][emotion] = \
                        stats['baby_metrics']['emotions_observed'].get(emotion, 0) + 1
                
                # Track development transitions
                if hasattr(baby, 'development_tracker'):
                    tracker = baby.development_tracker
                    if hasattr(tracker, 'transition_history'):
                        transitions = tracker.transition_history
                    elif hasattr(tracker, 'transition_log'):
                        transitions = tracker.transition_log
                    else:
                        transitions = []
                    
                    for t in transitions:
                        trans_key = f"{t.from_stage.name}_{t.tick}"
                        if trans_key not in stats.get('_tracked_transitions', []):
                            if '_tracked_transitions' not in stats:
                                stats['_tracked_transitions'] = []
                            stats['_tracked_transitions'].append(trans_key)
                            stats['development_transitions'].append(t)
                            print(f"[Development] {t.from_stage.name} -> {t.to_stage.name} at tick {t.tick}")
        
        # Emotional contagion every 5 ticks
        if tick % 5 == 0:
            for agent in alive_agents:
                if hasattr(agent, 'apply_emotional_contagion'):
                    others = [a for a in alive_agents if a is not agent]
                    agent.apply_emotional_contagion(others)
        
        # Social encounters every 10 ticks
        if tick % 10 == 0:
            encounters = pop_manager.get_social_encounters(radius=150)
            stats['social_encounters'] = len(encounters)
        
        # Periodic stats every 500 ticks
        if tick % 500 == 0 and tick > 0:
            elapsed = time.time() - start_time
            print(f"\n=== Tick {tick} ({elapsed:.1f}s) ===")
            print(f"  Baby: Hunger={baby.hunger:.1f}, Energy={baby.energy:.1f}, "
                  f"State={baby.state.value}, Age={baby.age}")
            if hasattr(baby, 'development_tracker'):
                stage = baby.development_tracker.current_stage.name
                print(f"  Development Stage: {stage}")
            print(f"  Signals emitted: {stats['communication_signals']['emitted']}")
            print(f"  Signals received: {stats['communication_signals']['received']}")
            print(f"  Emotion inductions: {stats['communication_signals']['emotion_inductions']}")
            alive_count = len(alive_agents)
            print(f"  Alive agents: {alive_count}")
        
        # Update communication systems
        for agent in alive_agents:
            if hasattr(agent, 'communication_system'):
                agent.communication_system.update(tick)
        
        stats['total_ticks'] = tick + 1
        
        # Check if baby is dead
        if baby.state.value == 'dead':
            print(f"\n⚠️  Baby died at tick {tick}!")
            print(f"   Hunger: {baby.hunger:.1f}, Energy: {baby.energy:.1f}")
            break
    
    elapsed = time.time() - start_time
    
    # Final statistics
    print("\n" + "=" * 70)
    print("FINAL STATISTICS")
    print("=" * 70)
    
    # Agent survival
    alive_agents = [a for a in pop_manager.agents if a.state.value != 'dead']
    print(f"\n📊 Simulation:")
    print(f"  Ticks completed: {stats['total_ticks']}")
    print(f"  Time elapsed: {elapsed:.2f}s ({stats['total_ticks']/elapsed:.1f} ticks/sec)")
    print(f"  Agents alive: {len(alive_agents)}/{len(pop_manager.agents)}")
    
    # Baby metrics
    hunger_values = stats['baby_metrics']['hunger_values']
    energy_values = stats['baby_metrics']['energy_values']
    
    if hunger_values:
        print(f"\n🍼 Baby Agent Metrics:")
        print(f"  Hunger: avg={np.mean(hunger_values):.1f}, min={np.min(hunger_values):.1f}, "
              f"max={np.max(hunger_values):.1f}")
        print(f"  Energy: avg={np.mean(energy_values):.1f}, min={np.min(energy_values):.1f}, "
              f"max={np.max(energy_values):.1f}")
        print(f"  Final state: hunger={baby.hunger:.1f}, energy={baby.energy:.1f}")
    
    # Q-learning
    if hasattr(baby, 'q_learning'):
        success_rate = baby.q_learning.success_rate if hasattr(baby.q_learning, 'success_rate') else None
        print(f"\n🧠 Q-Learning:")
        print(f"  Success rate: {success_rate:.1%}" if success_rate else "  Success rate: N/A")
        print(f"  Total updates: {baby.q_learning.total_updates}")
    
    # Communication
    print(f"\n📡 Communication System (Sprint 5):")
    print(f"  Total signals emitted: {stats['communication_signals']['emitted']}")
    print(f"  Total signals received: {stats['communication_signals']['received']}")
    print(f"  Signal distribution:")
    for sig_type, count in stats['communication_signals']['by_type'].items():
        print(f"    {sig_type}: {count}")
    print(f"  Emotion inductions:")
    for emotion, count in stats['communication_signals']['emotion_inductions'].items():
        if count > 0:
            print(f"    {emotion}: {count}")
    
    # Emotions
    emotions = stats['baby_metrics']['emotions_observed']
    if emotions:
        total_emotion_ticks = sum(emotions.values())
        print(f"\n😊 Baby Emotions:")
        for emotion, count in sorted(emotions.items(), key=lambda x: -x[1])[:5]:
            pct = count / total_emotion_ticks * 100
            print(f"  {emotion}: {count} ticks ({pct:.1f}%)")
    
    # Development
    if stats['development_transitions']:
        print(f"\n📈 Development Transitions:")
        for t in stats['development_transitions']:
            try:
                print(f"  {t.from_stage.name} -> {t.to_stage.name} (tick {t.tick}, milestone: {t.milestone_name})")
            except:
                print(f"  Transition at tick {getattr(t, 'tick', 'unknown')}")
    else:
        current_stage = baby.development_tracker.current_stage.name if hasattr(baby, 'development_tracker') else 'unknown'
        print(f"\n📈 Development: No transitions (still in {current_stage})")
    
    # Action distribution
    print(f"\n🎯 Top 10 Actions:")
    sorted_actions = sorted(stats['actions_distribution'].items(), key=lambda x: -x[1])[:10]
    for action, count in sorted_actions:
        print(f"  {action}: {count}")
    
    # Save detailed results
    output = {
        'simulation_stats': {
            'ticks_completed': stats['total_ticks'],
            'time_elapsed': elapsed,
            'agents_alive': len(alive_agents),
            'total_agents': len(pop_manager.agents),
        },
        'baby_metrics': {
            'hunger_avg': float(np.mean(hunger_values)) if hunger_values else None,
            'hunger_min': float(np.min(hunger_values)) if hunger_values else None,
            'hunger_max': float(np.max(hunger_values)) if hunger_values else None,
            'energy_avg': float(np.mean(energy_values)) if energy_values else None,
            'energy_min': float(np.min(energy_values)) if energy_values else None,
            'energy_max': float(np.max(energy_values)) if energy_values else None,
            'final_hunger': baby.hunger,
            'final_energy': baby.energy,
            'emotions': stats['baby_metrics']['emotions_observed'],
        },
        'communication': stats['communication_signals'],
        'development': [
            {
                'from': t.from_stage.name,
                'to': t.to_stage.name,
                'tick': t.tick,
                'milestone': t.milestone_name,
            }
            for t in stats['development_transitions']
        ],
        'q_learning': {
            'success_rate': float(baby.q_learning.success_rate) if hasattr(baby, 'q_learning') and hasattr(baby.q_learning, 'success_rate') else None,
            'total_updates': baby.q_learning.total_updates if hasattr(baby, 'q_learning') else None,
        },
        'actions_distribution': stats['actions_distribution'],
        'timestamp': datetime.now().isoformat(),
    }
    
    # Save to file
    filename = f"sprint5_communication_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {filename}")
    print("=" * 70)
    
    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS")
    print("=" * 70)
    
    survival = baby.state.value != 'dead'
    hunger_ok = np.mean(hunger_values) < 70 if hunger_values else False
    energy_ok = np.mean(energy_values) > 50 if energy_values else False
    signals_emitted = stats['communication_signals']['emitted']
    signals_received = stats['communication_signals']['received']
    
    print(f"\n✅ Survival: {'YES' if survival else 'NO'} ({stats['total_ticks']} ticks)")
    print(f"✅ Hunger < 70: {'YES' if hunger_ok else 'NO'} (avg: {np.mean(hunger_values):.1f})")
    print(f"✅ Energy > 50: {'YES' if energy_ok else 'NO'} (avg: {np.mean(energy_values):.1f})")
    print(f"✅ Signals emitted: {signals_emitted} ({'ACTIVE' if signals_emitted > 0 else 'NONE'})")
    print(f"✅ Signals received: {signals_received} ({'ACTIVE' if signals_received > 0 else 'NONE'})")
    
    emotion_inductions = stats['communication_signals']['emotion_inductions']
    fear_induced = emotion_inductions.get('fear', 0)
    curiosity_induced = emotion_inductions.get('curiosity', 0)
    
    print(f"✅ Fear induced: {fear_induced} times")
    print(f"✅ Curiosity induced: {curiosity_induced} times")
    print(f"✅ Communication effective: {'YES' if signals_received > 0 else 'NO'}")
    
    print("\n" + "=" * 70)
    
    pygame.quit()
    
    return output


if __name__ == "__main__":
    try:
        result = run_headless_simulation(ticks=6000)
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Simulation crashed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()
