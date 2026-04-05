# **Plan de Implementación: Mundo Simulado de IA con Desarrollo Cognitivo**

## **Visión del MVP (Producto Mínimo Viable)**
Un mundo 2D simple donde un agente IA "bebé" aprende a satisfacer su necesidad primaria (hambre) mediante interacción con el entorno y un cuidador humano.

---

## **1. Arquitectura Técnica General**

```
[Entorno 2D Simulado] ←→ [Agente IA] ←→ [Interfaz de Observación/Dios]
      ↑                       ↑                    ↑
[Simulación Física]   [Sistema Cognitivo]  [Panel de Control]
```

---

## **2. Estructura de Directorios del Proyecto**

```
neuro_baby_simulator/
│
├── requirements.txt
├── README.md
├── main.py                 # Punto de entrada principal
│
├── core/                   # Núcleo del sistema
│   ├── __init__.py
│   ├── config.py          # Configuraciones y parámetros
│   └── constants.py       # Constantes del sistema
│
├── world/                  # Simulación del mundo
│   ├── __init__.py
│   ├── environment.py     # Mundo y objetos
│   ├── physics.py         # Sistema de física simple
│   ├── objects.py         # Definición de objetos
│   └── time_manager.py    # Gestión de ciclos día/noche
│
├── agents/                 # Sistema de agentes
│   ├── __init__.py
│   ├── base_agent.py      # Clase base del agente
│   ├── baby_agent.py      # Agente bebé específico
│   ├── caregiver.py       # Agente cuidador (opcional)
│   └── population.py      # Gestión de población
│
├── cognition/              # Sistema cognitivo
│   ├── __init__.py
│   ├── memory/
│   │   ├── __init__.py
│   │   ├ episodic_memory.py   # Memoria episódica
│   │   ├ semantic_memory.py   # Memoria semántica
│   │   ├ working_memory.py    # Memoria de trabajo
│   │   └ memory_consolidation.py # Consolidación
│   │
│   ├── perception/
│   │   ├── __init__.py
│   │   ├ vision.py        # Sistema visual simulado
│   │   ├ proprioception.py # Sentido corporal
│   │   └ interoception.py  # Sentidos internos (hambre, etc.)
│   │
│   ├── learning/
│   │   ├── __init__.py
│   │   ├ reinforcement.py  # Aprendizaje por refuerzo
│   │   ├ imitation.py      # Aprendizaje por imitación
│   │   └ curiosity.py      # Mecanismo de curiosidad
│   │
│   └── drives/
│       ├── __init__.py
│       ├ homeostasis.py    # Sistema homeostático
│       └ motivations.py    # Sistema motivacional
│
├── ui/                     # Interfaz de usuario
│   ├── __init__.py
│   ├── simulation_view.py  # Vista principal del mundo
│   ├── agent_panel.py      # Panel de información del agente
│   ├── memory_viewer.py    # Visualizador de memoria
│   └── god_controls.py     # Controles del "dios"
│
├── utils/                  # Utilidades
│   ├── __init__.py
│   ├── logger.py          # Sistema de logging
│   ├── metrics.py         # Métricas y evaluación
│   ├── serialization.py   # Guardar/cargar simulaciones
│   └── visualization.py   # Herramientas de visualización
│
└── tests/                  # Pruebas
    ├── __init__.py
    ├── test_environment.py
    ├── test_agent.py
    └── test_memory.py
```

---

## **3. Plan de Implementación por Fases**

### **Fase 1: Configuración Inicial (Semana 1)**
**Objetivo**: Estructura básica y entorno visual.

```python
# requirements.txt
pygame==2.5.0
numpy==1.24.0
pandas==2.0.0
matplotlib==3.7.0
scikit-learn==1.3.0
networkx==3.1
scipy==1.11.0
pyyaml==6.0
```

