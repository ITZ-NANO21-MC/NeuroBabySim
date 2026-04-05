# agents/population_manager.py
"""AgentPopulationManager: Gestiona creacion, actualizacion y eliminacion de agentes."""

import random
from typing import Dict, List, Optional, Any, Tuple

from core.config import Config
from agents.baby_agent_v3 import BabyAgentV3
from agents.caregiver_agent import CaregiverAgent
from agents.peer_agent import PeerAgent
from agents.stranger_agent import StrangerAgent
from agents.role_profiles import RoleProfile


class AgentPopulationManager:
    """Gestiona una poblacion de agentes con diferentes roles."""

    ROLE_CLASSES = {
        'baby': BabyAgentV3,
        'caregiver': CaregiverAgent,
        'peer': PeerAgent,
        'stranger': StrangerAgent,
    }

    ROLE_PROFILES = {
        'baby': RoleProfile.baby,
        'caregiver': RoleProfile.caregiver,
        'peer': RoleProfile.peer,
        'stranger': RoleProfile.stranger,
    }

    def __init__(self, world, config: Optional[Dict[str, int]] = None):
        """
        Args:
            world: Referencia al objeto World.
            config: Dict con conteo por rol, e.g. {'baby': 1, 'caregiver': 1, 'peer': 1, 'stranger': 1}
        """
        self.world = world
        self.agents: List[Any] = []
        self.config = config or {
            'baby': 1,
            'caregiver': 1,
            'peer': 1,
            'stranger': 0,
        }
        self.tick_count = 0
        self.social_tick_interval = 1  # Procesar encuentros sociales cada tick

    def initialize_population(self):
        """Crea la poblacion inicial con agentes agrupados para favorecer interaccion social."""
        # Punto central de spawn (centro del mundo con variacion)
        center_x = self.world.width // 2
        center_y = self.world.height // 2
        cluster_radius = 150  # Radio maximo de dispersion del grupo

        for role, count in self.config.items():
            for i in range(count):
                agent = self._create_agent_by_role(role, index=i)
                agent.x, agent.y = self._get_clustered_spawn_point(
                    center_x, center_y, cluster_radius
                )
                self.agents.append(agent)
                print(f"[Population] Created {role}: {agent.name} at ({agent.x}, {agent.y})")

    def _get_clustered_spawn_point(self, center_x: int, center_y: int,
                                     radius: int) -> Tuple[int, int]:
        """Spawn point agrupado alrededor de un centro."""
        import math
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(0, radius)
        x = int(center_x + dist * math.cos(angle))
        y = int(center_y + dist * math.sin(angle))

        # Clamp dentro del mundo
        margin = 50
        x = max(margin, min(self.world.width - margin, x))
        y = max(margin, min(self.world.height - margin, y))
        return (x, y)

    def _create_agent_by_role(self, role: str, index: int = 0) -> Any:
        """Factory method para crear un agente de un rol dado."""
        agent_class = self.ROLE_CLASSES.get(role)
        if agent_class is None:
            raise ValueError(f"Unknown role: {role}")

        name = f"{role.capitalize()}-{index + 1}"
        return agent_class(0, 0, name)

    def _get_random_spawn_point(self) -> Tuple[int, int]:
        """Devuelve un punto de spawn aleatorio dentro del mundo."""
        margin = 50
        x = random.randint(margin, self.world.width - margin)
        y = random.randint(margin, self.world.height - margin)
        return (x, y)

    def get_agent_by_role(self, role: str) -> List[Any]:
        """Devuelve todos los agentes de un rol."""
        return [a for a in self.agents if getattr(a, 'role', 'unknown') == role]

    def get_main_baby(self) -> Optional[BabyAgentV3]:
        """Devuelve el agente bebe principal (protagonista)."""
        babies = self.get_agent_by_role('baby')
        return babies[0] if babies else None

    def update_all_agents(self, delta_time: float = 1.0):
        """Actualiza todos los agentes: estado interno y logica."""
        self.tick_count += 1

        # Actualizar estado interno de cada agente
        for agent in self.agents:
            if agent.state.value != 'dead':
                # Los agentes V3 tienen update_internal_state heredado
                # Los agentes Phase 3 lo manejan en execute_action
                pass

    def get_others_for_agent(self, agent) -> List[Any]:
        """Devuelve todos los agentes excepto el dado."""
        return [a for a in self.agents if a is not agent]

    def remove_dead_agents(self) -> List[str]:
        """Elimina agentes muertos y devuelve sus nombres."""
        removed = []
        alive = []
        for agent in self.agents:
            if agent.state.value == 'dead':
                removed.append(agent.name)
                print(f"[Population] Agent {agent.name} died at tick {self.tick_count}")
            else:
                alive.append(agent)
        self.agents = alive
        return removed

    def get_population_statistics(self) -> Dict[str, Any]:
        """Devuelve estadisticas de la poblacion."""
        stats = {
            'total_agents': len(self.agents),
            'by_role': {},
            'by_state': {},
        }

        for agent in self.agents:
            role = getattr(agent, 'role', 'unknown')
            state = agent.state.value if hasattr(agent.state, 'value') else str(agent.state)

            stats['by_role'][role] = stats['by_role'].get(role, 0) + 1
            stats['by_state'][state] = stats['by_state'].get(state, 0) + 1

        return stats

    def get_social_encounters(self, radius: float = 100.0) -> List[Dict[str, Any]]:
        """Detecta encuentros sociales (agentes dentro de un radio)."""
        encounters = []
        for i, agent_a in enumerate(self.agents):
            for agent_b in self.agents[i + 1:]:
                dx = agent_a.x - agent_b.x
                dy = agent_a.y - agent_b.y
                distance = (dx ** 2 + dy ** 2) ** 0.5
                if distance < radius:
                    encounters.append({
                        'agent_a': agent_a.name,
                        'agent_a_role': getattr(agent_a, 'role', 'unknown'),
                        'agent_b': agent_b.name,
                        'agent_bRole': getattr(agent_b, 'role', 'unknown'),
                        'distance': distance,
                    })
        return encounters
