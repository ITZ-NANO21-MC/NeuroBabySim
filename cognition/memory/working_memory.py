# cognition/memory/working_memory.py
from typing import List, Dict, Any, Optional
from collections import deque
import time

class WorkingMemory:
    """Memoria de trabajo: mantiene información temporal para procesamiento"""
    
    def __init__(self, capacity: int = 7):  # Mágico número 7 ± 2 de Miller
        self.capacity = capacity
        self.slots = deque(maxlen=capacity)
        self.active_focus = None
        self.attention_cycle = 0
        
        # Sistema de activación
        self.activations = {}
        self.decay_rate = 0.05
        
    def add(self, item: Any, importance: float = 1.0):
        """Añade un ítem a la memoria de trabajo"""
        item_data = {
            'content': item,
            'timestamp': time.time(),
            'importance': importance,
            'access_count': 0
        }
        
        self.slots.append(item_data)
        self.activations[id(item)] = 1.0
        
        # Si hay muchos ítems, eliminar los menos importantes
        if len(self.slots) > self.capacity:
            self._prune_least_important()
    
    def get_current_focus(self) -> Optional[Any]:
        """Obtiene el foco actual de atención"""
        if self.active_focus and self.active_focus in self.activations:
            return self.active_focus
        return None
    
    def set_focus(self, item: Any):
        """Establece el foco de atención en un ítem específico"""
        if any(id(item) == id(slot['content']) for slot in self.slots):
            self.active_focus = item
            # Incrementar activación del ítem enfocado
            self.activations[id(item)] = min(1.5, self.activations.get(id(item), 0) + 0.2)
    
    def retrieve(self, pattern: Dict = None) -> List[Any]:
        """Recupera ítems que coinciden con un patrón"""
        results = []
        
        for slot in self.slots:
            if self._matches_pattern(slot['content'], pattern):
                results.append(slot['content'])
                slot['access_count'] += 1
                
                # Incrementar activación por acceso
                item_id = id(slot['content'])
                self.activations[item_id] = min(1.0, 
                    self.activations.get(item_id, 0) + 0.1)
        
        return results
    
    def _matches_pattern(self, item: Any, pattern: Dict) -> bool:
        """Verifica si un ítem coincide con el patrón"""
        if pattern is None:
            return True
        
        if isinstance(item, dict):
            for key, value in pattern.items():
                if key not in item or item[key] != value:
                    return False
            return True
        
        return False
    
    def update(self):
        """Actualiza la memoria de trabajo (decaimiento de activaciones)"""
        self.attention_cycle += 1
        
        # Decaimiento de activaciones
        for item_id in list(self.activations.keys()):
            self.activations[item_id] = max(0.0, 
                self.activations[item_id] - self.decay_rate)
            
            # Eliminar ítems completamente desactivados
            if self.activations[item_id] <= 0.01:
                del self.activations[item_id]
                # También eliminar de slots si está presente
                self.slots = deque(
                    [s for s in self.slots if id(s['content']) != item_id],
                    maxlen=self.capacity
                )
    
    def _prune_least_important(self):
        """Elimina los ítems menos importantes cuando se excede la capacidad"""
        if len(self.slots) <= self.capacity:
            return
        
        # Ordenar por importancia y último acceso
        sorted_slots = sorted(self.slots, 
                            key=lambda x: (x['importance'], -x['access_count']))
        
        # Mantener solo los más importantes
        self.slots = deque(sorted_slots[:self.capacity], maxlen=self.capacity)
    
    def get_contents(self) -> List[Dict]:
        """Obtiene todo el contenido de la memoria de trabajo"""
        return [
            {
                'content': slot['content'],
                'importance': slot['importance'],
                'activation': self.activations.get(id(slot['content']), 0),
                'access_count': slot['access_count']
            }
            for slot in self.slots
        ]
    
    def clear(self):
        """Limpia la memoria de trabajo"""
        self.slots.clear()
        self.activations.clear()
        self.active_focus = None
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas de la memoria de trabajo"""
        activations = list(self.activations.values())
        
        return {
            'slot_count': len(self.slots),
            'capacity': self.capacity,
            'avg_activation': sum(activations) / len(activations) if activations else 0,
            'max_activation': max(activations) if activations else 0,
            'attention_cycle': self.attention_cycle,
            'has_focus': self.active_focus is not None
        }