```python
# core/config.py
class Config:
    # Configuración del mundo
    WORLD_WIDTH = 800
    WORLD_HEIGHT = 600
    GRID_SIZE = 20
    TICK_RATE = 30  # FPS
    
    # Configuración del agente
    AGENT_START_ENERGY = 100
    AGENT_START_HUNGER = 0
    AGENT_METABOLISM = 0.1  # Pérdida de energía por tick
    
    # Configuración de aprendizaje
    LEARNING_RATE = 0.01
    DISCOUNT_FACTOR = 0.95
    EXPLORATION_RATE = 0.3
    
    # Configuración de memoria
    EPISODIC_MEMORY_SIZE = 1000
    WORKING_MEMORY_SIZE = 10
```

### **Fase 2: Mundo Simulado Básico (Semana 2)**
**Objetivo**: Crear el entorno 2D con PyGame.

```python
# world/environment.py
import pygame
import numpy as np
from typing import List, Tuple, Optional

class World:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.objects = []
        self.grid = np.zeros((height // 20, width // 20))
        
    def add_object(self, obj_type: str, position: Tuple[int, int]):
        """Añade un objeto al mundo"""
        obj = {
            'type': obj_type,
            'position': position,
            'properties': self._get_object_properties(obj_type)
        }
        self.objects.append(obj)
        
    def _get_object_properties(self, obj_type: str) -> dict:
        """Devuelve propiedades específicas de cada objeto"""
        properties = {
            'apple': {'edible': True, 'energy_value': 30, 'color': (255, 0, 0)},
            'fire': {'edible': False, 'dangerous': True, 'color': (255, 100, 0)},
            'bed': {'resting_spot': True, 'color': (139, 69, 19)}
        }
        return properties.get(obj_type, {})
    
    def render(self, screen):
        """Renderiza el mundo en PyGame"""
        # Fondo
        screen.fill((240, 240, 240))
        
        # Objetos
        for obj in self.objects:
            color = obj['properties'].get('color', (100, 100, 100))
            pygame.draw.rect(
                screen, 
                color,
                (*obj['position'], 20, 20)
            )
```

### **Fase 3: Sistema de Memoria (Semana 3-4)**
**Objetivo**: Implementar memoria episódica y semántica básica.

```python
# cognition/memory/episodic_memory.py
from collections import deque
import numpy as np
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List

@dataclass
class MemoryEvent:
    timestamp: float
    state: np.ndarray
    action: str
    reward: float
    next_state: np.ndarray
    importance: float = 1.0
    
class EpisodicMemory:
    def __init__(self, max_size: int = 1000):
        self.memories = deque(maxlen=max_size)
        self.consolidation_threshold = 0.7
        
    def add(self, event: MemoryEvent):
        """Añade un evento a la memoria"""
        self.memories.append(event)
        
    def retrieve_by_state(self, current_state: np.ndarray, k: int = 5):
        """Recupera memorias similares al estado actual"""
        if not self.memories:
            return []
            
        # Calcular similitudes (simplificado)
        similarities = []
        for memory in self.memories:
            sim = self._state_similarity(current_state, memory.state)
            similarities.append((sim, memory))
            
        # Ordenar por similitud
        similarities.sort(key=lambda x: x[0], reverse=True)
        return [mem for _, mem in similarities[:k]]
    
    def _state_similarity(self, state1: np.ndarray, state2: np.ndarray) -> float:
        """Calcula similitud entre estados"""
        return 1.0 / (1.0 + np.linalg.norm(state1 - state2))
    
    def consolidate(self):
        """Proceso de consolidación: fortalece memorias importantes"""
        for memory in self.memories:
            if memory.importance > self.consolidation_threshold:
                # Simular fortalecimiento sináptico
                memory.importance = min(1.0, memory.importance * 1.1)
```

