# agents/caregiver_agent.py
"""CaregiverAgent: Agente experto que ensena y protege al bebe."""

import random
import numpy as np
from typing import Dict, List, Tuple, Optional

from core.config import Config
from core.constants import ObjectType
from agents.base_agent import BaseAgent
from agents.role_profiles import RoleProfile
from cognition.social.emotional_engine import EmotionalStateMachine, EmotionalExpressionSystem


class TeachingBehavior:
    """Comportamiento de ensenanza: decide cuando y como demostrar acciones."""

    def __init__(self, caregiver):
        self.caregiver = caregiver
        self.teaching_active = False
        self.current_demonstration = None
        self.demonstration_steps = []
        self.demonstration_step_idx = 0

        # Tipos de demostraciones disponibles
        self.demonstrations = {
            'eat': {'actions': ['approach_food', 'eat'], 'trigger': 'baby_hunger'},
            'drink': {'actions': ['approach_water', 'drink'], 'trigger': 'baby_thirst'},
            'rest': {'actions': ['approach_bed', 'rest'], 'trigger': 'baby_fatigue'},
            'avoid_fire': {'actions': ['move_away_fire'], 'trigger': 'baby_near_fire'},
        }

    def should_teach(self, baby_agent) -> Optional[str]:
        """Determina si debe ensenar algo al bebe.

        Returns:
            Tipo de demostracion ('eat', 'drink', 'rest', 'avoid_fire') o None
        """
        # Verificar cooldown
        if self.caregiver.demonstration_cooldown > 0:
            return None

        # Verificar si el bebe esta confundido (baja recompensa reciente)
        if hasattr(baby_agent, 'q_learning'):
            recent_rewards = baby_agent.q_learning.learning_stats.get('recent_rewards', [])
            if recent_rewards:
                avg_recent_reward = np.mean(recent_rewards[-20:])
                if avg_recent_reward > 0.1:
                    return None  # Bebe esta aprendiendo bien solo

        # Priorizar por necesidades del bebe
        if baby_agent.hunger > 40:
            return 'eat'
        elif baby_agent.energy < 30:
            return 'rest'

        return None

    def start_demonstration(self, demo_type: str, baby_agent):
        """Inicia una demostracion para el bebe."""
        self.teaching_active = True
        self.current_demonstration = demo_type
        self.demonstration_step_idx = 0

        config = self.demonstrations[demo_type]
        self.demonstration_steps = config['actions'].copy()

        self.caregiver.teaching_mode = True
        self.caregiver.target_baby = baby_agent

    def get_next_action(self, world_objects=None) -> Optional[str]:
        """Obtiene la siguiente accion de la demostracion."""
        if not self.teaching_active:
            return None

        if self.demonstration_step_idx >= len(self.demonstration_steps):
            self.finish_demonstration()
            return None

        action = self.demonstration_steps[self.demonstration_step_idx]
        return action

    def step_completed(self):
        """Marca un paso de la demostracion como completado."""
        self.demonstration_step_idx += 1

    def finish_demonstration(self):
        """Finaliza la demostracion actual."""
        self.teaching_active = False
        self.current_demonstration = None
        self.demonstration_steps = []
        self.demonstration_step_idx = 0

        self.caregiver.teaching_mode = False
        self.caregiver.target_baby = None
        self.caregiver.demonstration_cooldown = 60


