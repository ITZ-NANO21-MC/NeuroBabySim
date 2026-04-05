# cognition/perception/vision.py
import numpy as np
import time
from typing import List, Dict, Tuple
from core.constants import ObjectType

class VisualPerception:
    """Sistema de percepción visual del agente"""
    
    def __init__(self, fov_radius: float = 150.0, resolution: int = 8):
        self.fov_radius = fov_radius
        self.resolution = resolution  # Número de sectores angulares
        self.memory_decay = 0.1  # Decaimiento de memoria visual
        
        # Memoria visual a corto plazo
        self.visual_buffer = {}
        self.last_perception = {}
        
    def perceive(self, agent_position: Tuple[float, float], 
                world_objects: List[Dict]) -> Dict:
        """Procesa la percepción visual del entorno"""
        x, y = agent_position
        
        # Dividir el campo visual en sectores
        sectors = self._create_visual_sectors(x, y)
        
        # Procesar objetos en cada sector
        perceived_objects = []
        sector_occupancy = {i: [] for i in range(self.resolution)}
        
        for obj in world_objects:
            obj_x, obj_y = obj['position']
            distance = np.sqrt((obj_x - x) ** 2 + (obj_y - y) ** 2)
            
            # Solo objetos dentro del campo visual
            if distance <= self.fov_radius:
                # Calcular ángulo relativo al agente
                angle = np.arctan2(obj_y - y, obj_x - x)
                angle_deg = np.degrees(angle) % 360
                
                # Determinar sector
                sector = int((angle_deg / 360) * self.resolution) % self.resolution
                
                # Calcular prominencia (objetos más cercanos son más prominentes)
                prominence = 1.0 / (1.0 + distance / 50.0)
                
                perceived_obj = {
                    'type': obj['type'].value if hasattr(obj['type'], 'value') else str(obj['type']),
                    'position': (obj_x, obj_y),
                    'distance': distance,
                    'angle': angle_deg,
                    'sector': sector,
                    'prominence': prominence,
                    'properties': obj.get('properties', {})
                }
                
                perceived_objects.append(perceived_obj)
                sector_occupancy[sector].append(perceived_obj)
        
        # Actualizar buffer visual
        self._update_visual_buffer(perceived_objects)
        
        # Detectar cambios importantes
        changes = self._detect_changes(perceived_objects)
        
        # Agrupar objetos por tipo
        object_groups = self._group_by_type(perceived_objects)
        
        # Calcular características visuales abstractas
        visual_features = {
            'object_density': len(perceived_objects) / (np.pi * self.fov_radius ** 2) * 10000,
            'food_present': any('edible' in obj.get('properties', {}) for obj in perceived_objects),
            'danger_present': any('dangerous' in obj.get('properties', {}) for obj in perceived_objects),
            'closest_object': min([o['distance'] for o in perceived_objects]) if perceived_objects else None,
            'sector_occupancy': sector_occupancy
        }
        
        perception = {
            'raw_objects': perceived_objects,
            'object_groups': object_groups,
            'visual_features': visual_features,
            'changes': changes,
            'timestamp': time.time()
        }
        
        self.last_perception = perception
        return perception
    
    def _create_visual_sectors(self, x: float, y: float) -> List[Dict]:
        """Divide el campo visual en sectores"""
        sectors = []
        angle_step = 360 / self.resolution
        
        for i in range(self.resolution):
            start_angle = i * angle_step
            end_angle = (i + 1) * angle_step
            
            sectors.append({
                'id': i,
                'start_angle': start_angle,
                'end_angle': end_angle,
                'center_angle': (start_angle + end_angle) / 2
            })
        
        return sectors
    
    def _update_visual_buffer(self, current_objects: List[Dict]):
        """Actualiza el buffer de memoria visual"""
        current_time = time.time()
        
        # Decaimiento de objetos antiguos
        for obj_id in list(self.visual_buffer.keys()):
            obj_data = self.visual_buffer[obj_id]
            time_diff = current_time - obj_data['last_seen']
            
            # Decaimiento exponencial
            decay = np.exp(-self.memory_decay * time_diff)
            if decay < 0.01:  # Eliminar si casi olvidado
                del self.visual_buffer[obj_id]
            else:
                obj_data['salience'] *= decay
                self.visual_buffer[obj_id] = obj_data
        
        # Actualizar o añadir objetos actuales
        for obj in current_objects:
            obj_id = self._generate_object_id(obj)
            
            if obj_id in self.visual_buffer:
                # Actualizar objeto existente
                self.visual_buffer[obj_id]['last_seen'] = current_time
                self.visual_buffer[obj_id]['salience'] = min(1.0, 
                    self.visual_buffer[obj_id]['salience'] + 0.2)
            else:
                # Añadir nuevo objeto
                self.visual_buffer[obj_id] = {
                    'object': obj,
                    'first_seen': current_time,
                    'last_seen': current_time,
                    'salience': obj['prominence'],
                    'seen_count': 1
                }
    
    def _generate_object_id(self, obj: Dict) -> str:
        """Genera un ID único para un objeto visual"""
        obj_type = obj['type']
        pos = obj['position']
        return f"{obj_type}_{int(pos[0])}_{int(pos[1])}"
    
    def _detect_changes(self, current_objects: List[Dict]) -> Dict:
        """Detecta cambios importantes en la escena visual"""
        changes = {
            'new_objects': [],
            'disappeared_objects': [],
            'moved_objects': []
        }
        
        # Identificar objetos nuevos
        current_ids = {self._generate_object_id(obj) for obj in current_objects}
        buffer_ids = set(self.visual_buffer.keys())
        
        new_ids = current_ids - buffer_ids
        disappeared_ids = buffer_ids - current_ids
        
        for obj_id in new_ids:
            # Encontrar el objeto correspondiente
            for obj in current_objects:
                if self._generate_object_id(obj) == obj_id:
                    changes['new_objects'].append(obj)
                    break
        
        for obj_id in disappeared_ids:
            changes['disappeared_objects'].append(self.visual_buffer[obj_id]['object'])
        
        return changes
    
    def _group_by_type(self, objects: List[Dict]) -> Dict:
        """Agrupa objetos por tipo"""
        groups = {}
        
        for obj in objects:
            obj_type = obj['type']
            if obj_type not in groups:
                groups[obj_type] = []
            groups[obj_type].append(obj)
        
        # Ordenar grupos por número de objetos
        sorted_groups = dict(sorted(groups.items(), 
                                   key=lambda x: len(x[1]), 
                                   reverse=True))
        return sorted_groups
    
    def get_salient_objects(self, threshold: float = 0.3) -> List[Dict]:
        """Obtiene objetos visualmente salientes"""
        salient = []
        
        for obj_data in self.visual_buffer.values():
            if obj_data['salience'] >= threshold:
                salient.append({
                    'object': obj_data['object'],
                    'salience': obj_data['salience'],
                    'age': time.time() - obj_data['first_seen']
                })
        
        # Ordenar por prominencia
        salient.sort(key=lambda x: x['salience'], reverse=True)
        return salient
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas del sistema visual"""
        return {
            'buffer_size': len(self.visual_buffer),
            'fov_radius': self.fov_radius,
            'resolution': self.resolution,
            'avg_salience': np.mean([d['salience'] for d in self.visual_buffer.values()]) if self.visual_buffer else 0,
            'last_perception_time': self.last_perception.get('timestamp', 0)
        }