```python
# cognition/memory/semantic_memory.py
import networkx as nx

class SemanticMemory:
    def __init__(self):
        self.graph = nx.Graph()
        self.concepts = {}
        
    def add_concept(self, name: str, properties: dict):
        """Añade un concepto a la memoria semántica"""
        self.concepts[name] = properties
        self.graph.add_node(name, **properties)
        
    def add_relation(self, concept1: str, concept2: str, relation: str, strength: float = 1.0):
        """Establece una relación entre conceptos"""
        self.graph.add_edge(concept1, concept2, 
                           relation=relation, 
                           strength=strength)
    
    def query(self, concept: str, relation_type: str = None):
        """Consulta relaciones de un concepto"""
        if concept not in self.graph:
            return []
            
        neighbors = self.graph.neighbors(concept)
        results = []
        for neighbor in neighbors:
            edge_data = self.graph.get_edge_data(concept, neighbor)
            if relation_type is None or edge_data['relation'] == relation_type:
                results.append((neighbor, edge_data))
                
        return results
```

### **Fase 4: Agente Bebé con Drives Básicos (Semana 5-6)**
**Objetivo**: Implementar el agente con necesidades y aprendizaje.

```python
# agents/baby_agent.py
import numpy as np
from enum import Enum
import random

class Drive(Enum):
    HUNGER = "hunger"
    CURIOSITY = "curiosity"
    FATIGUE = "fatigue"
    SOCIAL = "social"

class BabyAgent:
    def __init__(self, x: int, y: int, name: str = "Baby"):
        self.position = np.array([x, y], dtype=float)
        self.name = name
        self.age = 0  # En ticks de simulación
        
        # Estados internos (0-100)
        self.energy = 100.0
        self.hunger = 0.0
        self.happiness = 50.0
        self.fatigue = 0.0
        
        # Sistema de memoria
        from cognition.memory.episodic_memory import EpisodicMemory
        from cognition.memory.semantic_memory import SemanticMemory
        
        self.episodic_memory = EpisodicMemory(max_size=100)
        self.semantic_memory = SemanticMemory()
        self.working_memory = []
        
        # Sistema de aprendizaje
        self.q_table = {}  # Tabla Q simple para empezar
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.exploration_rate = 0.3
        
        # Conocimiento innato básico
        self._initialize_innate_knowledge()
        
    def _initialize_innate_knowledge(self):
        """Conocimiento pre-programado (reflejos)"""
        self.semantic_memory.add_concept("sucking", {"action": "innate", "purpose": "feeding"})
        self.semantic_memory.add_concept("crying", {"action": "innate", "purpose": "get_attention"})
        
    def perceive(self, world_state: np.ndarray) -> dict:
        """Procesa percepciones del entorno"""
        perception = {
            'vision': self._process_vision(world_state),
            'internal_state': self._get_internal_state(),
            'nearby_objects': self._detect_nearby_objects(world_state)
        }
        return perception
    
    def _get_internal_state(self) -> dict:
        """Estado interno para el aprendizaje por refuerzo"""
        return {
            'hunger': self.hunger / 100.0,
            'energy': self.energy / 100.0,
            'fatigue': self.fatigue / 100.0
        }
    
    def choose_action(self, perception: dict) -> str:
        """Elige acción basada en estado actual"""
        # Calcular urgencia de drives
        drive_urgency = self._calculate_drive_urgency()
        
        # Si el hambre es muy alto, priorizar comer
        if drive_urgency[Drive.HUNGER] > 0.8:
            return self._choose_feeding_action(perception)
        
        # Exploración y curiosidad
        if random.random() < self.exploration_rate:
            return self._exploratory_action()
        
        # Usar aprendizaje por refuerzo
        state_key = self._state_to_key(perception)
        if state_key in self.q_table and random.random() > 0.2:
            # Explotar conocimiento aprendido
            return max(self.q_table[state_key], key=self.q_table[state_key].get)
        else:
            # Explorar
            return random.choice(['move_up', 'move_down', 'move_left', 'move_right'])
    
    def update(self, action: str, reward: float, new_state: dict):
        """Actualiza el agente después de una acción"""
        # Actualizar estado interno
        self._update_physiology()
        
        # Aprender de la experiencia
        self._reinforcement_learning_update(action, reward, new_state)
        
        # Consolidar memoria si es necesario
        if self.fatigue > 70 and random.random() < 0.01:
            self._consolidate_memories()
    
    def _reinforcement_learning_update(self, action: str, reward: float, new_state: dict):
        """Actualización Q-learning simple"""
        old_state_key = self._state_to_key(self.last_perception)
        new_state_key = self._state_to_key(new_state)
        
        # Inicializar si no existe
        if old_state_key not in self.q_table:
            self.q_table[old_state_key] = {a: 0.0 for a in ['move_up', 'move_down', 'move_left', 'move_right', 'eat', 'cry']}
        
        # Actualización Q-learning
        old_value = self.q_table[old_state_key].get(action, 0)
        future_rewards = max(self.q_table.get(new_state_key, {}).values(), default=0)
        
        new_value = old_value + self.learning_rate * (
            reward + self.discount_factor * future_rewards - old_value
        )
        
        self.q_table[old_state_key][action] = new_value
```

