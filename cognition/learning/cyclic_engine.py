# cognition/learning/cyclic_engine.py
"""
Motor Cíclico para el Cerebro V4 (0 + 1 = 1 - 1).

Este módulo expone el estado interno del agente (Energía) y su conocimiento previo
(Potencial) de forma unificada y legible, permitiendo la integración del sistema
reactivo (0) y deliberativo (1).
"""

from typing import Dict, Any, Tuple
from collections import defaultdict
import networkx as nx


class CyclicEngine:
    """
    Motor que unifica el Potencial (estructura) y la Energía (dinámica) del agente V4.

    El Potencial representa el conocimiento previo (Q-table, grafo semántico).
    La Energía representa los impulsos internos (hambre, fatiga, etc.).
    """

    def __init__(self, agent: Any):
        """
        Inicializa el motor con la referencia al agente V4.

        Args:
            agent: Instancia de CyclicBabyAgent (o cualquier agente que tenga
                   los atributos `energy`, `energy_weights`, `q_table`, `semantic_graph`).
        """
        self.agent = agent
        self._validate_agent()

    def _validate_agent(self) -> None:
        """Verifica que el agente tenga los atributos necesarios."""
        required_attrs = ["energy", "energy_weights", "q_table", "semantic_graph"]
        missing = [attr for attr in required_attrs if not hasattr(self.agent, attr)]
        if missing:
            raise ValueError(
                f"El agente proporcionado no tiene los atributos requeridos: {missing}"
            )

    # ================================================================
    # ENERGÍA (1): Los impulsos que mueven al agente
    # ================================================================

    def total_energy(self) -> float:
        """
        Calcula la Energía total como suma ponderada de todos los impulsos internos.

        Returns:
            float: Valor de energía total en el rango [0, sum(pesos)].
        """
        total = 0.0
        for key, weight in self.agent.energy_weights.items():
            value = self.agent.energy.get(key, 0.0)
            total += value * weight
        return total

    def energy_breakdown(self) -> Dict[str, float]:
        """
        Devuelve un desglose de cada energía con su valor ponderado.

        Returns:
            Dict[str, float]: Diccionario con clave = nombre de la energía,
                              valor = energía * peso.
        """
        breakdown = {}
        for key, weight in self.agent.energy_weights.items():
            value = self.agent.energy.get(key, 0.0)
            breakdown[key] = value * weight
        return breakdown

    # ================================================================
    # POTENCIAL (0): El conocimiento previo del agente
    # ================================================================

    def potential(self, state: Tuple, action: str) -> float:
        """
        Obtiene el valor Q para un par (estado, acción) dado.

        Si el estado o la acción no existen en la Q-table, retorna 0.0.

        Args:
            state: Tupla que representa el estado (ej. (hambre_bin, energia_bin, ...)).
            action: Nombre de la acción (ej. "eat", "move_up").

        Returns:
            float: Valor Q (Potencial) para ese par estado-acción.
        """
        q_table = self.agent.q_table
        if state in q_table:
            return q_table[state].get(action, 0.0)
        return 0.0

    def potential_summary(self) -> Dict[str, Any]:
        """
        Resume el estado del Potencial del agente.

        Returns:
            Dict con:
                - q_table_size: número de estados en la Q-table.
                - q_table_actions: número total de entradas acción-valor.
                - semantic_nodes: número de nodos en el grafo semántico.
        """
        q_table = self.agent.q_table
        q_size = len(q_table)
        q_actions = sum(len(actions) for actions in q_table.values())

        semantic_graph = self.agent.semantic_graph
        if hasattr(semantic_graph, "number_of_nodes"):
            semantic_nodes = semantic_graph.number_of_nodes()
        else:
            semantic_nodes = 0

        return {
            "q_table_size": q_size,
            "q_table_actions": q_actions,
            "semantic_nodes": semantic_nodes,
        }

    def __repr__(self) -> str:
        """Representación legible del motor."""
        total = self.total_energy()
        summary = self.potential_summary()
        return (
            f"CyclicEngine(total_energy={total:.3f}, "
            f"q_states={summary['q_table_size']}, "
            f"semantic_nodes={summary['semantic_nodes']})"
        )
