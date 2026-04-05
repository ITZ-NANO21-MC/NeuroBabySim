# cognition/memory/semantic_memory.py
import networkx as nx
from typing import Dict, List, Optional, Set
import json

class SemanticMemory:
    """Memoria semántica: almacena conceptos y relaciones"""
    
    def __init__(self):
        self.graph = nx.Graph()
        self.concepts = {}  # Diccionario rápido de conceptos
        self.concept_counter = 0
        
        # Conceptos innatos (pre-programados)
        self._initialize_innate_concepts()
    
    def _initialize_innate_concepts(self):
        """Inicializa conceptos pre-programados (reflejos)"""
        innate_concepts = {
            'sucking': {'action': 'innate', 'purpose': 'feeding', 'category': 'reflex'},
            'crying': {'action': 'innate', 'purpose': 'get_attention', 'category': 'communication'},
            'self': {'entity': 'agent', 'category': 'identity'},
            'hunger': {'sensation': 'internal', 'valence': 'negative', 'category': 'need'},
            'energy': {'sensation': 'internal', 'valence': 'positive', 'category': 'resource'},
        }
        
        for concept_name, properties in innate_concepts.items():
            self.add_concept(concept_name, properties)
    
    def add_concept(self, name: str, properties: Dict):
        """Añade un concepto a la memoria semántica"""
        if name not in self.graph:
            self.graph.add_node(name, **properties)
            self.concepts[name] = {
                'id': self.concept_counter,
                'properties': properties,
                'activation': 0.0,
                'last_accessed': 0
            }
            self.concept_counter += 1
    
    def update_concept(self, name: str, new_properties: Dict):
        """Actualiza las propiedades de un concepto existente"""
        if name in self.graph:
            # Actualizar propiedades
            current_props = dict(self.graph.nodes[name])
            current_props.update(new_properties)
            self.graph.add_node(name, **current_props)
            
            # Actualizar en diccionario rápido
            if name in self.concepts:
                self.concepts[name]['properties'].update(new_properties)
                # Incrementar activación
                self.concepts[name]['activation'] = min(1.0, self.concepts[name]['activation'] + 0.1)
    
    def add_relation(self, concept1: str, concept2: str,
                    relation_type: str, strength: float = 1.0):
        """Establece una relación entre dos conceptos"""
        # Añadir conceptos si no existen
        if concept1 not in self.graph:
            self.add_concept(concept1, {})
        if concept2 not in self.graph:
            self.add_concept(concept2, {})

        self.graph.add_edge(concept1, concept2,
                          relation=relation_type,
                          strength=strength)
    
    def get_concept(self, name: str) -> Optional[Dict]:
        """Obtiene un concepto por nombre"""
        if name in self.graph:
            return dict(self.graph.nodes[name])
        return None
    
    def query(self, concept: str, relation_type: Optional[str] = None) -> List[Dict]:
        """Consulta relaciones de un concepto"""
        if concept not in self.graph:
            return []
        
        results = []
        for neighbor in self.graph.neighbors(concept):
            edge_data = self.graph.get_edge_data(concept, neighbor)
            
            if relation_type is None or edge_data.get('relation') == relation_type:
                results.append({
                    'concept': neighbor,
                    'relation': edge_data.get('relation', 'unknown'),
                    'strength': edge_data.get('strength', 0.0),
                    'properties': dict(self.graph.nodes[neighbor])
                })
        
        return results
    
    def find_similar_concepts(self, properties: Dict, threshold: float = 0.6) -> List[Dict]:
        """Encuentra conceptos similares a las propiedades dadas"""
        similar = []
        
        for concept_name, concept_data in self.concepts.items():
            similarity = self._calculate_concept_similarity(
                properties, 
                concept_data['properties']
            )
            
            if similarity >= threshold:
                similar.append({
                    'name': concept_name,
                    'similarity': similarity,
                    'properties': concept_data['properties'],
                    'activation': concept_data['activation']
                })
        
        # Ordenar por similitud
        similar.sort(key=lambda x: x['similarity'], reverse=True)
        return similar
    
    def _calculate_concept_similarity(self, props1: Dict, props2: Dict) -> float:
        """Calcula similitud entre dos conjuntos de propiedades"""
        if not props1 or not props2:
            return 0.0
        
        # Contar propiedades coincidentes
        keys1 = set(props1.keys())
        keys2 = set(props2.keys())
        intersection = keys1.intersection(keys2)
        
        if not intersection:
            return 0.0
        
        similarity = 0.0
        for key in intersection:
            if props1[key] == props2[key]:
                similarity += 1.0
            elif isinstance(props1[key], (int, float)) and isinstance(props2[key], (int, float)):
                # Para valores numéricos, calcular similitud proporcional
                diff = abs(props1[key] - props2[key])
                max_val = max(abs(props1[key]), abs(props2[key]))
                if max_val > 0:
                    similarity += 1.0 / (1.0 + diff / max_val)
        
        # Normalizar
        return similarity / len(intersection)
    
    def activate_concept(self, name: str, activation_delta: float = 0.1):
        """Activa un concepto (aumenta su nivel de activación)"""
        if name in self.concepts:
            self.concepts[name]['activation'] = min(1.0, 
                self.concepts[name]['activation'] + activation_delta)
            self.concepts[name]['last_accessed'] = self.concept_counter
            self.concept_counter += 1
    
    def decay_activations(self, decay_rate: float = 0.01):
        """Reduce las activaciones de todos los conceptos (olvido)"""
        for concept_data in self.concepts.values():
            concept_data['activation'] = max(0.0, 
                concept_data['activation'] - decay_rate)
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas de la memoria semántica"""
        return {
            'total_concepts': len(self.graph),
            'total_relations': self.graph.number_of_edges(),
            'avg_degree': sum(dict(self.graph.degree()).values()) / len(self.graph) if len(self.graph) > 0 else 0,
            'categories': self._count_categories(),
            'avg_activation': sum(c['activation'] for c in self.concepts.values()) / len(self.concepts) if self.concepts else 0
        }
    
    def _count_categories(self) -> Dict:
        """Cuenta conceptos por categoría"""
        categories = {}
        for node in self.graph.nodes(data=True):
            category = node[1].get('category', 'unknown')
            categories[category] = categories.get(category, 0) + 1
        return categories
    
    def to_json(self) -> str:
        """Serializa la memoria semántica a JSON"""
        data = {
            'concepts': {},
            'relations': []
        }
        
        # Conceptos
        for node in self.graph.nodes(data=True):
            data['concepts'][node[0]] = node[1]
        
        # Relaciones
        for edge in self.graph.edges(data=True):
            data['relations'].append({
                'source': edge[0],
                'target': edge[1],
                'relation': edge[2].get('relation', 'unknown'),
                'strength': edge[2].get('strength', 1.0)
            })
        
        return json.dumps(data, indent=2)