### **Fase 5: Sistema de Aprendizaje por Refuerzo (Semana 7)**
```python
# cognition/learning/reinforcement.py
import numpy as np
from collections import defaultdict

class SimpleRL:
    def __init__(self, state_size, action_size):
        self.state_size = state_size
        self.action_size = action_size
        self.q_table = defaultdict(lambda: np.zeros(action_size))
        
    def choose_action(self, state, epsilon=0.3):
        """Política epsilon-greedy"""
        state_key = tuple(state.flatten())
        
        if np.random.random() < epsilon:
            return np.random.randint(self.action_size)
        else:
            return np.argmax(self.q_table[state_key])
    
    def learn(self, state, action, reward, next_state, done, alpha=0.1, gamma=0.95):
        """Actualización Q-learning"""
        state_key = tuple(state.flatten())
        next_state_key = tuple(next_state.flatten())
        
        current_q = self.q_table[state_key][action]
        
        if done:
            target = reward
        else:
            target = reward + gamma * np.max(self.q_table[next_state_key])
            
        self.q_table[state_key][action] = current_q + alpha * (target - current_q)
```

### **Fase 6: Interfaz de Usuario y Controles (Semana 8)**
```python
# ui/simulation_view.py
import pygame
import sys
from pygame.locals import *

class SimulationView:
    def __init__(self, world, agent):
        pygame.init()
        self.world = world
        self.agent = agent
        self.screen = pygame.display.set_mode((1000, 700))
        pygame.display.set_caption("Neuro Baby Simulator")
        
        # Fuentes
        self.font = pygame.font.SysFont('Arial', 14)
        self.title_font = pygame.font.SysFont('Arial', 24, bold=True)
        
        # Colores
        self.colors = {
            'background': (25, 25, 40),
            'panel': (40, 40, 60),
            'text': (220, 220, 220),
            'agent': (100, 200, 255),
            'high_need': (255, 100, 100),
            'low_need': (100, 255, 100)
        }
        
    def render(self):
        """Renderiza toda la interfaz"""
        self.screen.fill(self.colors['background'])
        
        # Área del mundo
        world_surface = pygame.Surface((800, 600))
        self.world.render(world_surface)
        
        # Dibujar agente
        pygame.draw.circle(
            world_surface, 
            self.colors['agent'], 
            (int(self.agent.position[0]), int(self.agent.position[1])), 
            10
        )
        
        self.screen.blit(world_surface, (10, 10))
        
        # Panel de información
        self._render_info_panel()
        
        # Panel de memoria
        self._render_memory_panel()
        
        pygame.display.flip()
    
    def _render_info_panel(self):
        """Renderiza panel de información del agente"""
        panel_rect = pygame.Rect(820, 10, 170, 300)
        pygame.draw.rect(self.screen, self.colors['panel'], panel_rect, border_radius=10)
        
        # Título
        title = self.title_font.render("Baby Agent", True, self.colors['text'])
        self.screen.blit(title, (830, 20))
        
        # Información del agente
        info_y = 60
        for label, value in [
            ("Name:", self.agent.name),
            ("Age:", f"{self.agent.age} ticks"),
            ("Energy:", f"{self.agent.energy:.1f}%"),
            ("Hunger:", f"{self.agent.hunger:.1f}%"),
            ("Happiness:", f"{self.agent.happiness:.1f}%"),
            ("Fatigue:", f"{self.agent.fatigue:.1f}%"),
        ]:
            text = self.font.render(f"{label} {value}", True, self.colors['text'])
            self.screen.blit(text, (830, info_y))
            info_y += 25
            
        # Barras de estado
        self._render_stat_bar(830, 200, "Hunger", self.agent.hunger, 100)
        self._render_stat_bar(830, 225, "Energy", self.agent.energy, 100)
        self._render_stat_bar(830, 250, "Fatigue", self.agent.fatigue, 100)
    
    def _render_stat_bar(self, x, y, label, value, max_value):
        """Renderiza una barra de estado"""
        # Texto
        text = self.font.render(f"{label}:", True, self.colors['text'])
        self.screen.blit(text, (x, y))
        
        # Barra de fondo
        bar_bg = pygame.Rect(x + 60, y + 3, 100, 14)
        pygame.draw.rect(self.screen, (60, 60, 80), bar_bg, border_radius=3)
        
        # Barra de valor
        fill_width = int(100 * (value / max_value))
        bar_fill = pygame.Rect(x + 60, y + 3, fill_width, 14)
        
        # Color basado en valor (rojo para alto, verde para bajo)
        if "Hunger" in label or "Fatigue" in label:
            color = (255, int(255 * (1 - value/max_value)), 100)
        else:
            color = (int(255 * (1 - value/max_value)), 255, 100)
            
        pygame.draw.rect(self.screen, color, bar_fill, border_radius=3)
    
    def _render_memory_panel(self):
        """Renderiza información de memoria"""
        panel_rect = pygame.Rect(820, 320, 170, 370)
        pygame.draw.rect(self.screen, self.colors['panel'], panel_rect, border_radius=10)
        
        title = self.title_font.render("Memory", True, self.colors['text'])
        self.screen.blit(title, (830, 330))
        
        # Mostrar últimas memorias
        memories = list(self.agent.episodic_memory.memories)[-5:]
        mem_y = 370
        
        for i, memory in enumerate(memories):
            text = f"{memory.action}: {memory.reward:.2f}"
            rendered = self.font.render(text, True, self.colors['text'])
            self.screen.blit(rendered, (830, mem_y))
            mem_y += 20
            
        # Mostrar conceptos aprendidos
        concepts_y = 450
        concepts_title = self.font.render("Concepts:", True, self.colors['text'])
        self.screen.blit(concepts_title, (830, concepts_y))
        
        concepts = list(self.agent.semantic_memory.concepts.keys())[:5]
        for i, concept in enumerate(concepts):
            text = self.font.render(f"• {concept}", True, self.colors['text'])
            self.screen.blit(text, (840, concepts_y + 20 + i*20))
```

