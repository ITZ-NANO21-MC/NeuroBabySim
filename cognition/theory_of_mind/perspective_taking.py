# cognition/theory_of_mind/perspective_taking.py
"""VisualPerspectiveTaking: Estima qué pueden ver otros agentes basado en posición y FOV.

Calcula si un objeto/otro agente está dentro del campo visual de un agente observador,
considerando posición y radio de visión.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any


class VisualPerspectiveTaking:
    """Estima perspectiva visual de otros agentes."""

    def __init__(self, default_fov_radius: float = 150.0):
        self.default_fov_radius = default_fov_radius

    def can_see(self, observer_pos: Tuple[float, float],
                target_pos: Tuple[float, float],
                fov_radius: Optional[float] = None) -> bool:
        """¿Puede el observador ver el objetivo?"""
        radius = fov_radius or self.default_fov_radius
        dist = np.sqrt(
            (observer_pos[0] - target_pos[0]) ** 2 +
            (observer_pos[1] - target_pos[1]) ** 2
        )
        return dist <= radius

    def get_visible_objects(self, observer_pos: Tuple[float, float],
                             objects: List[Dict],
                             fov_radius: Optional[float] = None) -> List[Dict]:
        """Obtiene objetos visibles desde la posición del observador.

        Args:
            observer_pos: Posición del observador
            objects: Lista de objetos con 'position' y 'type'
            fov_radius: Radio de visión

        Returns:
            Lista de objetos visibles
        """
        radius = fov_radius or self.default_fov_radius
        visible = []
        for obj in objects:
            obj_pos = obj.get('position', (0, 0))
            if self.can_see(observer_pos, obj_pos, radius):
                visible.append(obj)
        return visible

    def estimate_visibility_for_agent(self, observer_pos: Tuple[float, float],
                                        target_agent) -> Dict[str, Any]:
        """Estima qué puede ver un agente objetivo.

        Args:
            observer_pos: Posición desde la que evaluamos (posición del bebé)
            target_agent: Agente cuya perspectiva evaluamos

        Returns:
            Dict con estimación de visibilidad
        """
        target_pos = (target_agent.x, target_agent.y)
        fov = getattr(target_agent, 'vision_perception', None)
        radius = getattr(fov, 'fov_radius', self.default_fov_radius) if fov else self.default_fov_radius

        return {
            'agent': getattr(target_agent, 'name', 'unknown'),
            'position': target_pos,
            'estimated_fov_radius': radius,
            'can_see_observer': self.can_see(target_pos, observer_pos, radius),
        }

    def get_statistics(self) -> Dict[str, Any]:
        return {
            'default_fov_radius': self.default_fov_radius,
        }
