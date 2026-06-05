# world/objects.py
import pygame
import random
from core.config import Config
from core.constants import ObjectType

class GameObject:
    """Clase base para todos los objetos en el mundo"""
    
    def __init__(self, obj_type, position, properties=None):
        self.type = obj_type

        if position is None:
            raise ValueError("Position must be provided for GameObject.")
        self.x, self.y = position
        self.properties = properties or {}
        self.size = Config.GRID_SIZE
        self.id = f"{self.type.value}_{id(self)}"

        
        # Asignar color según tipo
        self.color = self._get_color()
        
    def _get_color(self):
        """Obtiene el color basado en el tipo de objeto"""
        color_map = {
            ObjectType.APPLE: Config.COLORS['apple'],
            ObjectType.FIRE: Config.COLORS['fire'],
            ObjectType.BED: Config.COLORS['bed'],
            ObjectType.WATER: Config.COLORS['water'],
            ObjectType.TREE: (34, 139, 34),
            ObjectType.ROCK: (128, 128, 128),
        }
        return color_map.get(self.type, (200, 200, 200))
    
    def get_rect(self):
        """Devuelve el rectángulo PyGame del objeto"""
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def draw(self, screen):
        """Dibuja el objeto en la pantalla"""
        pygame.draw.rect(screen, self.color, self.get_rect())
        
        # Dibujar borde para algunos objetos
        if self.type in [ObjectType.APPLE, ObjectType.FIRE]:
            pygame.draw.rect(screen, (255, 255, 255), self.get_rect(), 1)
    
    def get_position(self):
        """Devuelve la posición como tupla"""
        return (self.x, self.y)
    
    def distance_to(self, other_x, other_y):
        """Calcula distancia a otra posición"""
        return ((self.x - other_x) ** 2 + (self.y - other_y) ** 2) ** 0.5

class WorldObjectFactory:
    """Fábrica para crear objetos del mundo"""
    
    @staticmethod
    def create_object(obj_type, position=None, world_bounds=None):
        """Crea un objeto del tipo especificado"""
        if position is None:
            if world_bounds is None:
                raise ValueError("world_bounds must be provided if position is None.")
            
            # Posición aleatoria dentro de los límites
            x = random.randint(0, world_bounds[0] // Config.GRID_SIZE - 1) * Config.GRID_SIZE
            y = random.randint(0, world_bounds[1] // Config.GRID_SIZE - 1) * Config.GRID_SIZE
            position = (x, y)
        
        properties = WorldObjectFactory._get_properties(obj_type)
        return GameObject(obj_type, position, properties)
    
    @staticmethod
    def _get_properties(obj_type):
        """Devuelve propiedades específicas para cada tipo de objeto"""
        properties = {
            ObjectType.APPLE: {
                'edible': True,
                'energy_value': Config.OBJECT_ENERGY_VALUES['apple'],
                'consumable': True,
                'grabbable': True,
            },
            ObjectType.FIRE: {
                'dangerous': True,
                'damage': 10,
                'light_source': True,
                'grabbable': False,
            },
            ObjectType.BED: {
                'resting_spot': True,
                'rest_efficiency': 2.0,
                'grabbable': False,
            },
            ObjectType.WATER: {
                'drinkable': True,
                'hydration_value': 20,
                'grabbable': False,
            },
            ObjectType.TREE: {
                'obstacle': True,
                'interactable': True,
                'grabbable': False,
                'is_generator': True,
                'generates': ObjectType.APPLE,
                'generation_interval': 300,
                'generation_radius': 40,
                'generation_cooldown': 0,
                'max_nearby_apples': 3,
            },
            ObjectType.ROCK: {
                'obstacle': True,
                'interactable': False,
                'grabbable': False,
            }
        }
        return properties.get(obj_type, {})