### **Fase 7: Loop Principal y Sistema de Eventos (Semana 9)**
```python
# main.py
import pygame
import sys
import numpy as np
from core.config import Config
from world.environment import World
from agents.baby_agent import BabyAgent
from ui.simulation_view import SimulationView
from utils.logger import SimulationLogger

class NeuroBabySimulator:
    def __init__(self):
        self.config = Config()
        self.running = False
        self.clock = pygame.time.Clock()
        self.logger = SimulationLogger("simulation_log.csv")
        
        # Inicializar mundo
        self.world = World(self.config.WORLD_WIDTH, self.config.WORLD_HEIGHT)
        
        # Añadir objetos al mundo
        self._initialize_world()
        
        # Crear agente bebé
        self.baby = BabyAgent(100, 100, "NeuroBaby-1")
        
        # Interfaz
        self.view = SimulationView(self.world, self.baby)
        
    def _initialize_world(self):
        """Inicializa el mundo con objetos"""
        # Añadir comida
        for i in range(5):
            x = np.random.randint(0, self.config.WORLD_WIDTH // 20) * 20
            y = np.random.randint(0, self.config.WORLD_HEIGHT // 20) * 20
            self.world.add_object("apple", (x, y))
        
        # Añadir peligro (fuego)
        x = np.random.randint(0, self.config.WORLD_WIDTH // 20) * 20
        y = np.random.randint(0, self.config.WORLD_HEIGHT // 20) * 20
        self.world.add_object("fire", (x, y))
        
        # Añadir cama
        x = np.random.randint(0, self.config.WORLD_WIDTH // 20) * 20
        y = np.random.randint(0, self.config.WORLD_HEIGHT // 20) * 20
        self.world.add_object("bed", (x, y))
    
    def run(self):
        """Loop principal de la simulación"""
        self.running = True
        tick_count = 0
        
        print("=== Neuro Baby Simulator ===")
        print("Controles:")
        print("  ESPACIO: Pausar/Reanudar")
        print("  R: Reiniciar simulación")
        print("  S: Guardar estado")
        print("  L: Cargar estado")
        print("  Click: Añadir comida en posición")
        print("  ESC: Salir")
        
        while self.running:
            # Manejar eventos
            for event in pygame.event.get():
                self._handle_event(event)
            
            if not self.paused:
                # Actualizar simulación
                self._update(tick_count)
                tick_count += 1
            
            # Renderizar
            self.view.render()
            
            # Control de FPS
            self.clock.tick(self.config.TICK_RATE)
            
            # Mostrar FPS en título
            if tick_count % 30 == 0:
                fps = self.clock.get_fps()
                pygame.display.set_caption(f"Neuro Baby Simulator - FPS: {fps:.1f}")
        
        pygame.quit()
        sys.exit()
    
    def _handle_event(self, event):
        """Maneja eventos de PyGame"""
        if event.type == pygame.QUIT:
            self.running = False
            
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_SPACE:
                self.paused = not self.paused
                print(f"Simulación {'pausada' if self.paused else 'reanudada'}")
            elif event.key == pygame.K_r:
                self._reset_simulation()
            elif event.key == pygame.K_s:
                self._save_state()
            elif event.key == pygame.K_l:
                self._load_state()
                
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # Añadir comida donde se hace click (modo Dios)
            if event.button == 1:  # Click izquierdo
                x, y = event.pos
                # Convertir a coordenadas de cuadrícula
                grid_x = (x // 20) * 20
                grid_y = (y // 20) * 20
                self.world.add_object("apple", (grid_x, grid_y))
                print(f"Comida añadida en ({grid_x}, {grid_y})")
    
    def _update(self, tick):
        """Actualiza la simulación por un tick"""
        # Percepción
        perception = self.baby.perceive(self.world.get_state())
        
        # Decisión
        action = self.baby.choose_action(perception)
        
        # Ejecutar acción
        reward, new_state = self._execute_action(action)
        
        # Aprender
        self.baby.update(action, reward, new_state)
        
        # Loggear
        self.logger.log_tick(tick, self.baby, action, reward)
        
        # Consolidar memoria periódicamente
        if tick % 1000 == 0:
            self.baby.episodic_memory.consolidate()
    
    def _execute_action(self, action):
        """Ejecuta una acción en el mundo y devuelve recompensa"""
        reward = 0
        
        if action == 'move_up':
            self.baby.position[1] = max(0, self.baby.position[1] - 2)
            reward = -0.01  # Pequeño costo por moverse
            
        elif action == 'move_down':
            self.baby.position[1] = min(self.config.WORLD_HEIGHT - 10, self.baby.position[1] + 2)
            reward = -0.01
            
        elif action == 'move_left':
            self.baby.position[0] = max(0, self.baby.position[0] - 2)
            reward = -0.01
            
        elif action == 'move_right':
            self.baby.position[0] = min(self.config.WORLD_WIDTH - 10, self.baby.position[0] + 2)
            reward = -0.01
            
        elif action == 'eat':
            # Comprobar si hay comida cerca
            for obj in self.world.objects:
                if obj['type'] == 'apple':
                    obj_x, obj_y = obj['position']
                    distance = np.linalg.norm(self.baby.position - np.array([obj_x + 10, obj_y + 10]))
                    
                    if distance < 20:  # Puede comer
                        self.world.objects.remove(obj)  # Eliminar manzana
                        self.baby.energy = min(100, self.baby.energy + 30)
                        self.baby.hunger = max(0, self.baby.hunger - 50)
                        reward = 1.0  # Gran recompensa por comer
                        break
        
        # Actualizar estado interno del agente
        self.baby.hunger = min(100, self.baby.hunger + 0.1)
        self.baby.energy = max(0, self.baby.energy - 0.05)
        self.baby.age += 1
        
        # Nueva percepción después de la acción
        new_perception = self.baby.perceive(self.world.get_state())
        
        return reward, new_perception
    
    def _reset_simulation(self):
        """Reinicia la simulación"""
        print("Reiniciando simulación...")
        self.__init__()
    
    def _save_state(self):
        """Guarda el estado actual de la simulación"""
        # Implementar serialización
        print("Estado guardado (no implementado completamente)")
    
    def _load_state(self):
        """Carga un estado guardado"""
        print("Estado cargado (no implementado completamente)")

if __name__ == "__main__":
    simulator = NeuroBabySimulator()
    simulator.run()
```

