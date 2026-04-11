#!/usr/bin/env python
"""Headless test script to run NeuroBabySimulator V3 for configurable ticks."""

import os
import sys
import time
import json
import argparse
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


def run_headless_simulation(ticks=1000):
    """Run the simulation headlessly for specified number of ticks."""
    
    print("=" * 70)
    print("NeuroBabySim V3 - Headless Test Run")
    print(f"Running {ticks} ticks...")
    print("=" * 70)
    
    # Initialize pygame (headless)
    pygame.init()
    pygame.display.init()
    
    # Create a tiny surface instead of full init for dummy driver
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
    }
    
    start_time = time.time()
    last_cog_update = 0
    
    # Main simulation loop
    for tick in range(ticks):
        current_time = time.time()
        delta_time = 0.016  # ~60 FPS equivalent
        
        # Update world
        world.update(delta_time)
        
        # Get alive agents
        alive_agents = [a for a in pop_manager.agents if a.state.value != 'dead']
        
        # Update each agent
        for agent in alive_agents:
            # Perception
            world_objects = [
                {'type': obj.type, 'position': obj.get_position(), 'properties': obj.properties}
                for obj in world.objects
            ]
            other_agents_list = [a for a in alive_agents if a is not agent]
            
            # Perceive
            perception = agent.perceive(world_objects, other_agents_list)
            
            # Choose action
            result = agent.choose_action(perception)
            if isinstance(result, tuple):
                action = result[0]
                decision_info = result[1] if len(result) > 1 else {}
            else:
                action = result
                decision_info = {}
            
            # Execute action
            if isinstance(agent, BabyAgentV3):
                success, action_msg, reward = agent.execute_action(action, world, other_agents_list)
            else:
                success, action_msg, reward = agent.execute_action(action, world)
            
            # Track stats
            stats['actions_taken'] += 1
            stats['rewards_sum'] += reward
            
            action_name = action if isinstance(action, str) else str(action)
            if action_name not in stats['actions_distribution']:
                stats['actions_distribution'][action_name] = 0
            stats['actions_distribution'][action_name] += 1
            
            # Baby agent cognitive updates
            if agent is baby:
                if tick - last_cog_update >= 10:
                    if hasattr(agent, 'update_cognitive_systems'):
                        agent.update_cognitive_systems()
                    last_cog_update = tick
                    stats['cognitive_updates'] += 1
        
        # Remove dead agents periodically
        if tick % 60 == 0 and tick > 0:
            removed = pop_manager.remove_dead_agents()
            if removed:
                stats['agent_deaths'] += len(removed)
                print(f"[Tick {tick}] Removed {len(removed)} dead agent(s)")
        
        # Emotional contagion
        if tick % 5 == 0:
            for agent in alive_agents:
                if hasattr(agent, 'apply_emotional_contagion'):
                    others = [a for a in alive_agents if a is not agent]
                    agent.apply_emotional_contagion(others)
        
        # Track social encounters
        if tick % 10 == 0:
            encounters = pop_manager.get_social_encounters(radius=150)
            stats['social_encounters'] = len(encounters)
        
        # Progress reporting
        if (tick + 1) % 100 == 0:
            elapsed = time.time() - start_time
            print(f"[Tick {tick + 1}/{ticks}] Elapsed: {elapsed:.2f}s")
        
        stats['total_ticks'] = tick + 1
    
    elapsed_time = time.time() - start_time
    
    # Collect final statistics
    pop_stats = pop_manager.get_population_statistics()
    
    # Baby cognitive stats
    baby_cognitive_stats = {}
    if baby and hasattr(baby, 'get_cognitive_statistics'):
        baby_cognitive_stats = baby.get_cognitive_statistics()

    # Development stats (Sprint 4)
    dev_stats = {}
    if hasattr(baby, 'development_tracker'):
        dev_stats = baby.development_tracker.get_statistics()
    
    # Final report
    print("\n" + "=" * 70)
    print("SIMULATION COMPLETE - Final Report")
    print("=" * 70)
    
    print(f"\n⏱️  Timing:")
    print(f"   Total ticks: {stats['total_ticks']}")
    print(f"   Elapsed time: {elapsed_time:.2f}s")
    print(f"   Ticks/second: {stats['total_ticks'] / elapsed_time:.1f}")
    
    print(f"\n👥 Population:")
    print(f"   Total agents: {pop_stats['total_agents']}")
    print(f"   By role: {', '.join(f'{r}:{c}' for r, c in pop_stats['by_role'].items())}")
    print(f"   Agent deaths: {stats['agent_deaths']}")
    
    print(f"\n📊 Actions:")
    print(f"   Total actions: {stats['actions_taken']}")
    print(f"   Average reward: {stats['rewards_sum'] / max(stats['actions_taken'], 1):.3f}")
    print(f"   Actions distribution:")
    sorted_actions = sorted(stats['actions_distribution'].items(), key=lambda x: x[1], reverse=True)
    for action, count in sorted_actions[:10]:
        pct = (count / stats['actions_taken']) * 100
        print(f"     {action:20s}: {count:5d} ({pct:5.1f}%)")
    
    print(f"\n🧠 Cognitive:")
    print(f"   Cognitive updates: {stats['cognitive_updates']}")
    print(f"   Social encounters: {stats['social_encounters']}")
    
    if baby_cognitive_stats:
        print(f"\n👶 Baby Agent State:")
        if 'agent' in baby_cognitive_stats:
            agent_stats = baby_cognitive_stats['agent']
            print(f"   Age: {agent_stats.get('age', 'N/A')}")
            print(f"   Hunger: {agent_stats.get('hunger', 'N/A'):.2f}")
            print(f"   Energy: {agent_stats.get('energy', 'N/A'):.2f}")
            print(f"   State: {agent_stats.get('state', 'N/A')}")

        if 'memory' in baby_cognitive_stats:
            mem_stats = baby_cognitive_stats['memory']
            print(f"\n   Memory Systems:")
            if 'episodic' in mem_stats:
                print(f"     Episodic memories: {mem_stats['episodic'].get('count', 0)}")
            if 'semantic' in mem_stats:
                print(f"     Semantic concepts: {mem_stats['semantic'].get('concepts', 0)}")
            if 'working' in mem_stats:
                print(f"     Working memory items: {mem_stats['working'].get('count', 0)}")

        if 'learning' in baby_cognitive_stats:
            learn_stats = baby_cognitive_stats['learning']
            print(f"\n   Learning:")
            if 'q_table_size' in learn_stats:
                print(f"     Q-table entries: {learn_stats['q_table_size']}")
            if 'total_episodes' in learn_stats:
                print(f"     Learning episodes: {learn_stats['total_episodes']}")

    # Development stats (Sprint 4)
    if dev_stats:
        print(f"\n🧒 Development (Sprint 4):")
        print(f"   Current Stage: {dev_stats['current_stage']}")
        print(f"   Apples Eaten: {dev_stats['apples_eaten']}")
        print(f"   Total Imitations: {dev_stats['total_imitations']}")
        print(f"   Unique Imitated Actions: {dev_stats['unique_imitated_actions']}")
        print(f"   Transitions: {dev_stats['total_transitions']}")
        if 'last_transition' in dev_stats:
            lt = dev_stats['last_transition']
            print(f"   Last: {lt['from']} -> {lt['to']} (tick {lt['tick']})")

        caps = dev_stats.get('capabilities', {})
        cap_strs = [k for k, v in caps.items() if v]
        print(f"   Active Capabilities: {', '.join(cap_strs)}")

        mp = dev_stats.get('milestone_progress', {})
        if mp.get('next_stage'):
            print(f"   Next: {mp['next_stage']} ({mp['progress']*100:.0f}%)")
        else:
            print(f"   Stage: MAX REACHED")
    
    # Save detailed results to JSON
    results = {
        'test_type': 'headless_1000_ticks',
        'timestamp': datetime.now().isoformat(),
        'simulation_stats': stats,
        'population_stats': pop_stats,
        'baby_cognitive_stats': baby_cognitive_stats,
        'development_stats': dev_stats,
        'elapsed_time': elapsed_time,
        'ticks_per_second': stats['total_ticks'] / max(elapsed_time, 0.001),
    }
    
    filename = f"headless_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {filename}")
    print("=" * 70)
    
    pygame.quit()
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run NeuroBabySim headless test")
    parser.add_argument("--ticks", type=int, default=1000, help="Number of simulation ticks to run (default: 1000)")
    args = parser.parse_args()
    
    try:
        results = run_headless_simulation(ticks=args.ticks)
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during simulation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
