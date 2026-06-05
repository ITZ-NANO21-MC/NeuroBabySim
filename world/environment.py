# world/environment.py
import pygame
import random
import numpy as np
from core.config import Config
from core.constants import ObjectType
from world.objects import WorldObjectFactory

class World:
    """Clase principal del mundo simulado"""
    
    def __init__(self, width, height, regeneration_config=None):
        self.width = width
        self.height = height
        self.objects = []
        self.time_of_day = 0  # 0-1, donde 0 es amanecer, 0.5 es mediodía, 1 es noche
        self.day_count = 0
        self.tick_count = 0  # Contador de ticks para regeneración

        # Configuración de regeneración (valores por defecto)
        self.regeneration_config = regeneration_config or {
            'apple': {'min_count': 8, 'max_count': 15, 'regenerate_every': 50, 'target_count': 12},
            'water': {'min_count': 2, 'max_count': 5, 'regenerate_every': 200, 'target_count': 3},
            'bed': {'min_count': 1, 'max_count': 3, 'regenerate_every': 500, 'target_count': 2},
            'fire': {'min_count': 1, 'max_count': 3, 'regenerate_every': 300, 'target_count': 2},
        }

        # Crear objetos iniciales
        self._create_initial_objects()
        
        # Grid para detección eficiente de colisiones
        self.grid_cell_size = Config.GRID_SIZE * 2
        self.grid_width = width // self.grid_cell_size + 1
        self.grid_height = height // self.grid_cell_size + 1
        self.object_grid = [[[] for _ in range(self.grid_height)] 
                           for _ in range(self.grid_width)]
        self._update_object_grid()
    
    def _create_initial_objects(self):
        """Crea los objetos iniciales en el mundo"""
        # Crear manzanas (comida)
        for _ in range(8):
            obj = WorldObjectFactory.create_object(
                ObjectType.APPLE,
                world_bounds=(self.width, self.height)
            )
            self.objects.append(obj)
        
        # Crear fuego (peligro)
        for _ in range(2):
            obj = WorldObjectFactory.create_object(
                ObjectType.FIRE,
                world_bounds=(self.width, self.height)
            )
            self.objects.append(obj)
        
        # Crear cama (descanso)
        obj = WorldObjectFactory.create_object(
            ObjectType.BED,
            world_bounds=(self.width, self.height)
        )
        self.objects.append(obj)
        
        # Crear agua
        for _ in range(3):
            obj = WorldObjectFactory.create_object(
                ObjectType.WATER,
                world_bounds=(self.width, self.height)
            )
            self.objects.append(obj)
        
        # Crear árboles (obstáculos)
        for _ in range(5):
            obj = WorldObjectFactory.create_object(
                ObjectType.TREE,
                world_bounds=(self.width, self.height)
            )
            self.objects.append(obj)
    
    def _update_object_grid(self):
        """Actualiza la cuadrícula espacial para detección eficiente"""
        # Limpiar grid
        self.object_grid = [[[] for _ in range(self.grid_height)] 
                           for _ in range(self.grid_width)]
        
        # Colocar objetos en grid
        for obj in self.objects:
            grid_x = int(obj.x // self.grid_cell_size)
            grid_y = int(obj.y // self.grid_cell_size)
            if 0 <= grid_x < self.grid_width and 0 <= grid_y < self.grid_height:
                self.object_grid[grid_x][grid_y].append(obj)
    
    def get_nearby_objects(self, position, radius):
        """Obtiene objetos cerca de una posición usando spatial hashing"""
        x, y = position
        nearby = []
        
        # Calcular rango de celdas grid a verificar
        cell_radius = int(radius // self.grid_cell_size) + 1
        center_cell_x = int(x // self.grid_cell_size)
        center_cell_y = int(y // self.grid_cell_size)
        
        for dx in range(-cell_radius, cell_radius + 1):
            for dy in range(-cell_radius, cell_radius + 1):
                cell_x = center_cell_x + dx
                cell_y = center_cell_y + dy
                
                if 0 <= cell_x < self.grid_width and 0 <= cell_y < self.grid_height:
                    for obj in self.object_grid[cell_x][cell_y]:
                        if obj.distance_to(x, y) <= radius:
                            nearby.append(obj)
        
        return nearby
    
    def add_object(self, obj_type, position):
        """Añade un nuevo objeto al mundo"""
        obj = WorldObjectFactory.create_object(obj_type, position)
        self.objects.append(obj)
        self._update_object_grid()
        return obj
    
    def remove_object(self, obj):
        """Elimina un objeto del mundo"""
        if obj in self.objects:
            self.objects.remove(obj)
            self._update_object_grid()
            return True
        return False
    
    def update(self, delta_time=1.0):
        """Actualiza el estado del mundo"""
        # Avanzar tiempo del día
        self.time_of_day = (self.time_of_day + delta_time / Config.DAY_LENGTH) % 1.0
        if self.time_of_day < delta_time / Config.DAY_LENGTH:
            self.day_count += 1

        # Avanzar contador de ticks
        self.tick_count += 1

        # Regeneración periódica de objetos basada en configuración
        self._regenerate_objects()
        
        # Procesar objetos que actúan como generadores (ej. árboles que dan manzanas)
        self._tick_generators()

    def _regenerate_objects(self):
        """Regenera objetos del mundo basándose en configuración de regeneración"""
        for obj_type, config in self.regeneration_config.items():
            # Contar objetos actuales de este tipo
            current_count = len([o for o in self.objects if o.type.value == obj_type])
            
            # Si estamos por debajo del mínimo y es hora de regenerar
            if current_count < config['min_count']:
                if self.tick_count % config['regenerate_every'] == 0:
                    # Regenerar hasta alcanzar target_count
                    target = min(config['target_count'], config['max_count'])
                    to_add = target - current_count
                    
                    type_map = {
                        'apple': ObjectType.APPLE,
                        'water': ObjectType.WATER,
                        'bed': ObjectType.BED,
                        'fire': ObjectType.FIRE,
                    }
                    
                    obj_type_enum = type_map.get(obj_type)
                    if obj_type_enum:
                        for _ in range(to_add):
                            obj = WorldObjectFactory.create_object(
                                obj_type_enum,
                                world_bounds=(self.width, self.height)
                            )
                            self.objects.append(obj)
                        
                        self._update_object_grid()
    
    def _tick_generators(self):
        """Procesa los objetos que actúan como generadores de otros objetos"""
        generators = [obj for obj in self.objects if obj.properties.get('is_generator', False)]
        
        for gen in generators:
            # Reducir cooldown
            cooldown = gen.properties.get('generation_cooldown', 0)
            if cooldown > 0:
                gen.properties['generation_cooldown'] = cooldown - 1
                continue
            
            # Si el cooldown terminó, intentar generar
            generated_type = gen.properties.get('generates')
            max_nearby = gen.properties.get('max_nearby_apples', 3)
            gen_radius = gen.properties.get('generation_radius', 40)
            
            if not generated_type:
                continue
                
            # Contar objetos del tipo generado cerca del generador
            nearby = self.get_nearby_objects(gen.get_position(), gen_radius)
            current_count = sum(1 for obj in nearby if obj.type == generated_type)
            
            if current_count < max_nearby:
                # Generar nuevo objeto
                angle = random.uniform(0, 2 * np.pi)
                dist = random.uniform(gen.size, gen_radius)
                new_x = gen.x + dist * np.cos(angle)
                new_y = gen.y + dist * np.sin(angle)
                
                # Asegurar que esté dentro del mundo
                new_x = max(0, min(self.width - Config.GRID_SIZE, new_x))
                new_y = max(0, min(self.height - Config.GRID_SIZE, new_y))
                
                # Crear y añadir el objeto
                new_obj = WorldObjectFactory.create_object(generated_type, position=(new_x, new_y))
                self.objects.append(new_obj)
                self._update_object_grid()
                
            # Resetear cooldown
            gen.properties['generation_cooldown'] = gen.properties.get('generation_interval', 300)
    
    def get_ambient_light(self):
        """Calcula el color de luz ambiental basado en la hora"""
        # Interpolar entre día y noche
        brightness = 0.5 + 0.5 * np.cos(self.time_of_day * 2 * np.pi)
        brightness = max(0.3, min(1.0, brightness))
        
        day_color = np.array(Config.DAY_COLOR)
        night_color = np.array(Config.NIGHT_COLOR)
        
        ambient_color = night_color + (day_color - night_color) * brightness
        return tuple(ambient_color.astype(int))
    
    def draw(self, screen):
        """Dibuja el mundo en la pantalla"""
        # Fondo con gradiente día/noche
        ambient_color = self.get_ambient_light()
        screen.fill(ambient_color)
        
        # Dibujar grid (opcional, para debug)
        if False:  # Cambiar a True para ver grid
            for x in range(0, self.width, Config.GRID_SIZE):
                pygame.draw.line(screen, Config.COLORS['grid'], 
                               (x, 0), (x, self.height), 1)
            for y in range(0, self.height, Config.GRID_SIZE):
                pygame.draw.line(screen, Config.COLORS['grid'],
                               (0, y), (self.width, y), 1)
        
        # Dibujar objetos
        for obj in self.objects:
            obj.draw(screen)
    
    def is_position_valid(self, x, y, agent_size=None):
        """Verifica si una posición es válida (no colisiona con obstáculos)"""
        if agent_size is None:
            agent_size = Config.AGENT_SIZE
        
        # Verificar límites del mundo
        if x < 0 or x + agent_size > self.width:
            return False
        if y < 0 or y + agent_size > self.height:
            return False
        
        # Verificar colisiones con obstáculos
        test_rect = pygame.Rect(x, y, agent_size, agent_size)
        for obj in self.get_nearby_objects((x, y), agent_size * 2):
            if obj.properties.get('obstacle', False):
                if test_rect.colliderect(obj.get_rect()):
                    return False
        
        return True