### **Fase 8: Herramientas de Debug y Evaluación (Semana 10)**
```python
# utils/metrics.py
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

class DevelopmentMetrics:
    def __init__(self, agent):
        self.agent = agent
        self.history = {
            'hunger': [],
            'energy': [],
            'happiness': [],
            'memory_size': [],
            'q_table_size': [],
            'ticks': []
        }
        self.learning_curves = []
        
    def record_tick(self, tick):
        """Registra métricas del tick actual"""
        self.history['hunger'].append(self.agent.hunger)
        self.history['energy'].append(self.agent.energy)
        self.history['happiness'].append(self.agent.happiness)
        self.history['memory_size'].append(len(self.agent.episodic_memory.memories))
        self.history['q_table_size'].append(len(self.agent.q_table))
        self.history['ticks'].append(tick)
    
    def plot_development(self):
        """Crea gráficos de desarrollo"""
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        
        # Gráfico 1: Necesidades básicas
        axes[0, 0].plot(self.history['ticks'], self.history['hunger'], label='Hunger', color='red')
        axes[0, 0].plot(self.history['ticks'], self.history['energy'], label='Energy', color='green')
        axes[0, 0].set_title('Necesidades Básicas')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Gráfico 2: Desarrollo cognitivo
        axes[0, 1].plot(self.history['ticks'], self.history['memory_size'], label='Memories', color='purple')
        axes[0, 1].plot(self.history['ticks'], self.history['q_table_size'], label='Q-table size', color='orange')
        axes[0, 1].set_title('Desarrollo Cognitivo')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Gráfico 3: Felicidad
        axes[0, 2].plot(self.history['ticks'], self.history['happiness'], label='Happiness', color='gold')
        axes[0, 2].set_title('Estado Emocional')
        axes[0, 2].legend()
        axes[0, 2].grid(True, alpha=0.3)
        
        # Gráfico 4: Mapa de calor de acciones (placeholder)
        axes[1, 0].text(0.5, 0.5, 'Action Heatmap\n(Próximamente)', 
                       ha='center', va='center', fontsize=12)
        axes[1, 0].axis('off')
        
        # Gráfico 5: Red semántica
        axes[1, 1].text(0.5, 0.5, 'Semantic Network\n(Próximamente)', 
                       ha='center', va='center', fontsize=12)
        axes[1, 1].axis('off')
        
        # Gráfico 6: Estadísticas de aprendizaje
        axes[1, 2].text(0.5, 0.5, 'Learning Stats\n(Próximamente)', 
                       ha='center', va='center', fontsize=12)
        axes[1, 2].axis('off')
        
        plt.tight_layout()
        plt.savefig(f'development_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
        plt.show()
```