class CaregiverAgent(BaseAgent):
    """Agente cuidador: se mueve hacia el bebe cuando esta en necesidad,
    realiza acciones demostrativas cerca de objetos utiles."""

    def __init__(self, x: int, y: int, name: str = "Caregiver-1"):
        super().__init__(x, y, name)
        self.role = "caregiver"
        self.profile = RoleProfile.caregiver()
        self._last_action_msg = ""

        # Estado del cuidador
        self.teaching_mode = False
        self.target_baby = None
        self.demonstration_cooldown = 0

        # Sistema de ensenanza
        self.teaching_behavior = TeachingBehavior(self)

        # Sistema emocional
        self.emotional_machine = EmotionalStateMachine()
        self.emotional_expression = EmotionalExpressionSystem()

    def perceive(self, world_objects: List, other_agents: List) -> Dict:
        """Percepcion simplificada del mundo y agentes cercanos."""
        nearby_objects = []
        for obj in world_objects:
            # Handle both dict and GameObject formats
            if isinstance(obj, dict):
                ox, oy = obj['position']
                obj_type = obj['type'].value if hasattr(obj['type'], 'value') else obj['type']
                props = obj['properties']
            else:
                ox, oy = obj.x, obj.y
                obj_type = obj.type.value if hasattr(obj.type, 'value') else str(obj.type)
                props = obj.properties
            dist = np.sqrt((ox - self.x) ** 2 + (oy - self.y) ** 2)
            if dist < 150:
                nearby_objects.append({
                    'type': obj_type,
                    'distance': dist,
                    'properties': props,
                })

        nearby_agents = []
        for agent in other_agents:
            dist = np.sqrt((agent.x - self.x) ** 2 + (agent.y - self.y) ** 2)
            if dist < 200:
                nearby_agents.append({
                    'agent': agent,
                    'role': getattr(agent, 'role', 'unknown'),
                    'distance': dist,
                    'hunger': agent.hunger,
                    'energy': agent.energy,
                })

        return {
            'nearby_objects': nearby_objects,
            'nearby_agents': nearby_agents,
        }

    def choose_action(self, perception: Dict) -> str:
        """Elige accion: busca activamente al baby, luego ensena."""
        nearby_agents = perception.get('nearby_agents', [])
        nearby_objects = perception.get('nearby_objects', [])

        # Encontrar bebes cercanos
        babies = [a for a in nearby_agents if a['role'] == 'baby']

        # Si hay bebe cerca, verificar si debe ensenar
        if babies and self.demonstration_cooldown <= 0:
            baby = min(babies, key=lambda a: a['distance'])
            baby_agent = baby['agent']

            # Usar TeachingBehavior para decidir
            demo_type = self.teaching_behavior.should_teach(baby_agent)
            if demo_type:
                self.teaching_behavior.start_demonstration(demo_type, baby_agent)
                demo_action = self.teaching_behavior.get_next_action()
                if demo_action:
                    return demo_action

        # Si esta en modo demostracion, continuar
        if self.teaching_behavior.teaching_active:
            demo_action = self.teaching_behavior.get_next_action()
            if demo_action:
                return demo_action

        # Si NO hay bebe cerca -> buscarlo activamente
        if not babies:
            all_babies = [a for a in perception.get('nearby_agents', [])
                          if a['role'] == 'baby']
            if all_babies:
                # Baby esta en perception pero fuera de rango inmediato
                # (deberia estar en perception si esta dentro de 200px)
                pass
            else:
                # Intentar buscar en agentes mas lejanos
                # (perception solo incluye hasta 200px, pero podemos movernos en esa direccion)
                return self._seek_baby(nearby_agents)

        # Comportamiento autonomo: explorar, descansar
        if random.random() < 0.15:
            return 'rest'

        # Movimiento aleatorio con tendencia a explorar
        return random.choice(['move_up', 'move_down', 'move_left', 'move_right', 'explore'])

    def _seek_baby(self, nearby_agents: List) -> str:
        """Genera accion de busqueda del baby mas cercano."""
        babies = [a for a in nearby_agents if a['role'] == 'baby']
        if babies:
            nearest = min(babies, key=lambda a: a['distance'])
            agent_ref = nearest['agent']
            dx = agent_ref.x - self.x
            dy = agent_ref.y - self.y
            dist = np.sqrt(dx ** 2 + dy ** 2)
            if dist > 0:
                step = Config.AGENT_SPEED * self.profile.speed_multiplier
                nx, ny = dx / dist * step, dy / dist * step
                return f'seek_baby_{nx:.0f}_{ny:.0f}'

        # Sin baby visible: movimiento exploratorio con tendencia centrada
        return random.choice(['move_up', 'move_down', 'move_left', 'move_right', 'explore'])

    def execute_action(self, action: str, world) -> Tuple[bool, str, float]:
        """Ejecuta la accion elegida."""
        reward = 0.0

        if action.startswith('seek_baby_'):
            parts = action.split('_')
            try:
                dx = float(parts[2])
                dy = float(parts[3])
                success = self.move(dx, dy, world)
                msg = "Caregiver seeking baby" if success else "Blocked seeking baby"
                reward = 0.1 if success else -0.02
            except (ValueError, IndexError):
                success = False
                msg = "Invalid seek_baby action"
                reward = -0.05
            action_taken = 'move_up'  # Accion base que el baby puede imitar

        elif action.startswith('move_'):
            dx, dy = {
                'move_up': (0, -Config.AGENT_SPEED),
                'move_down': (0, Config.AGENT_SPEED),
                'move_left': (-Config.AGENT_SPEED, 0),
                'move_right': (Config.AGENT_SPEED, 0),
            }.get(action, (0, 0))
            success = self.move(dx * self.profile.speed_multiplier,
                                dy * self.profile.speed_multiplier, world)
            msg = f"Caregiver {action.split('_')[1]}" if success else f"Blocked {action}"
            reward = -0.01 if success else -0.05
            action_taken = action if action in ('move_up', 'move_down', 'move_left', 'move_right') else 'move_up'

        elif action == 'explore':
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx * self.profile.speed_multiplier,
                                dy * self.profile.speed_multiplier, world)
            msg = f"Caregiver exploring ({dx:.1f}, {dy:.1f})"
            reward = 0.05
            action_taken = 'explore'

        elif action == 'rest':
            success, msg = self.rest(world)
            reward = 0.2
            action_taken = 'rest'

        elif action in ('teach_eat', 'approach_food'):
            nearby = world.get_nearby_objects(self.get_position(), 100)
            food_objs = [o for o in nearby if o.properties.get('edible', False)]
            if food_objs:
                target = food_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.eat(world)
                    if action == 'approach_food':
                        self.teaching_behavior.step_completed()
                    reward = 1.0
                    action_taken = 'eat'
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = f"Caregiver approaching food to teach"
                    reward = 0.1
                    action_taken = 'move_up'
            else:
                success = False
                msg = "No food nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action == 'approach_water':
            nearby = world.get_nearby_objects(self.get_position(), 100)
            water_objs = [o for o in nearby if o.type.value == 'water']
            if water_objs:
                target = water_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.drink(world)
                    self.teaching_behavior.step_completed()
                    reward = 1.0
                    action_taken = 'drink'
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = "Caregiver approaching water to teach"
                    reward = 0.1
                    action_taken = 'move_up'
            else:
                success = False
                msg = "No water nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action == 'approach_bed':
            nearby = world.get_nearby_objects(self.get_position(), 100)
            bed_objs = [o for o in nearby if o.type.value == 'bed']
            if bed_objs:
                target = bed_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.rest(world)
                    self.teaching_behavior.step_completed()
                    reward = 1.0
                    action_taken = 'rest'
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = "Caregiver approaching bed to teach rest"
                    reward = 0.1
                    action_taken = 'move_up'
            else:
                success = False
                msg = "No bed nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action == 'move_away_fire':
            nearby = world.get_nearby_objects(self.get_position(), 100)
            fire_objs = [o for o in nearby if o.type.value == 'fire']
            if fire_objs:
                target = fire_objs[0]
                dx = self.x - target.x
                dy = self.y - target.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist + 50)
                nx, ny = dx / dist * step, dy / dist * step
                success = self.move(nx, ny, world)
                msg = "Caregiver moving away from fire"
                self.teaching_behavior.step_completed()
                reward = 0.5
                action_taken = 'move_up'
            else:
                success = False
                msg = "No fire nearby to avoid"
                reward = -0.05
                action_taken = 'explore'
        else:
            success = False
            msg = f"Unknown caregiver action: {action}"
            reward = -0.05
            action_taken = 'explore'

        # Guardar accion real para observacion social
        self._last_action = action_taken

        # Actualizar emoción basada en recompensa
        self.emotional_machine.update(reward)

        self._last_action_msg = msg
        self.update_internal_state()
        return success, msg, reward

    def update_internal_state(self):
        """Actualiza estado interno (simplificado para cuidador)."""
        self.energy = max(0, self.energy - Config.AGENT_METABOLISM * 0.5)
        self.hunger = min(100, self.hunger + Config.AGENT_HUNGER_RATE * 0.5)

        if self.energy <= 0:
            from core.constants import AgentState
            self.state = AgentState.DEAD
        elif self.hunger > 80:
            from core.constants import AgentState
            self.state = AgentState.HUNGRY
        else:
            from core.constants import AgentState
            self.state = AgentState.NORMAL

        self.age += 1

        if self.demonstration_cooldown > 0:
            self.demonstration_cooldown -= 1

        self.recent_positions.append((self.x, self.y))
        if len(self.recent_positions) > self.max_history:
            self.recent_positions.pop(0)
