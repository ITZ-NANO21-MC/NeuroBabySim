# cognition/memory/episodic_memory.py
import numpy as np
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import deque
import random

@dataclass
class MemoryEvent:
    """Representa un evento en la memoria episódica"""
    timestamp: float
    state_before: Dict[str, Any]  # Estado del agente antes de la acción
    action: str                   # Acción realizada
    reward: float                # Recompensa obtenida
    state_after: Dict[str, Any]  # Estado después de la acción
    importance: float = 1.0      # Importancia del evento (1.0 = normal)
    is_vicarious: bool = False   # True si es una experiencia observada de otro agente

    def __post_init__(self):
        # Calcular importancia inicial basada en recompensa
        if abs(self.reward) > 0.5:
            self.importance = min(2.0, self.importance * 1.5)
        # Las experiencias vicarias tienen importancia moderada
        if self.is_vicarious:
            self.importance = max(0.5, self.importance * 0.8)

    def to_dict(self):
        """Convierte el evento a diccionario para serialización"""
        return {
            'timestamp': self.timestamp,
            'state_before': self.state_before,
            'action': self.action,
            'reward': self.reward,
            'state_after': self.state_after,
            'importance': self.importance,
            'is_vicarious': self.is_vicarious
        }

class EpisodicMemory:
    """Memoria episódica: almacena experiencias secuenciales"""
    
    def __init__(self, max_size: int = 1000):
        self.memories = deque(maxlen=max_size)
        self.consolidation_threshold = 0.7
        self.access_count = {}  # Cuántas veces se ha accedido a cada memoria
        self.consolidated_memories = []  # Memorias consolidadas (a largo plazo)
        
    def add(self, event: MemoryEvent):
        """Añade un evento a la memoria"""
        self.memories.append(event)
        event_id = len(self.memories) - 1
        self.access_count[event_id] = 0
        
    def retrieve_by_state(self, current_state: Dict, max_results: int = 10) -> List[MemoryEvent]:
        """Recupera memorias similares al estado actual"""
        if not self.memories:
            return []
        
        similarities = []
        
        for i, memory in enumerate(self.memories):
            # Calcular similitud entre estados
            similarity = self._calculate_state_similarity(current_state, memory.state_before)
            
            # Ajustar por importancia y frecuencia de acceso
            adjusted_similarity = similarity * memory.importance
            if i in self.access_count:
                # Penalizar recuerdos muy accedidos recientemente (para diversidad)
                adjusted_similarity *= (1.0 / (1.0 + self.access_count[i] * 0.1))
            
            similarities.append((adjusted_similarity, i, memory))
        
        # Ordenar por similitud
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        # Devolver las mejores memorias
        results = []
        for _, memory_idx, memory in similarities[:max_results]:
            results.append(memory)
            # Registrar acceso
            self.access_count[memory_idx] = self.access_count.get(memory_idx, 0) + 1
        
        return results
    
    def _calculate_state_similarity(self, state1: Dict, state2: Dict) -> float:
        """Calcula similitud entre dos estados del agente"""
        similarity = 0.0
        weight_sum = 0.0
        
        # Comparar hambre (peso alto)
        if 'hunger' in state1 and 'hunger' in state2:
            hunger_diff = abs(state1['hunger'] - state2['hunger'])
            hunger_sim = 1.0 / (1.0 + hunger_diff / 10.0)  # Normalizar
            similarity += hunger_sim * 2.0
            weight_sum += 2.0
        
        # Comparar energía
        if 'energy' in state1 and 'energy' in state2:
            energy_diff = abs(state1['energy'] - state2['energy'])
            energy_sim = 1.0 / (1.0 + energy_diff / 10.0)
            similarity += energy_sim * 1.5
            weight_sum += 1.5
        
        # Comparar objetos cercanos
        if 'nearby_objects' in state1 and 'nearby_objects' in state2:
            obj_types1 = {obj['type'] for obj in state1['nearby_objects']}
            obj_types2 = {obj['type'] for obj in state2['nearby_objects']}
            
            if obj_types1 and obj_types2:
                intersection = len(obj_types1.intersection(obj_types2))
                union = len(obj_types1.union(obj_types2))
                jaccard_sim = intersection / union if union > 0 else 0.0
                similarity += jaccard_sim * 1.0
                weight_sum += 1.0
        
        # Normalizar
        return similarity / weight_sum if weight_sum > 0 else 0.0
    
    def consolidate(self, agent):
        """Consolida memorias importantes en conocimiento a largo plazo"""
        if not self.memories:
            return
        
        # Encontrar memorias importantes (recompensa alta o eventos críticos)
        important_memories = []
        for memory in self.memories:
            if memory.importance > self.consolidation_threshold:
                important_memories.append(memory)
        
        # Consolidar en memoria semántica del agente
        for memory in important_memories:
            self._extract_concepts_from_memory(memory, agent)
        
        # Limpiar accesos
        self.access_count = {i: 0 for i in range(len(self.memories))}
        
        print(f"[Memory] Consolidated {len(important_memories)} important memories")
    
    def _extract_concepts_from_memory(self, memory: MemoryEvent, agent):
        """Extrae conceptos de una memoria para almacenar en memoria semántica"""
        # Si la acción fue comer y tuvo recompensa positiva
        if memory.action == 'eat' and memory.reward > 0:
            # Buscar qué tipo de objeto se comió
            if 'nearby_objects' in memory.state_before:
                for obj in memory.state_before['nearby_objects']:
                    if obj.get('edible', False):
                        # Añadir concepto: "este objeto es comida"
                        agent.semantic_memory.add_concept(
                            name=obj['type'],
                            properties={'is_food': True, 'energy_value': obj.get('energy_value', 0)}
                        )
        
        # Si la acción tuvo recompensa negativa (peligro)
        elif memory.reward < -0.5:
            if 'nearby_objects' in memory.state_before:
                for obj in memory.state_before['nearby_objects']:
                    if obj.get('dangerous', False):
                        # Añadir concepto: "este objeto es peligroso"
                        agent.semantic_memory.add_concept(
                            name=obj['type'],
                            properties={'is_dangerous': True, 'damage': obj.get('damage', 0)}
                        )
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas de la memoria"""
        if not self.memories:
            return {'count': 0, 'avg_importance': 0, 'oldest': 0, 'newest': 0}
        
        importances = [m.importance for m in self.memories]
        timestamps = [m.timestamp for m in self.memories]
        
        return {
            'count': len(self.memories),
            'avg_importance': np.mean(importances),
            'max_importance': max(importances) if importances else 0,
            'oldest': min(timestamps) if timestamps else 0,
            'newest': max(timestamps) if timestamps else 0,
            'access_pattern': sum(self.access_count.values()) / len(self.access_count) if self.access_count else 0
        }
    
    def sample_for_replay(self, batch_size: int = 32) -> List[MemoryEvent]:
        """Muestra experiencias para replay (prioritizado por importancia)"""
        if len(self.memories) < batch_size:
            return list(self.memories)
        
        # Muestreo prioritizado basado en importancia
        importances = np.array([m.importance for m in self.memories])
        probabilities = importances / importances.sum()
        
        indices = np.random.choice(
            len(self.memories),
            size=min(batch_size, len(self.memories)),
            p=probabilities,
            replace=False
        )
        
        return [self.memories[i] for i in indices]