---

## **4. Roadmap de Desarrollo (10 Semanas)**

### **Semana 1-2: Prototipo Mínimo**
- [x] Configurar entorno Python
- [x] Mundo 2D básico con PyGame
- [x] Agente que se mueve aleatoriamente
- [x] Sistema de hambre/energía básico

### **Semana 3-4: Sistema de Memoria**
- [ ] Memoria episódica (buffer de experiencias)
- [ ] Memoria semántica básica (grafo de conceptos)
- [ ] Visualización básica de memoria en UI

### **Semana 5-6: Aprendizaje Básico**
- [ ] Q-learning simple
- [ ] Sistema de recompensas por comer
- [ ] Reflejos innatos (llorar cuando hambre alta)

### **Semana 7-8: Interfaz Completa**
- [ ] Panel de información del agente
- [ ] Controles de "Dios" (añadir objetos)
- [ ] Sistema de pausa/guardado

### **Semana 9-10: Características Avanzadas**
- [ ] Consolidación de memoria (sueño)
- [ ] Aprendizaje por imitación (si hay cuidador)
- [ ] Sistema de curiosidad
- [ ] Métricas y evaluación

### **Características Futuras (Post-MVP)**
1. **Multi-agente** (social learning)
2. **Entorno 3D** con Unity/Unreal
3. **Lenguaje natural** básico (con LLMs)
4. **Desarrollo por etapas** (bebé → niño)
5. **Mundos más complejos** con física avanzada

