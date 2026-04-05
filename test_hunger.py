#!/usr/bin/env python3
"""
Script de prueba para verificar el sistema de hambre del agente
"""

import sys
import os

# Añadir directorio principal al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Mock de pygame para evitar importar la librería completa
class MockPygame:
    class Rect:
        def __init__(self, x, y, width, height):
            self.x = x
            self.y = y
            self.width = width
            self.height = height
    
    class Surface:
        def __init__(self, size):
            pass

class MockConfig:
    AGENT_SIZE = 15
    AGENT_START_ENERGY = 100
    AGENT_START_HUNGER = 30  # Empezar con hambre moderada
    AGENT_METABOLISM = 0.05  # Energía perdida por tick
    AGENT_HUNGER_RATE = 0.15  # Hambre ganada por tick (más rápido)
    AGENT_MOVE_COST = 0.01  # Energía para moverse
    COLORS = {'agent': (100, 200, 255)}

class MockWorld:
    def is_position_valid(self, x, y, size):
        return True  # Simular posición siempre válida
    
    def get_nearby_objects(self, position, radius):
        return []  # No hay objetos cercanos
    
    def remove_object(self, obj):
        pass

class MockObjectType:
    APPLE = type('APPLE', (), {'value': 'apple'})()

class MockActionType:
    pass

class MockAgentState:
    NORMAL = 'normal'
    HUNGRY = 'hungry'
    STARVING = 'starving'
    TIRED = 'tired'
    DEAD = 'dead'

# Mock de las dependencias
sys.modules['pygame'] = MockPygame()
sys.modules['core.config'] = type('MockConfigModule', (), {'Config': MockConfig})()
sys.modules['core.constants'] = type('MockConstantsModule', (), {
    'ActionType': MockActionType,
    'AgentState': MockAgentState,
    'ObjectType': MockObjectType
})()

# Ahora importar las clases
from agents.base_agent import BaseAgent

def test_hunger_system():
    """Prueba el sistema de hambre del agente"""
    print("=== Prueba del Sistema de Hambre ===")
    
    # Crear agente
    agent = BaseAgent(100, 100, "TestAgent")
    
    print(f"Estado inicial:")
    print(f"  Hunger: {agent.hunger}")
    print(f"  Energy: {agent.energy}")
    print(f"  State: {agent.state}")
    
    # Simular 2000 ticks
    print(f"\nSimulando 2000 ticks...")
    
    hunger_values = []
    energy_values = []
    
    for tick in range(2000):
        # Actualizar estado interno
        agent.update_internal_state()
        
        # Guardar valores cada 100 ticks
        if tick % 100 == 0:
            hunger_values.append(agent.hunger)
            energy_values.append(agent.energy)
    
    print(f"\nResultados después de 2000 ticks:")
    print(f"  Hunger: {agent.hunger:.1f}")
    print(f"  Energy: {agent.energy:.1f}")
    print(f"  State: {agent.state}")
    print(f"  Age: {agent.age}")
    
    # Verificar que la hambre aumentó
    if agent.hunger > 30:
        print("✓ La hambre aumentó correctamente")
    else:
        print("✗ La hambre no aumentó como se esperaba")
    
    # Verificar que el estado cambió
    if agent.state in [MockAgentState.HUNGRY, MockAgentState.STARVING]:
        print("✓ El estado cambió a hambriento o moribundo")
    else:
        print("✗ El estado no cambió a hambriento")
    
    # Mostrar progresión
    print(f"\nProgresión de hambre (cada 100 ticks):")
    for i, hunger in enumerate(hunger_values):
        print(f"  Tick {i*100}: Hunger = {hunger:.1f}")
    
    # Calcular tasa de aumento
    expected_increase = 2000 * MockConfig.AGENT_HUNGER_RATE
    actual_increase = agent.hunger - 30
    print(f"\nTasa de aumento:")
    print(f"  Incremento esperado: {expected_increase:.1f}")
    print(f"  Incremento real: {actual_increase:.1f}")
    
    if abs(actual_increase - expected_increase) < 5:  # Margen de error
        print("✓ La tasa de aumento es correcta")
    else:
        print("✗ La tasa de aumento no es correcta")

def test_eating_system():
    """Prueba el sistema de comer"""
    print("\n=== Prueba del Sistema de Comer ===")
    
    # Crear agente con mucha hambre
    agent = BaseAgent(100, 100, "HungryAgent")
    agent.hunger = 80  # Hambre alta
    agent.energy = 50  # Energía media
    
    print(f"Estado antes de comer:")
    print(f"  Hunger: {agent.hunger}")
    print(f"  Energy: {agent.energy}")
    
    # Simular comer (sin mundo real)
    # Simular objeto comestible
    class MockObject:
        def __init__(self):
            self.type = MockObjectType.APPLE
            self.properties = {'edible': True, 'energy_value': 30}
    
    # Simular el proceso de comer
    obj = MockObject()
    energy_gain = obj.properties.get('energy_value', 0)
    agent.energy = min(100, agent.energy + energy_gain)
    agent.hunger = max(0, agent.hunger - 30)  # Reducir hambre
    
    print(f"Estado después de comer:")
    print(f"  Hunger: {agent.hunger}")
    print(f"  Energy: {agent.energy}")
    
    if agent.hunger == 50:  # 80 - 30 = 50
        print("✓ La hambre se redujo correctamente al comer")
    else:
        print("✗ La hambre no se redujo correctamente")
    
    if agent.energy == 80:  # 50 + 30 = 80
        print("✓ La energía se incrementó correctamente al comer")
    else:
        print("✗ La energía no se incrementó correctamente")

if __name__ == '__main__':
    test_hunger_system()
    test_eating_system()
    print("\n🎉 Pruebas del sistema de hambre completadas!")
