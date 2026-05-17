#!/usr/bin/env python
# test_navigation_debug.py
"""Debug específico para la navegación."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock pygame
class MockPygame:
    class Rect:
        def __init__(self, x, y, w, h):
            self.x, self.y, self.w, self.h = x, y, w, h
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

import random
import numpy as np
from core.config import Config
from core.constants import ObjectType
from world.environment import World
from agents.baby_agent_v2 import BabyAgentV2

random.seed(42)
np.random.seed(42)

config = Config()
world = World(config.WORLD_WIDTH, config.WORLD_HEIGHT)

# Añadir algunas manzanas
for i in range(10):
    x = random.randint(50, config.WORLD_WIDTH - 50)
    y = random.randint(50, config.WORLD_HEIGHT - 50)
    world.add_object(ObjectType.APPLE, (x, y))

baby = BabyAgentV2(x=config.WORLD_WIDTH // 2, y=config.WORLD_HEIGHT // 2, name="DebugBaby")

print(f"Baby en: {baby.get_position()}")
print(f"Manzanas en el mundo: {len([o for o in world.objects if o.type == ObjectType.APPLE])}")

# Debug: probar navegación directamente
print("\n--- Probando navegación ---")
for tick in range(50):
    baby.update_internal_state()
    
    world_objects = [{'type': obj.type, 'position': obj.get_position(),
                    'properties': obj.properties}
                   for obj in world.objects]
    perception = baby.perceive(world_objects)
    
    # Probar navegación directamente
    if tick % 10 == 0:
        success, msg = baby._navigate_towards('apple', world)
        baby_pos = baby.get_position()
        print(f"Tick {tick:2d}: Baby={baby_pos}, Success={success}, Msg={msg}")
        
        # Ver distancia a manzana más cercana
        from core.constants import ObjectType
        min_dist = float('inf')
        for obj in world.objects:
            if obj.type == ObjectType.APPLE:
                dist = obj.distance_to(baby_pos[0], baby_pos[1])
                if dist < min_dist:
                    min_dist = dist
        print(f"         Distancia a manzana más cercana: {min_dist:.1f}px")

print(f"\nBaby final: {baby.get_position()}")
print(f"Manzanas restantes: {len([o for o in world.objects if o.type == ObjectType.APPLE])}")