---

## **5. Consideraciones Técnicas y Mejores Prácticas**

### **Optimización de Rendimiento**
```python
# Usar numpy para operaciones vectoriales
positions = np.array([agent.position for agent in agents])

# Implementar spatial hashing para detección de colisiones
grid_size = 50
spatial_grid = defaultdict(list)
for obj in objects:
    cell = (int(obj.x // grid_size), int(obj.y // grid_size))
    spatial_grid[cell].append(obj)
```

### **Serialización para Guardar/Cargar**
```python
import pickle
import json

def save_simulation(filename, agent, world):
    """Guarda el estado completo de la simulación"""
    data = {
        'agent': {
            'position': agent.position.tolist(),
            'energy': agent.energy,
            'q_table': agent.q_table,
            'memories': list(agent.episodic_memory.memories)
        },
        'world': world.objects,
        'timestamp': datetime.now().isoformat()
    }
    
    with open(filename, 'wb') as f:
        pickle.dump(data, f)
```

### **Testing**
```python
# tests/test_agent.py
import unittest
from agents.baby_agent import BabyAgent

class TestBabyAgent(unittest.TestCase):
    def setUp(self):
        self.agent = BabyAgent(100, 100)
    
    def test_initial_state(self):
        self.assertEqual(self.agent.energy, 100)
        self.assertEqual(self.agent.hunger, 0)
    
    def test_hunger_increase(self):
        initial_hunger = self.agent.hunger
        self.agent._update_physiology()
        self.assertGreater(self.agent.hunger, initial_hunger)
```

---

## **6. Recursos y Referencias**

### **Bibliotecas Python Recomendadas**
1. **PyGame** - Gráficos 2D y entrada
2. **NumPy** - Cálculos científicos
3. **NetworkX** - Grafos para memoria semántica
4. **Matplotlib** - Visualización de datos
5. **Pandas** - Análisis y logging

### **Lecturas Recomendadas**
1. **"Reinforcement Learning: An Introduction"** - Sutton & Barto
2. **"How to Create a Mind"** - Ray Kurzweil
3. **Artículos sobre "Cognitive Architectures"** (SOAR, ACT-R)
4. **"The Society of Mind"** - Marvin Minsky

---

## **7. Posibles Extensiones de Investigación**

1. **Integrar LLMs pequeños** para lenguaje básico
2. **Implementar atención diferenciable** para memoria
3. **Añadir emociones simuladas** con appraisal theory
4. **Crear mundos procedurales** para generalización
5. **Interfaz VR/AR** para interacción inmersiva

---

