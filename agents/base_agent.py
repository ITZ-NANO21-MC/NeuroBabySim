# agents/base_agent.py
import pygame
import random
import numpy as np
from core.config import Config
from core.constants import ActionType, AgentState, ObjectType

class BaseAgent:
    """Clase base para todos los agentes"""
    
    def __init__(self, x, y, name="Agent"):
        self.x = x
        self.y = y
        self.name = name
        self.size = Config.AGENT_SIZE
        
        # Estado interno
        self.energy = Config.AGENT_START_ENERGY
        self.hunger = Config.AGENT_START_HUNGER
        self.age = 0  # Ticks de edad
        self.state = AgentState.NORMAL
        
        # Estadísticas
        self.stats = {
            'steps_taken': 0,
            'apples_eaten': 0,
            'times_cried': 0,
            'distance_traveled': 0.0,
            'objects_grabbed': 0,
            'objects_dropped': 0,
            'objects_given': 0,
        }
        
        # Historial reciente
        self.recent_positions = []
        self.max_history = 100
        
        # Sistema de inventario (Fase 5)
        self.holding_object = None  # Objeto que el agente tiene en mano
        self.max_inventory = 1      # Capacidad máxima (1 objeto a la vez)
        
    def get_position(self):
        """Devuelve la posición actual"""
        return (self.x, self.y)
    
    def get_rect(self):
        """Devuelve el rectángulo PyGame del agente"""
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def update_internal_state(self):
        """Actualiza el estado interno (llamado cada tick)"""
        # Debug: imprimir hambre cada 1000 ticks
        if self.age % 1000 == 0:
            print(f"Tick {self.age}: Hunger = {self.hunger:.1f}, Energy = {self.energy:.1f}")
        
        # Metabolismo básico
        self.energy = max(0, self.energy - Config.AGENT_METABOLISM)
        self.hunger = min(100, self.hunger + Config.AGENT_HUNGER_RATE)
        
        # Actualizar estado basado en valores
        if self.energy <= 0:
            self.state = AgentState.DEAD
        elif self.hunger > 80:
            self.state = AgentState.STARVING
        elif self.hunger > 50:
            self.state = AgentState.HUNGRY
        elif self.energy < 30:
            self.state = AgentState.TIRED
        else:
            self.state = AgentState.NORMAL
        
        # Incrementar edad
        self.age += 1
        
        # Mantener historial de posiciones
        self.recent_positions.append((self.x, self.y))
        if len(self.recent_positions) > self.max_history:
            self.recent_positions.pop(0)
    
    def move(self, dx, dy, world):
        """Mueve al agente si la posición es válida"""
        new_x = self.x + dx
        new_y = self.y + dy
        
        if world.is_position_valid(new_x, new_y, self.size):
            # Calcular distancia real movida
            distance = np.sqrt(dx**2 + dy**2)
            self.stats['distance_traveled'] += distance
            
            # Costo de energía por movimiento
            self.energy = max(0, self.energy - Config.AGENT_MOVE_COST * distance)
            
            # Actualizar posición
            self.x = new_x
            self.y = new_y
            self.stats['steps_taken'] += 1
            return True
        return False
        
    def move_to_target(self, target_pos, world, speed_modifier=2.5):
        """Usa A* para navegar hacia el objetivo evitando obstáculos"""
        if not hasattr(self, '_pathfinder'):
            from cognition.motor.pathfinding import Pathfinder
            self._pathfinder = Pathfinder(world)
            self._current_path = []
            self._path_target = None
            
        # Si el objetivo cambió mucho, recalcular ruta
        if self._path_target is None or np.sqrt((self._path_target[0]-target_pos[0])**2 + (self._path_target[1]-target_pos[1])**2) > 20:
            self._path_target = target_pos
            self._current_path = self._pathfinder.find_path(self.get_position(), target_pos)
            
        if not self._current_path:
            # Fallback: intentar mover en linea recta si A* falla
            dx = target_pos[0] - self.x
            dy = target_pos[1] - self.y
            dist = np.sqrt(dx**2 + dy**2)
            if dist > 0:
                return self.move((dx/dist)*speed_modifier, (dy/dist)*speed_modifier, world)
            return False
            
        # Siguiente nodo
        next_pos = self._current_path[0]
        dx = next_pos[0] - self.x
        dy = next_pos[1] - self.y
        dist = np.sqrt(dx**2 + dy**2)
        
        # Si estamos muy cerca del nodo intermedio, pasar al siguiente
        if dist < speed_modifier:
            self._current_path.pop(0)
            if not self._current_path:
                return True # Llegamos
            next_pos = self._current_path[0]
            dx = next_pos[0] - self.x
            dy = next_pos[1] - self.y
            dist = np.sqrt(dx**2 + dy**2)
            
        if dist > 0:
            return self.move((dx/dist)*speed_modifier, (dy/dist)*speed_modifier, world)
        return False
    
    def eat(self, world):
        """Intenta comer objetos comestibles cercanos"""
        # Aumentar radio de búsqueda para facilitar comer
        search_radius = max(self.size * 3, 50)  # Mínimo 50px
        nearby_objects = world.get_nearby_objects(self.get_position(), search_radius)

        for obj in nearby_objects:
            if obj.properties.get('edible', False):
                self._last_target_id = obj.id
                # Comer el objeto
                energy_gain = obj.properties.get('energy_value', 0)
                self.energy = min(100, self.energy + energy_gain)
                # Reducir hambre proporcional al valor energético (AUMENTADO)
                hunger_reduction = energy_gain * 1.0  # 1:1 con energía (antes fijo 30)
                self.hunger = max(0, self.hunger - hunger_reduction)

                # Estadísticas
                if obj.type == ObjectType.APPLE:
                    self.stats['apples_eaten'] += 1

                # Eliminar objeto del mundo
                world.remove_object(obj)
                return True, f"Ate {obj.type.value}, +{energy_gain} energy"

        return False, "No edible objects nearby"
    
    def drink(self, world):
        """Intenta beber agua cercana"""
        search_radius = max(self.size * 3, 50)  # Mínimo 50px
        nearby_objects = world.get_nearby_objects(self.get_position(), search_radius)

        for obj in nearby_objects:
            if obj.properties.get('drinkable', False):
                self._last_target_id = obj.id
                # Beber agua (reduce hambre temporalmente)
                hydration = obj.properties.get('hydration_value', 20)
                self.hunger = max(0, self.hunger - hydration * 0.5)  # Agua reduce hambre parcialmente
                return True, "Drank water"

        return False, "No water nearby"

    def rest(self, world):
        """Descansa si está en un lugar apropiado"""
        search_radius = max(self.size * 3, 50)  # Mínimo 50px
        nearby_objects = world.get_nearby_objects(self.get_position(), search_radius)
        
        for obj in nearby_objects:
            if obj.properties.get('resting_spot', False):
                self._last_target_id = obj.id
                # Restaurar energía más rápido
                rest_efficiency = obj.properties.get('rest_efficiency', 1.0)
                self.energy = min(100, self.energy + Config.AGENT_METABOLISM * rest_efficiency * 5)
                return True, f"Resting, +{Config.AGENT_METABOLISM * rest_efficiency * 5:.2f} energy"
        
        # Descanso normal (sin cama)
        self.energy = min(100, self.energy + Config.AGENT_METABOLISM * 2)
        return True, "Resting normally"
    
    def cry(self):
        """Acción innata: llorar (llamar atención)"""
        self.stats['times_cried'] += 1
        # Llorar consume un poco de energía
        self.energy = max(0, self.energy - 0.5)
        return True, "Crying for attention"
    
    def grab_object(self, world):
        """Intenta agarrar un objeto cercano del suelo"""
        # No puede agarrar si ya tiene algo en mano
        if self.holding_object is not None:
            return False, "Already holding an object"
        
        search_radius = max(self.size * 3, 50)
        nearby_objects = world.get_nearby_objects(self.get_position(), search_radius)
        
        for obj in nearby_objects:
            if obj.properties.get('grabbable', False):
                # Retirar objeto del mundo y guardarlo en mano
                world.remove_object(obj)
                self.holding_object = obj
                self.stats['objects_grabbed'] += 1
                return True, f"Grabbed {obj.type.value}"
        
        return False, "No grabbable objects nearby"
    
    def drop_object(self, world):
        """Suelta el objeto en mano al suelo en la posición actual"""
        if self.holding_object is None:
            return False, "Not holding any object"
        
        # Colocar objeto en la posición del agente
        obj = self.holding_object
        obj.x = self.x
        obj.y = self.y
        
        # Reinsertarlo en el mundo
        world.objects.append(obj)
        world._update_object_grid()
        
        dropped_type = obj.type.value
        self.holding_object = None
        self.stats['objects_dropped'] += 1
        return True, f"Dropped {dropped_type}"
    
    def give_object_to(self, target_agent, world):
        """Entrega el objeto en mano a otro agente (lo suelta junto a él)"""
        if self.holding_object is None:
            return False, "Not holding any object"
        
        # Calcular distancia al objetivo
        dist = np.sqrt((self.x - target_agent.x)**2 + (self.y - target_agent.y)**2)
        give_radius = max(self.size * 4, 80)
        
        if dist > give_radius:
            return False, "Target too far away"
        
        # Colocar el objeto junto al agente objetivo
        obj = self.holding_object
        obj.x = target_agent.x + target_agent.size // 2
        obj.y = target_agent.y + target_agent.size // 2
        
        # Reinsertarlo en el mundo
        world.objects.append(obj)
        world._update_object_grid()
        
        given_type = obj.type.value
        self.holding_object = None
        self.stats['objects_given'] += 1
        return True, f"Gave {given_type} to {target_agent.name}"
    
    def draw(self, screen):
        """Dibuja el agente en la pantalla"""
        # Cuerpo del agente
        pygame.draw.rect(screen, Config.COLORS['agent'], self.get_rect(), border_radius=5)
        
        # Ojos (indicadores de estado)
        eye_color = (255, 255, 255)
        if self.state == AgentState.HUNGRY:
            eye_color = (255, 200, 100)
        elif self.state == AgentState.STARVING:
            eye_color = (255, 100, 100)
        elif self.state == AgentState.TIRED:
            eye_color = (100, 100, 255)
        
        # Dibujar ojos
        eye_size = self.size // 5
        left_eye = (self.x + self.size // 3, self.y + self.size // 3)
        right_eye = (self.x + 2 * self.size // 3, self.y + self.size // 3)
        
        pygame.draw.circle(screen, eye_color, left_eye, eye_size)
        pygame.draw.circle(screen, eye_color, right_eye, eye_size)
        
        # Pupilas
        pygame.draw.circle(screen, (0, 0, 0), left_eye, eye_size // 2)
        pygame.draw.circle(screen, (0, 0, 0), right_eye, eye_size // 2)
        
        # Historial de movimiento (cola)
        if len(self.recent_positions) > 1:
            points = [(x + self.size//2, y + self.size//2) for x, y in self.recent_positions[-10:]]
            if len(points) > 1:
                pygame.draw.lines(screen, (100, 100, 200, 100), False, points, 2)
        
        # Indicador de objeto en mano (Fase 5)
        if self.holding_object is not None:
            # Cuadro pequeño sobre la cabeza del agente con el color del objeto
            indicator_size = self.size // 3
            indicator_x = int(self.x + self.size // 2 - indicator_size // 2)
            indicator_y = int(self.y - indicator_size - 2)
            indicator_rect = pygame.Rect(indicator_x, indicator_y, indicator_size, indicator_size)
            
            # Dibujar fondo con color del objeto
            obj_color = self.holding_object.color
            pygame.draw.rect(screen, obj_color, indicator_rect, border_radius=2)
            pygame.draw.rect(screen, (255, 255, 255), indicator_rect, 1, border_radius=2)
            
            # Letra del tipo de objeto
            try:
                font = pygame.font.SysFont(None, max(indicator_size, 12))
                label = self.holding_object.type.value[0].upper()
                text_surf = font.render(label, True, (255, 255, 255))
                text_rect = text_surf.get_rect(center=indicator_rect.center)
                screen.blit(text_surf, text_rect)
            except Exception:
                pass  # Si la fuente falla, solo se ve el cuadro de color
