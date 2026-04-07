# agents/stranger_agent.py
"""StrangerAgent: Agente externo con interacciones neutrales/negativas."""

import random
import numpy as np
from typing import Dict, List, Tuple, Optional

from core.config import Config
from agents.base_agent import BaseAgent
from agents.role_profiles import RoleProfile
from cognition.social.emotional_engine import EmotionalStateMachine, EmotionalExpressionSystem


class StrangerAgent(BaseAgent):
    """Agente desconocido: se mueve de forma independiente, tiende a
    evitar a otros agentes. Interacciones neutrales o de competencia."""

    def __init__(self, x: int, y: int, name: str = "Stranger-1"):
        super().__init__(x, y, name)
        self.role = "stranger"
        self.profile = RoleProfile.stranger()
        self._last_action_msg = ""

        # Sistema emocional
        self.emotional_machine = EmotionalStateMachine()
        self.emotional_expression = EmotionalExpressionSystem()

    def perceive(self, world_objects: List, other_agents: List) -> Dict:
        """Percepcion simplificada."""
        nearby_objects = []
        for obj in world_objects:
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
                })

        return {
            'nearby_objects': nearby_objects,
            'nearby_agents': nearby_agents,
        }

    def choose_action(self, perception: Dict) -> str:
        """Elige accion: tiende a evitar otros agentes, explora solo."""
        nearby_agents = perception.get('nearby_agents', [])
        nearby_objects = perception.get('nearby_objects', [])

        # Tendencia a evitar otros agentes
        if nearby_agents:
            nearest = min(nearby_agents, key=lambda a: a['distance'])
            if nearest['distance'] < 80:
                # Alejar del agente mas cercano
                agent_ref = nearest['agent']
                dx = self.x - agent_ref.x
                dy = self.y - agent_ref.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist > 0:
                    step = Config.AGENT_SPEED * 1.5
                    nx, ny = dx / dist * step, dy / dist * step
                    return f'move_away_{nx:.0f}_{ny:.0f}'

        # Si hay comida, competir por ella
        food = [o for o in nearby_objects
                if o['properties'].get('edible', False) and o['distance'] < 50]
        if food and self.hunger > 20:
            return 'eat'

        # Exploracion independiente
        return random.choice([
            'move_up', 'move_down', 'move_left', 'move_right', 'explore'
        ])

    def execute_action(self, action: str, world) -> Tuple[bool, str, float]:
        """Ejecuta la accion elegida."""
        reward = 0.0
        action_taken = action

        if action.startswith('move_away_'):
            parts = action.split('_')
            try:
                dx = float(parts[2])
                dy = float(parts[3])
                dx += random.uniform(-self.profile.action_noise * 10,
                                      self.profile.action_noise * 10)
                dy += random.uniform(-self.profile.action_noise * 10,
                                      self.profile.action_noise * 10)
                success = self.move(dx, dy, world)
                msg = "Stranger avoiding" if success else "Blocked avoiding"
                reward = 0.02 if success else -0.05
                action_taken = 'move_up'
            except (ValueError, IndexError):
                success = False
                msg = "Invalid move_away action"
                reward = -0.05
                action_taken = 'explore'

        elif action.startswith('move_'):
            dx, dy = {
                'move_up': (0, -Config.AGENT_SPEED),
                'move_down': (0, Config.AGENT_SPEED),
                'move_left': (-Config.AGENT_SPEED, 0),
                'move_right': (Config.AGENT_SPEED, 0),
            }.get(action, (0, 0))
            dx += random.uniform(-self.profile.action_noise * 10,
                                  self.profile.action_noise * 10)
            dy += random.uniform(-self.profile.action_noise * 10,
                                  self.profile.action_noise * 10)
            success = self.move(dx, dy, world)
            direction = action.split('_')[1]
            msg = f"Stranger moving {direction}" if success else f"Blocked {direction}"
            reward = -0.01 if success else -0.05
            action_taken = action if action in ('move_up', 'move_down', 'move_left', 'move_right') else 'move_up'

        elif action == 'eat':
            success, msg = self.eat(world)
            reward = 1.0 if success else -0.05
            action_taken = 'eat'

        elif action == 'explore':
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx, dy, world)
            msg = f"Stranger exploring ({dx:.1f}, {dy:.1f})"
            reward = 0.02
            action_taken = 'explore'

        else:
            success = False
            msg = f"Unknown stranger action: {action}"
            reward = -0.05
            action_taken = 'explore'

        # Actualizar emoción basada en recompensa
        self.emotional_machine.update(reward)

        # Guardar accion real para observacion social
        self._last_action = action_taken
        self._last_action_msg = msg
        self.update_internal_state()
        return success, msg, reward

    def update_internal_state(self):
        """Actualiza estado interno simplificado."""
        # Metabolismo reducido para que sobrevivan mas tiempo
        self.energy = max(0, self.energy - Config.AGENT_METABOLISM * 0.6)
        self.hunger = min(100, self.hunger + Config.AGENT_HUNGER_RATE * 0.6)

        if self.energy <= 0:
            from core.constants import AgentState
            self.state = AgentState.DEAD
        elif self.hunger > 80:
            from core.constants import AgentState
            self.state = AgentState.STARVING
        elif self.hunger > 50:
            from core.constants import AgentState
            self.state = AgentState.HUNGRY
        elif self.energy < 30:
            from core.constants import AgentState
            self.state = AgentState.TIRED
        else:
            from core.constants import AgentState
            self.state = AgentState.NORMAL

        self.age += 1

        self.recent_positions.append((self.x, self.y))
        if len(self.recent_positions) > self.max_history:
            self.recent_positions.pop(0)

    # Sprint 3.2: Emotional display for UI rendering
    def get_emotion_display_info(self) -> Dict:
        """Obtiene información de emoción para renderizado en UI."""
        return self.emotional_expression.get_display_info(self.emotional_machine.state)

    # Sprint 3.3: Emotional contagion
    def apply_emotional_contagion(self, other_agents: List):
        """Aplica contagio emocional de agentes cercanos."""
        from cognition.social.emotional_engine import EmotionalContagion
        import numpy as np

        contagion = EmotionalContagion(max_distance=150.0)
        for agent in other_agents:
            if not hasattr(agent, 'emotional_machine'):
                continue
            dist = np.sqrt((agent.x - self.x) ** 2 + (agent.y - self.y) ** 2)
            if dist > contagion.max_distance:
                continue

            source_emotion = agent.emotional_machine.state
            source_role = getattr(agent, 'role', 'unknown')
            receiver_role = getattr(self, 'role', 'stranger')

            contagion.apply_contagion(
                self.emotional_machine, source_emotion, source_role, receiver_role, dist
            )
