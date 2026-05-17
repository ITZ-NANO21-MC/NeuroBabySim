# experiments/data_collector.py
"""
DataCollector: Recolector automático de métricas para experimentos científicos.
"""

import json
from collections import defaultdict
import numpy as np

class DataCollector:
    def __init__(self, target_agent_name="Baby-1", collect_interval=10):
        self.target_agent_name = target_agent_name
        self.collect_interval = collect_interval
        
        # Historial de metricas
        self.history = defaultdict(list)
        self.ticks = []

    def collect(self, tick, agents):
        """Recolecta métricas del agente objetivo en el tick actual."""
        if tick % self.collect_interval != 0:
            return

        target_agent = None
        for agent in agents:
            if agent.name == self.target_agent_name:
                target_agent = agent
                break
                
        if not target_agent:
            return

        self.ticks.append(tick)
        
        # Homeostasis
        self.history["hunger"].append(target_agent.hunger)
        self.history["energy"].append(target_agent.energy)
        
        # Estado y Emociones
        state_val = target_agent.state.value if hasattr(target_agent.state, 'value') else str(target_agent.state)
        self.history["state"].append(state_val)
        
        # Metacognicion
        if hasattr(target_agent, 'confidence_estimator'):
            self.history["confidence"].append(target_agent.confidence_estimator.get_average_confidence(target_agent.age))
        if hasattr(target_agent, 'strategy_selector') and len(target_agent.strategy_selector.strategy_history) > 0:
            self.history["strategy"].append(target_agent.strategy_selector.strategy_history[-1]['strategy'])
        if hasattr(target_agent, 'error_monitor'):
            self.history["alert_level"].append(target_agent.error_monitor.alert_level)
            self.history["detected_errors"].append(len(target_agent.error_monitor.recent_errors))
            
        # Memoria (Tamanos)
        if hasattr(target_agent, 'episodic_memory'):
            self.history["episodic_memory_size"].append(len(target_agent.episodic_memory.memories))
        if hasattr(target_agent, 'semantic_memory'):
            self.history["semantic_memory_size"].append(len(target_agent.semantic_memory.concepts))
            
        # Q-Learning
        if hasattr(target_agent, 'q_learning'):
            self.history["q_table_size"].append(len(target_agent.q_learning.q_table))
            self.history["exploration_rate"].append(target_agent.q_learning.exploration_rate)
            
    def get_summary(self):
        """Genera un resumen estadistico de las métricas recolectadas."""
        summary = {}
        
        for key, values in self.history.items():
            if not values:
                continue
                
            # Si los valores son numericos
            if isinstance(values[0], (int, float, np.number)):
                summary[key] = {
                    "mean": float(np.mean(values)),
                    "min": float(np.min(values)),
                    "max": float(np.max(values)),
                    "final": float(values[-1])
                }
            else:
                # Si son categoricos (ej. estado, estrategia)
                from collections import Counter
                counts = Counter(values)
                summary[key] = {
                    "most_common": counts.most_common(1)[0][0],
                    "distribution": dict(counts)
                }
                
        return {
            "total_samples": len(self.ticks),
            "metrics": summary
        }

    def export_to_json(self, filename):
        """Exporta la data cruda a un archivo JSON."""
        data = {
            "ticks": self.ticks,
            "history": self.history,
            "summary": self.get_summary()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        print(f"[DataCollector] Datos exportados a {filename}")
