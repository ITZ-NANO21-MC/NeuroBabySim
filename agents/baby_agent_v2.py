# agents/baby_agent_v2.py
import random
import numpy as np
import time
from typing import Dict, List, Tuple

from core.config import Config
from core.constants import ActionType, AgentState, ObjectType
from agents.base_agent import BaseAgent

# Importar nuevos sistemas cognitivos
from cognition.memory.episodic_memory import EpisodicMemory, MemoryEvent
from cognition.memory.semantic_memory import SemanticMemory
from cognition.memory.working_memory import WorkingMemory
from cognition.perception.vision import VisualPerception
from cognition.perception.interoception import InteroceptivePerception
from cognition.learning.reinforcement import QLearning
from cognition.learning.curiosity import CuriosityModule

class BabyAgentV2(BaseAgent):
    """Agente bebé mejorado con sistemas cognitivos completos"""
    
    def __init__(self, x, y, name="NeuroBaby-2"):
        super().__init__(x, y, name)

        # Parámetros de aprendizaje (deben definirse antes de inicializar sistemas cognitivos)
        self.learning_params = {
            'q_learning_rate': 0.1,
            'discount_factor': 0.95,
            'exploration_rate': 0.3,
            'curiosity_weight': 0.5,
            'memory_consolidation_interval': 200  # Ticks (REDUCIDO de 1000)
        }

        # Inicializar sistemas cognitivos
        self._init_cognitive_systems()

        # Estado cognitivo
        self.cognitive_state = {
            'attention_cycle': 0,
            'learning_enabled': True,
            'consolidation_pending': False,
            'last_decision_time': time.time(),
            'decision_count': 0
        }
        
        print(f"[Agent] {name} initialized with cognitive systems")
    
    def _init_cognitive_systems(self):
        """Inicializa todos los sistemas cognitivos"""
        # Sistemas de memoria
        self.episodic_memory = EpisodicMemory(max_size=1000)
        self.semantic_memory = SemanticMemory()
        self.working_memory = WorkingMemory(capacity=7)
        
        # Sistemas de percepción
        self.visual_perception = VisualPerception(fov_radius=150.0, resolution=8)
        self.interoception = InteroceptivePerception()
        
        # Espacio de acciones ampliado con navegación y evasión de peligro
        action_space = [
            'move_up', 'move_down', 'move_left', 'move_right',
            'eat', 'drink', 'rest', 'cry', 'explore',
            # Acciones de navegación hacia objetos
            'navigate_to_food', 'navigate_to_bed', 'navigate_to_water',
            # Acción de evasión de peligro
            'navigate_away_danger'
        ]
        
        # Sistemas de aprendizaje
        self.q_learning = QLearning(
            state_size=10,  # Tamaño aproximado del estado
            action_space=action_space,
            learning_rate=self.learning_params['q_learning_rate'],
            discount_factor=self.learning_params['discount_factor'],
            exploration_rate=self.learning_params['exploration_rate']
        )
        
        self.curiosity_module = CuriosityModule(
            novelty_threshold=0.7,
            curiosity_decay=0.99
        )
        
        # Estado previo para aprendizaje
        self.previous_state = None
        self.previous_action = None

        # Estado previo de necesidades para cálculo de recompensas
        self.previous_hunger = self.hunger
        self.previous_energy = self.energy
    
    def perceive(self, world_objects: List) -> Dict:
        """Procesa percepciones del entorno usando sistemas cognitivos"""
        perception = {}

        # Percepción visual
        visual_perception = self.visual_perception.perceive(
            self.get_position(),
            world_objects
        )
        perception['visual'] = visual_perception

        # Rastrear distancia al fuego más cercano para recompensas
        from core.constants import ObjectType
        agent_pos = self.get_position()
        min_fire_dist = float('inf')
        for obj_data in visual_perception.get('raw_objects', []):
            if obj_data.get('type') == ObjectType.FIRE:
                if obj_data['distance'] < min_fire_dist:
                    min_fire_dist = obj_data['distance']
        # Si no hay fuego visible en percepción, buscar en todos los objetos
        if min_fire_dist == float('inf'):
            for obj in world_objects:
                if isinstance(obj, dict) and obj.get('type') == ObjectType.FIRE:
                    from core.constants import ObjectType
                    obj_pos = obj.get('position', (0, 0))
                    dist = ((obj_pos[0] - agent_pos[0])**2 + (obj_pos[1] - agent_pos[1])**2)**0.5
                    if dist < min_fire_dist:
                        min_fire_dist = dist
        self._last_fire_distance = min_fire_dist

        # Percepción interna (interocepción)
        internal_state = {
            'hunger': self.hunger,
            'energy': self.energy
        }
        interoceptive_perception = self.interoception.perceive(internal_state)
        perception['interoceptive'] = interoceptive_perception
        
        # Extraer objetos cercanos para estado (radio aumentado para navegación)
        nearby_objects = []
        for obj in visual_perception['raw_objects']:
            if obj['distance'] < 200:  # Radio aumentado de 100 a 200px
                nearby_objects.append({
                    'type': obj['type'],
                    'distance': obj['distance'],
                    'properties': obj['properties']
                })
        
        # Estado combinado para Q-learning
        combined_state = self._create_combined_state(
            internal_state,
            nearby_objects,
            interoceptive_perception
        )
        perception['combined_state'] = combined_state
        
        # Almacenar en memoria de trabajo
        self.working_memory.add({
            'type': 'perception',
            'content': perception,
            'timestamp': time.time()
        }, importance=0.7)
        
        return perception
    
    def _create_combined_state(self, internal_state: Dict,
                              nearby_objects: List,
                              sensations: Dict) -> Tuple:
        """Crea un estado combinado para Q-learning con información de navegación"""
        state_features = []

        # Características internas (discretizadas)
        state_features.append(min(9, int(internal_state['hunger'] / 10)))  # 0-9
        state_features.append(min(9, int(internal_state['energy'] / 10)))  # 0-9

        # Calcular distancias mínimas a objetos importantes
        min_distances = {
            'apple': float('inf'),
            'fire': float('inf'),
            'bed': float('inf'),
            'water': float('inf'),
        }

        for obj in nearby_objects:
            obj_type = obj['type']
            distance = obj['distance']
            if obj_type in min_distances and distance < min_distances[obj_type]:
                min_distances[obj_type] = distance

        # Discretizar distancias en categorías:
        # 0 = presente y muy cerca (<25px), 1 = cerca (25-50px), 2 = lejos (50-100px), 3 = muy lejos (>100px), 4 = no visible
        for obj_type in ['apple', 'fire', 'bed', 'water']:
            dist = min_distances[obj_type]
            if dist == float('inf'):
                state_features.append(4)  # No visible
            elif dist < 25:
                state_features.append(0)  # Muy cerca (alcanzable)
            elif dist < 50:
                state_features.append(1)  # Cerca
            elif dist < 100:
                state_features.append(2)  # Lejos
            else:
                state_features.append(3)  # Muy lejos

        # Presencia de tipos de objetos (one-hot simplificado) para compatibilidad
        object_types = {obj['type'] for obj in nearby_objects}
        for obj_type in ['apple', 'fire', 'bed', 'water']:
            state_features.append(1 if obj_type in object_types else 0)

        # Sensaciones importantes
        state_features.append(1 if sensations.get('critical', {}).get('in_pain', False) else 0)
        state_features.append(1 if sensations.get('hunger', 0) > 0.7 else 0)
        state_features.append(1 if sensations.get('fatigue', 0) > 0.7 else 0)
        
        # Distancia al objeto más cercano (discretizada)
        if nearby_objects:
            min_distance = min(obj['distance'] for obj in nearby_objects)
            state_features.append(min(4, int(min_distance / 50)))  # 0-4
        else:
            state_features.append(5)  # Sin objetos cercanos
        
        return tuple(state_features)
    
    def choose_action(self, perception: Dict) -> Tuple[str, Dict]:
        """Elige una acción usando sistemas cognitivos integrados"""
        self.cognitive_state['decision_count'] += 1
        self.cognitive_state['last_decision_time'] = time.time()
        
        # Extraer estado combinado
        current_state = perception['combined_state']
        
        # Consultar memoria episódica para experiencias similares
        memory_context = {
            'hunger': self.hunger,
            'energy': self.energy,
            'nearby_objects': perception['visual']['raw_objects']
        }
        
        similar_memories = self.episodic_memory.retrieve_by_state(
            memory_context, 
            max_results=3
        )
        
        # Usar memorias para influenciar decisión
        memory_influence = self._get_memory_influence(similar_memories)
        
        # Decidir si explorar basado en curiosidad
        should_explore = self.curiosity_module.should_explore(
            base_exploration_rate=self.learning_params['exploration_rate']
        )
        
        # Elegir acción usando Q-learning (con memoria y curiosidad)
        if self.cognitive_state['learning_enabled']:
            action_idx, action_str, is_exploration = self.q_learning.choose_action(
                current_state, 
                use_epsilon=should_explore
            )
        else:
            # Fallback a comportamiento aleatorio
            action_str = random.choice(self.q_learning.action_space)
            action_idx = self.q_learning.action_space.index(action_str)
            is_exploration = True
        
        # Ajustar acción basado en memoria si hay influencia fuerte
        if memory_influence.get('strength', 0) > 0.7:
            suggested_action = memory_influence.get('suggested_action')
            if suggested_action in self.q_learning.action_space:
                action_str = suggested_action
                action_idx = self.q_learning.action_space.index(action_str)
        
        # Información de decisión
        decision_info = {
            'action': action_str,
            'is_exploration': is_exploration,
            'q_value': self.q_learning.get_state_value(current_state),
            'memory_influence': memory_influence,
            'similar_memories_count': len(similar_memories),
            'curiosity_level': self.curiosity_module.current_curiosity,
            'state_features': current_state
        }
        
        # Almacenar en memoria de trabajo
        self.working_memory.add({
            'type': 'decision',
            'content': decision_info,
            'timestamp': time.time()
        }, importance=0.8)
        
        return action_str, decision_info
    
    def _get_memory_influence(self, similar_memories: List[MemoryEvent]) -> Dict:
        """Calcula influencia de memorias similares en la decisión"""
        if not similar_memories:
            return {'strength': 0, 'suggested_action': None}
        
        # Agrupar por acción y calcular recompensa promedio
        action_rewards = {}
        
        for memory in similar_memories:
            action = memory.action
            reward = memory.reward
            
            if action not in action_rewards:
                action_rewards[action] = []
            action_rewards[action].append(reward)
        
        # Encontrar mejor acción basada en memorias
        best_action = None
        best_avg_reward = -float('inf')
        
        for action, rewards in action_rewards.items():
            avg_reward = np.mean(rewards)
            if avg_reward > best_avg_reward:
                best_avg_reward = avg_reward
                best_action = action
        
        # Calcular fuerza de influencia (basada en número y calidad de memorias)
        strength = min(1.0, len(similar_memories) / 10.0) * (best_avg_reward + 1) / 2
        
        return {
            'strength': strength,
            'suggested_action': best_action,
            'avg_reward': best_avg_reward,
            'memory_count': len(similar_memories)
        }
    
    def execute_action(self, action: str, world) -> Tuple[bool, str, float]:
        """Ejecuta una acción y aprende del resultado"""
        # Ejecutar acción (despacho basado en tipo de acción)
        if action == 'move_up':
            success = self.move(0, -Config.AGENT_SPEED, world)
            msg = "Moving up" if success else "Blocked moving up"
        elif action == 'move_down':
            success = self.move(0, Config.AGENT_SPEED, world)
            msg = "Moving down" if success else "Blocked moving down"
        elif action == 'move_left':
            success = self.move(-Config.AGENT_SPEED, 0, world)
            msg = "Moving left" if success else "Blocked moving left"
        elif action == 'move_right':
            success = self.move(Config.AGENT_SPEED, 0, world)
            msg = "Moving right" if success else "Blocked moving right"
        elif action == 'eat':
            # Verificar si hay comida cerca antes de intentar comer
            from core.constants import ObjectType
            closest_food = None
            min_dist = float('inf')
            agent_pos = self.get_position()
            
            for obj in world.objects:
                if obj.type == ObjectType.APPLE:
                    dist = obj.distance_to(agent_pos[0], agent_pos[1])
                    if dist < min_dist:
                        min_dist = dist
                        closest_food = obj
            
            # Si la comida está lejos, navegar hacia ella en lugar de intentar comer
            if closest_food is None or min_dist > 50:
                success, msg = self._navigate_towards('apple', world)
            else:
                # Está lo suficientemente cerca, intentar comer
                success, msg = self.eat(world)
        elif action == 'drink':
            # Smart drink: verificar si hay agua cerca antes de intentar beber
            from core.constants import ObjectType
            closest_water = None
            min_dist = float('inf')
            agent_pos = self.get_position()

            for obj in world.objects:
                if obj.type == ObjectType.WATER:
                    dist = obj.distance_to(agent_pos[0], agent_pos[1])
                    if dist < min_dist:
                        min_dist = dist
                        closest_water = obj

            # Si el agua está lejos, navegar hacia ella
            if closest_water is None or min_dist > 50:
                success, msg = self._navigate_towards('water', world)
            else:
                # Está lo suficientemente cerca, intentar beber
                success, msg = self.drink(world)
        elif action == 'rest':
            success, msg = self.rest(world)
        elif action == 'cry':
            success, msg = self.cry()
        elif action == 'explore':
            # Explorar: movimiento aleatorio
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx, dy, world)
            msg = f"Exploring ({dx:.1f}, {dy:.1f})"
        # Acciones de navegación hacia objetos
        elif action == 'navigate_to_food':
            success, msg = self._navigate_towards('apple', world)
        elif action == 'navigate_to_bed':
            success, msg = self._navigate_towards('bed', world)
        elif action == 'navigate_to_water':
            success, msg = self._navigate_towards('water', world)
        elif action == 'navigate_away_danger':
            success, msg = self._navigate_away_from('fire', world)
        else:
            success = False
            msg = f"Unknown action: {action}"
        
        # Calcular recompensa
        reward = self._calculate_reward(action, success, msg)
        
        # Añadir bonificación de curiosidad si es exploración
        if 'explor' in action.lower():
            curiosity_bonus = self.curiosity_module.get_exploration_bonus(
                self._get_current_state_dict()
            )
            # Bonus adicional por estar cerca de obstáculos
            obstacle_bonus = self._get_obstacle_curiosity_bonus(world)
            reward += curiosity_bonus + obstacle_bonus
        
        # Aprender si hay estado previo
        if (self.previous_state is not None and 
            self.previous_action is not None and
            self.cognitive_state['learning_enabled']):
            
            # Obtener estado actual
            current_state = self._get_current_state_tuple()
            
            # Aprender con Q-learning
            action_idx = self.q_learning.action_space.index(action)
            self.q_learning.learn(
                self.previous_state,
                action_idx,
                reward,
                current_state,
                done=False
            )
            
            # Actualizar módulo de curiosidad
            self.curiosity_module.update(
                self._get_current_state_dict(),
                reward
            )
            
            # Experiencia replay ocasional
            if random.random() < 0.1:  # 10% de probabilidad
                self.q_learning.experience_replay(batch_size=16)
        
        # Almacenar en memoria episódica
        memory_event = MemoryEvent(
            timestamp=time.time(),
            state_before=self._get_current_state_dict(),
            action=action,
            reward=reward,
            state_after=self._get_current_state_dict(),  # Se actualizará después
            importance=abs(reward)  # Más importante si recompensa grande
        )
        
        # Atributos extra para persistencia en SQLite
        memory_event.location = self.get_position()
        memory_event.object_id = getattr(self, '_last_target_id', None)
        
        # Obtener emocion de manera segura (V3 tiene emotional_machine, V2 no)
        em_machine = getattr(self, 'emotional_machine', None)
        if em_machine:
            memory_event.emotion_context = em_machine.state.value if hasattr(em_machine.state, 'value') else str(em_machine.state)
        else:
            memory_event.emotion_context = ""
            
        self.episodic_memory.add(memory_event)
        
        # Actualizar estado previo
        self.previous_state = self._get_current_state_tuple()
        self.previous_action = action

        # Actualizar valores previos de necesidades
        self.previous_hunger = self.hunger
        self.previous_energy = self.energy

        return success, msg, reward

    def _navigate_towards(self, object_type: str, world) -> Tuple[bool, str]:
        """Mueve al agente hacia el objeto más cercano del tipo especificado"""
        # Necesitamos acceder a los objetos del mundo
        # Usar la percepción visual para encontrar objetos
        from core.constants import ObjectType
        
        type_map = {
            'apple': ObjectType.APPLE,
            'bed': ObjectType.BED,
            'water': ObjectType.WATER,
            'fire': ObjectType.FIRE,
        }
        
        target_type = type_map.get(object_type)
        if not target_type:
            return False, f"Unknown object type: {object_type}"
        
        # Encontrar el objeto más cercano del tipo especificado
        closest_obj = None
        min_distance = float('inf')
        agent_pos = self.get_position()
        
        for obj in world.objects:
            if obj.type == target_type:
                dist = obj.distance_to(agent_pos[0], agent_pos[1])
                if dist < min_distance:
                    min_distance = dist
                    closest_obj = obj
        
        if closest_obj is None:
            return False, f"No {object_type} found in world"
        
        # Calcular dirección hacia el objeto
        obj_pos = closest_obj.get_position()
        dx = obj_pos[0] - agent_pos[0]
        dy = obj_pos[1] - agent_pos[1]
        
        # Normalizar y aplicar velocidad (aumentada para navegación)
        distance = np.sqrt(dx**2 + dy**2)
        if distance > 0:
            # Usar velocidad aumentado para navegación (3x velocidad normal)
            navigation_speed = Config.AGENT_SPEED * 3
            dx = (dx / distance) * navigation_speed
            dy = (dy / distance) * navigation_speed
        else:
            # Ya estamos en la posición del objeto, intentar comer
            if object_type == 'apple':
                success, msg = self.eat(world)
                return success, msg
            elif object_type == 'water':
                success, msg = self.drink(world)
                return success, msg
            elif object_type == 'bed':
                success, msg = self.rest(world)
                return success, msg
        
        # Mover hacia el objeto
        success = self.move(dx, dy, world)
        
        if success:
            msg = f"Moving toward {object_type} (dist: {min_distance:.0f}px)"
        else:
            msg = f"Blocked moving toward {object_type}"
        
        return success, msg

    def _navigate_away_from(self, object_type: str, world) -> Tuple[bool, str]:
        """Mueve al agente en dirección opuesta al objeto más cercano del tipo especificado (peligro)."""
        from core.constants import ObjectType

        type_map = {
            'fire': ObjectType.FIRE,
        }

        target_type = type_map.get(object_type)
        if not target_type:
            return False, f"Unknown danger type: {object_type}"

        # Encontrar el objeto peligroso más cercano
        closest_danger = None
        min_distance = float('inf')
        agent_pos = self.get_position()

        for obj in world.objects:
            if obj.type == target_type:
                dist = obj.distance_to(agent_pos[0], agent_pos[1])
                if dist < min_distance:
                    min_distance = dist
                    closest_danger = obj

        if closest_danger is None:
            return False, f"No {object_type} found, safe"

        # Si el peligro está lejos, no necesita acción de escape
        if min_distance > 150:
            return False, f"{object_type} is far away ({min_distance:.0f}px)"

        # Calcular dirección OPUESTA al peligro
        danger_pos = closest_danger.get_position()
        dx = agent_pos[0] - danger_pos[0]  # Invertido: alejarse del peligro
        dy = agent_pos[1] - danger_pos[1]

        # Normalizar y aplicar velocidad (2x para escape rápido)
        distance = np.sqrt(dx**2 + dy**2)
        if distance > 0:
            escape_speed = Config.AGENT_SPEED * 2
            dx = (dx / distance) * escape_speed
            dy = (dy / distance) * escape_speed
        else:
            # Está exactamente en el mismo lugar que el peligro - mover aleatoriamente
            dx = random.uniform(-Config.AGENT_SPEED * 2, Config.AGENT_SPEED * 2)
            dy = random.uniform(-Config.AGENT_SPEED * 2, Config.AGENT_SPEED * 2)
            return self.move(dx, dy, world)

        success = self.move(dx, dy, world)
        if success:
            msg = f"Escaping from {object_type}! (was {min_distance:.0f}px away)"
        else:
            msg = f"Blocked escaping from {object_type}!"

        return success, msg

    def _get_obstacle_curiosity_bonus(self, world) -> float:
        """Calcula bonus de curiosidad por explorar cerca de obstáculos (tree/rock)."""
        from core.constants import ObjectType

        agent_pos = self.get_position()
        curiosity_bonus = 0.0

        # Buscar obstáculos cercanos
        for obj in world.objects:
            if obj.type in (ObjectType.TREE, ObjectType.ROCK):
                dist = obj.distance_to(agent_pos[0], agent_pos[1])
                if dist < 80:  # Dentro de 80px
                    # Bonus proporcional a cercanía (más cerca = más bonus)
                    proximity_factor = max(0, 1.0 - dist / 80)
                    curiosity_bonus += 0.5 * proximity_factor

        return min(curiosity_bonus, 2.0)  # Máximo 2.0 de bonus

    def _calculate_reward(self, action: str, success: bool, msg: str) -> float:
        """Calcula recompensa basada en acción y resultado con prioridad en supervivencia"""
        reward = 0.0

        # ============================================================
        # RECOMPENSAS CRÍTICAS DE SUPERVIVENCIA (alta prioridad)
        # ============================================================

        # Estado de hambre extrema: recompensar COMER masivamente
        if self.hunger > 80:
            if action == 'eat' and success:
                reward += 20.0  # Recompensa MASSIVA por comer cuando se muere de hambre (AUMENTADO de 10.0)
                if 'Ate' in msg and 'apple' in msg.lower():
                    reward += 10.0  # Bonus extra por comer manzana exitosamente (AUMENTADO de 5.0)
            elif action == 'eat' and not success:
                reward -= 1.0  # Penalización reducida por intentar comer y fallar (REDUCIDO de -3.0)
            elif action in ('move_up', 'move_down', 'move_left', 'move_right', 'explore'):
                reward -= 0.3  # Penalización reducida por vagar (REDUCIDO de -1.0)
            elif action == 'rest':
                reward -= 0.2  # Penalización reducida por descansar (REDUCIDO de -0.5)
        # Estado de hambre alta: aún priorizar comer
        elif self.hunger > 60:
            if action == 'eat' and success:
                reward += 8.0  # Recompensa alta por comer (AUMENTADO de 5.0)
            elif action == 'eat' and not success:
                reward -= 0.5  # Penalización reducida por fallar al comer (REDUCIDO de -1.5)
            elif action in ('move_up', 'move_down', 'move_left', 'move_right', 'explore'):
                reward -= 0.1  # Penalización leve por vagar (REDUCIDO de -0.3)

        # Estado de energía crítica: recompensar DESCANSAR masivamente
        if self.energy < 20:
            if action == 'rest' and success:
                reward += 10.0  # Recompensa MASSIVA por descansar cuando energía crítica
            elif action == 'rest' and not success:
                reward -= 2.0  # Penalización por intentar descansar y fallar
            elif action in ('move_up', 'move_down', 'move_left', 'move_right', 'explore'):
                reward -= 0.8  # Penalización por moverse con energía crítica
            elif action == 'eat':
                reward += 0.5  # Comer aún ayuda un poco con energía
        # Estado de energía baja: aún priorizar descansar
        elif self.energy < 40:
            if action == 'rest' and success:
                reward += 4.0  # Recompensa alta por descansar
            elif action in ('move_up', 'move_down', 'move_left', 'move_right', 'explore'):
                reward -= 0.3  # Penalización moderada por moverse

        # ============================================================
        # PENALIZACIÓN POR PELIGRO (fuego cercano)
        # Se usa self._last_fire_distance que se actualiza en perceive()
        # ============================================================
        fire_dist = getattr(self, '_last_fire_distance', float('inf'))

        # Penalización fuerte por estar cerca del fuego
        if fire_dist < 30:
            reward -= 5.0  # Peligro inminente
        elif fire_dist < 60:
            reward -= 2.0  # Muy cerca del fuego
        elif fire_dist < 100:
            reward -= 0.5  # Fuego visible pero no amenazante

        # Recompensar escapar del peligro
        if action == 'navigate_away_danger' and success:
            if fire_dist < 60:
                reward += 8.0  # Gran recompensa por escapar del peligro cercano
            elif fire_dist < 150:
                reward += 2.0  # Recompensa moderada por alejarse

        # ============================================================
        # RECOMPENSAS NORMALES (cuando no hay危机)
        # ============================================================
        if self.hunger <= 60 and self.energy >= 40:
            if action == 'eat' and success:
                if 'Ate' in msg:
                    reward += 2.0  # Recompensa normal por comer
                    if 'apple' in msg.lower():
                        reward += 0.5  # Bonus por comer manzana
                else:
                    reward += 0.3  # Comió pero no fue ideal
            elif action == 'eat' and not success:
                reward -= 0.2  # Penalización leve por intentar comer sin éxito
            elif action == 'drink' and success:
                reward += 1.0  # Recompensa por beber
            elif action == 'rest' and success:
                reward += 1.0  # Recompensa por descansar
            elif action == 'cry':
                reward -= 0.2  # Costo por llorar (consume energía)
            elif action == 'explore' and success:
                reward += 0.1  # Pequeña recompensa por explorar cuando está bien

        # ============================================================
        # BONIFICACIONES POR MEJORA DE NECESIDADES
        # ============================================================
        hunger_delta = self.previous_hunger - self.hunger  # positivo = comió
        energy_delta = self.energy - self.previous_energy  # positivo = descansó

        # Bonus proporcional a reducción de hambre (más fuerte que antes)
        if hunger_delta > 0:
            reward += 2.0 * (hunger_delta / 10.0)  # Antes era 1.0
        
        # Bonus proporcional a recuperación de energía (más fuerte que antes)
        if energy_delta > 0:
            reward += 1.0 * (energy_delta / 10.0)  # Antes era 0.5

        # Penalización por empeorar necesidades
        if hunger_delta < -2:  # hambre aumentó significativamente
            reward -= 0.5 * (abs(hunger_delta) / 10.0)
        if energy_delta < -2:  # energía disminuyó significativamente
            reward -= 0.3 * (abs(energy_delta) / 10.0)

        # ============================================================
        # PENALIZACIONES ADICIONALES
        # ============================================================
        
        # Castigo por acciones fallidas (aumentado)
        if not success:
            reward -= 0.3  # Antes era -0.1

        # Micro-recompensa por supervivencia estable
        if self.hunger < 60 and self.energy > 40:
            reward += 0.05  # Antes era 0.02, y umbral más relajado

        # ============================================================
        # C1.4: TOPE DE CASTIGO POR ESTADO CRÍTICO
        # Evita que el Q-learning colapse por recompensas negativas extremas
        # Cuando el agente está en estado crítico, limitar castigo máximo
        # ============================================================
        if self.hunger > 90 or self.energy < 10:
            # Estado crítico: limitar castigo total a -5.0 como máximo
            reward = max(-5.0, reward)
        elif self.hunger > 70 or self.energy < 20:
            # Estado preocupante: limitar castigo total a -3.0 como máximo
            reward = max(-3.0, reward)

        # Clip global de recompensas para evitar valores extremos
        # Esto previene el colapso del Q-learning por recompensas desbalanceadas
        reward = max(-10.0, min(50.0, reward))

        return reward
    
    def _get_current_state_dict(self) -> Dict:
        """Obtiene estado actual como diccionario"""
        return {
            'hunger': self.hunger,
            'energy': self.energy,
            'age': self.age,
            'state': self.state.value
        }
    
    def _get_current_state_tuple(self) -> Tuple:
        """Obtiene estado actual como tupla para Q-learning"""
        # Estado simplificado: (hambre_bin, energía_bin, estado_crítico)
        hunger_bin = min(9, int(self.hunger / 10))
        energy_bin = min(9, int(self.energy / 10))
        critical = 1 if self.state in [AgentState.STARVING, AgentState.DEAD] else 0
        
        return (hunger_bin, energy_bin, critical)
    
    def update_cognitive_systems(self):
        """Actualiza sistemas cognitivos (llamar cada tick)"""
        # Actualizar memoria de trabajo
        self.working_memory.update()
        
        # Decaimiento de activaciones en memoria semántica
        if random.random() < 0.01:  # 1% de probabilidad por tick
            self.semantic_memory.decay_activations(decay_rate=0.01)

        # Consolidación periódica de memoria
        interval = self.learning_params['memory_consolidation_interval']
        last_consolid = getattr(self, '_last_consolidation_age', 0)
        if self.age - last_consolid >= interval:
            self.consolidate_memories()
            self._last_consolidation_age = self.age
    
    def consolidate_memories(self):
        """Consolida memorias importantes"""
        print(f"[Agent] {self.name} consolidating memories at age {self.age}")
        
        # Consolidar memoria episódica
        self.episodic_memory.consolidate(self)
        
        # Limpiar memoria de trabajo menos importante
        self.working_memory._prune_least_important()
        
        self.cognitive_state['consolidation_pending'] = False
    
    def get_cognitive_statistics(self) -> Dict:
        """Obtiene estadísticas de todos los sistemas cognitivos"""
        stats = {
            'agent': {
                'age': self.age,
                'hunger': self.hunger,
                'energy': self.energy,
                'state': self.state.value,
                'decision_count': self.cognitive_state['decision_count']
            },
            'episodic_memory': self.episodic_memory.get_statistics(),
            'semantic_memory': self.semantic_memory.get_statistics(),
            'working_memory': self.working_memory.get_statistics(),
            'visual_perception': self.visual_perception.get_statistics(),
            'interoception': self.interoception.get_statistics(),
            'q_learning': self.q_learning.get_statistics(),
            'curiosity': self.curiosity_module.get_statistics()
        }
        
        return stats
    
    def print_cognitive_debug(self):
        """Imprime información de debug de sistemas cognitivos"""
        print(f"\n=== Cognitive Debug - {self.name} ===")
        print(f"Age: {self.age}, Hunger: {self.hunger:.1f}, Energy: {self.energy:.1f}")
        
        # Memoria
        ep_stats = self.episodic_memory.get_statistics()
        print(f"Episodic Memories: {ep_stats['count']} (avg importance: {ep_stats['avg_importance']:.2f})")
        
        # Aprendizaje
        q_stats = self.q_learning.get_statistics()
        print(f"Q-table size: {q_stats['q_table_size']}, Success rate: {q_stats['success_rate']:.2f}")
        
        # Conceptos aprendidos
        sem_stats = self.semantic_memory.get_statistics()
        print(f"Semantic Concepts: {sem_stats['total_concepts']}, Relations: {sem_stats['total_relations']}")
        
        # Curiosidad
        cur_stats = self.curiosity_module.get_statistics()
        print(f"Curiosity: {cur_stats['current_curiosity']:.2f}, Novelty: {cur_stats['avg_novelty']:.2f}")
