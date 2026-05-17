#!/usr/bin/env python
# test_eat_debug.py
"""Debug de por qué eat() falla tanto."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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

# Añadir manzanas en posiciones conocidas
apple_positions = []
for i in range(5):
    x = 200 + i * 100
    y = 300
    world.add_object(ObjectType.APPLE, (x, y))
    apple_positions.append((x, y))

# Poner al agente cerca de una manzana
baby = BabyAgentV2(x=210, y=305, name="EatDebugBaby")  # Muy cerca de la primera manzana

print(f"Baby en: {baby.get_position()}")
print(f"Manzanas en: {apple_positions}")

# Tick para actualizar estado interno
baby.update_internal_state()

# Probar percepción
world_objects = [{'type': obj.type, 'position': obj.get_position(),
                'properties': obj.properties}
               for obj in world.objects]

print(f"\nObjetos en mundo: {len(world_objects)}")

perception = baby.perceive(world_objects)
state = perception['combined_state']

print(f"\nEstado combinado:")
print(f"  Hambre bin: {state[0]}")
print(f"  Energía bin: {state[1]}")
print(f"  Apple dist: {state[2]} (0=muy cerca, 1=cerca, 2=lejos, 3=muy_lejos, 4=no_visible)")
print(f"  Fire dist: {state[3]}")
print(f"  Bed dist: {state[4]}")
print(f"  Water dist: {state[5]}")
print(f"  Apple present: {state[6]}")
print(f"  Fire present: {state[7]}")
print(f"  Bed present: {state[8]}")
print(f"  Water present: {state[9]}")

# Probar eat directamente
print(f"\n--- Probando eat() ---")
for i in range(5):
    success, msg = baby.eat(world)
    baby_pos = baby.get_position()
    print(f"Intento {i+1}: Success={success}, Msg='{msg}', Baby={baby_pos}")
    
    # Ver distancias a manzanas que aún existen
    remaining_apples = [o for o in world.objects if o.type == ObjectType.APPLE]
    print(f"  Manzanas restantes: {len(remaining_apples)}")
    for obj in remaining_apples:
        dist = obj.distance_to(baby_pos[0], baby_pos[1])
        print(f"  Manzana en {obj.get_position()}: dist={dist:.1f}px")

# Navegar hacia la comida
print(f"\n--- Probando navigate_to_food() ---")
for i in range(20):
    baby.update_internal_state()
    success, msg = baby._navigate_towards('apple', world)
    baby_pos = baby.get_position()
    
    # Ver distancias
    min_dist = float('inf')
    for (ax, ay) in apple_positions:
        dist = np.sqrt((baby_pos[0]-ax)**2 + (baby_pos[1]-ay)**2)
        if dist < min_dist:
            min_dist = dist
    
    if i % 5 == 0:
        print(f"Tick {i}: Baby=({baby_pos[0]:.1f}, {baby_pos[1]:.1f}), Dist={min_dist:.1f}, Success={success}, Msg={msg}")
    
    # Intentar comer si está cerca
    if min_dist < 60:
        eat_success, eat_msg = baby.eat(world)
        print(f"  -> Intentando comer: {eat_success}, {eat_msg}")
        if eat_success:
            break

print(f"\nBaby final: {baby.get_position()}")
print(f"Manzanas restantes: {len([o for o in world.objects if o.type == ObjectType.APPLE])}")
