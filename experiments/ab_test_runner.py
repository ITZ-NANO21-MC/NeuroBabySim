# experiments/ab_test_runner.py
"""
ABTestRunner: Ejecuta dos configuraciones de experimento lado a lado
con la misma semilla (seed) para comparación científica controlada.

Permite comparar variantes del agente (ej. Q-Learning solo vs Q-Learning + Imitación)
bajo condiciones idénticas de mundo y población.
"""

import random
import numpy as np
import time
import os
import json
import copy
from datetime import datetime
from typing import Dict, List, Optional, Any

from experiments.designer import ExperimentConfig
from experiments.runner import ExperimentRunner
from experiments.data_collector import DataCollector


class ABVariant:
    """Define una variante (A o B) del experimento AB."""

    def __init__(self, name: str, config: ExperimentConfig,
                 agent_overrides: Optional[Dict[str, Any]] = None):
        """
        Args:
            name: Nombre descriptivo de la variante (ej. 'Q-Learning Solo')
            config: Configuracion del experimento
            agent_overrides: Dict de atributos a modificar en el agente baby
                             después de su creación (ej. {'exploration_rate': 0.5})
        """
        self.name = name
        self.config = config
        self.agent_overrides = agent_overrides or {}


class ABTestResult:
    """Almacena los resultados comparativos de un test AB."""

    def __init__(self, variant_a_name: str, variant_b_name: str,
                 summary_a: Dict, summary_b: Dict,
                 history_a: Dict, history_b: Dict,
                 ticks_a: List, ticks_b: List,
                 seed: int, duration_a: float, duration_b: float):
        self.variant_a_name = variant_a_name
        self.variant_b_name = variant_b_name
        self.summary_a = summary_a
        self.summary_b = summary_b
        self.history_a = history_a
        self.history_b = history_b
        self.ticks_a = ticks_a
        self.ticks_b = ticks_b
        self.seed = seed
        self.duration_a = duration_a
        self.duration_b = duration_b

    def get_comparison(self) -> Dict[str, Any]:
        """Genera una comparación métrica entre ambas variantes."""
        comparison = {
            "seed": self.seed,
            "variant_a": self.variant_a_name,
            "variant_b": self.variant_b_name,
            "duration_seconds": {
                "a": round(self.duration_a, 2),
                "b": round(self.duration_b, 2),
            },
            "metrics_comparison": {}
        }

        metrics_a = self.summary_a.get("metrics", {})
        metrics_b = self.summary_b.get("metrics", {})

        # Comparar solo métricas numéricas compartidas
        all_keys = set(list(metrics_a.keys()) + list(metrics_b.keys()))

        for key in sorted(all_keys):
            val_a = metrics_a.get(key, {})
            val_b = metrics_b.get(key, {})

            # Métricas numéricas (tienen 'mean')
            if "mean" in val_a and "mean" in val_b:
                diff_mean = val_b["mean"] - val_a["mean"]
                diff_final = val_b.get("final", 0) - val_a.get("final", 0)

                # Calcular porcentaje de diferencia relativa
                base = val_a["mean"] if val_a["mean"] != 0 else 1.0
                pct_diff = (diff_mean / abs(base)) * 100

                comparison["metrics_comparison"][key] = {
                    "a_mean": round(val_a["mean"], 4),
                    "b_mean": round(val_b["mean"], 4),
                    "a_final": round(val_a.get("final", 0), 4),
                    "b_final": round(val_b.get("final", 0), 4),
                    "diff_mean": round(diff_mean, 4),
                    "diff_final": round(diff_final, 4),
                    "pct_change": round(pct_diff, 2),
                    "winner": self.variant_a_name if diff_mean < 0 else self.variant_b_name
                }
            # Métricas categóricas (tienen 'distribution')
            elif "distribution" in val_a and "distribution" in val_b:
                comparison["metrics_comparison"][key] = {
                    "a_distribution": val_a.get("distribution", {}),
                    "b_distribution": val_b.get("distribution", {}),
                    "a_most_common": val_a.get("most_common", "N/A"),
                    "b_most_common": val_b.get("most_common", "N/A"),
                }

        return comparison


class ABTestRunner:
    """Ejecuta pruebas A/B comparando dos variantes de experimento."""

    def __init__(self, variant_a: ABVariant, variant_b: ABVariant,
                 seed: Optional[int] = None, num_runs: int = 1):
        """
        Args:
            variant_a: Primera variante del experimento
            variant_b: Segunda variante del experimento
            seed: Semilla base para reproducibilidad (None = aleatorio)
            num_runs: Número de ejecuciones por variante (para promediar)
        """
        self.variant_a = variant_a
        self.variant_b = variant_b
        self.seed = seed if seed is not None else random.randint(0, 99999)
        self.num_runs = num_runs
        self.results: List[ABTestResult] = []

    def _run_single_variant(self, variant: ABVariant, run_seed: int) -> Dict:
        """Ejecuta una variante completa y retorna los datos recolectados."""
        # Fijar la semilla para reproducibilidad
        random.seed(run_seed)
        np.random.seed(run_seed)

        # Crear el runner con la configuración de la variante
        runner = ExperimentRunner(variant.config)

        # Aplicar overrides al agente baby si existen
        if variant.agent_overrides:
            for agent in runner.population_manager.agents:
                if getattr(agent, 'role', '') == 'baby':
                    for attr, value in variant.agent_overrides.items():
                        if '.' in attr:
                            # Soporte para atributos anidados (ej. 'q_learning.exploration_rate')
                            parts = attr.split('.')
                            obj = agent
                            for part in parts[:-1]:
                                obj = getattr(obj, part)
                            setattr(obj, parts[-1], value)
                        else:
                            setattr(agent, attr, value)
                    print(f"  [ABTest] Overrides aplicados a {agent.name}: {variant.agent_overrides}")

        # Ejecutar sin exportar (usaremos los datos del collector directamente)
        start_time = time.time()

        alive_agents = [a for a in runner.population_manager.agents if a.state.value != 'dead']

        for tick in range(1, variant.config.max_ticks + 1):
            runner.world.update(0.1)
            runner._handle_scheduled_events(tick)

            for agent in alive_agents:
                if agent.state.value == 'dead':
                    continue

                world_objects = [{'type': obj.type, 'position': obj.get_position(),
                                  'properties': obj.properties}
                                 for obj in runner.world.objects]
                other_agents = [a for a in alive_agents if a is not agent]

                perception = agent.perceive(world_objects, other_agents)
                result = agent.choose_action(perception)
                action = result[0] if isinstance(result, tuple) else result

                if hasattr(agent, "update_cognitive_systems"):
                    if hasattr(agent, "social_sensor"):
                        agent.execute_action(action, runner.world, other_agents)
                    else:
                        agent.execute_action(action, runner.world)

                    if tick % 10 == 0:
                        agent.update_cognitive_systems()
                    if tick % 1000 == 0:
                        agent.consolidate_memories()
                else:
                    agent.execute_action(action, runner.world)

            runner.data_collector.collect(tick, alive_agents)

            # Progreso reducido para AB tests
            if tick % (variant.config.max_ticks // 5) == 0:
                pct = (tick / variant.config.max_ticks) * 100
                print(f"    [{variant.name}] {pct:.0f}% ({tick}/{variant.config.max_ticks})")

        duration = time.time() - start_time

        return {
            "summary": runner.data_collector.get_summary(),
            "history": dict(runner.data_collector.history),
            "ticks": runner.data_collector.ticks,
            "duration": duration,
        }

    def run(self) -> List[ABTestResult]:
        """Ejecuta todas las corridas del test A/B."""
        print(f"\n{'='*60}")
        print(f"🧪 TEST A/B: {self.variant_a.name} vs {self.variant_b.name}")
        print(f"   Semilla base: {self.seed} | Corridas: {self.num_runs}")
        print(f"{'='*60}")

        self.results = []

        for run_idx in range(self.num_runs):
            run_seed = self.seed + run_idx
            print(f"\n--- Corrida {run_idx + 1}/{self.num_runs} (seed={run_seed}) ---")

            # Ejecutar variante A
            print(f"\n  🅰️  Ejecutando: {self.variant_a.name}")
            data_a = self._run_single_variant(self.variant_a, run_seed)

            # Ejecutar variante B
            print(f"\n  🅱️  Ejecutando: {self.variant_b.name}")
            data_b = self._run_single_variant(self.variant_b, run_seed)

            result = ABTestResult(
                variant_a_name=self.variant_a.name,
                variant_b_name=self.variant_b.name,
                summary_a=data_a["summary"],
                summary_b=data_b["summary"],
                history_a=data_a["history"],
                history_b=data_b["history"],
                ticks_a=data_a["ticks"],
                ticks_b=data_b["ticks"],
                seed=run_seed,
                duration_a=data_a["duration"],
                duration_b=data_b["duration"],
            )
            self.results.append(result)

            # Resumen rápido de la corrida
            comp = result.get_comparison()
            print(f"\n  📊 Resumen rápido (seed={run_seed}):")
            for metric, vals in comp["metrics_comparison"].items():
                if "diff_mean" in vals:
                    arrow = "▲" if vals["diff_mean"] > 0 else "▼"
                    print(f"    {metric:25s}: A={vals['a_mean']:.3f} | B={vals['b_mean']:.3f} | {arrow} {vals['pct_change']:+.1f}%")

        print(f"\n{'='*60}")
        print(f"✅ Test A/B completado: {self.num_runs} corrida(s)")
        print(f"{'='*60}")

        return self.results

    def export_results(self, output_dir: str = "logs/ab_tests") -> str:
        """Exporta todos los resultados a un archivo JSON."""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Nombre descriptivo
        name_a = self.variant_a.name.replace(" ", "_").lower()[:20]
        name_b = self.variant_b.name.replace(" ", "_").lower()[:20]
        filename = f"{output_dir}/ab_{name_a}_vs_{name_b}_{timestamp}.json"

        export_data = {
            "test_type": "AB_Test",
            "timestamp": timestamp,
            "seed_base": self.seed,
            "num_runs": self.num_runs,
            "variant_a": {
                "name": self.variant_a.name,
                "overrides": {k: str(v) for k, v in self.variant_a.agent_overrides.items()},
            },
            "variant_b": {
                "name": self.variant_b.name,
                "overrides": {k: str(v) for k, v in self.variant_b.agent_overrides.items()},
            },
            "runs": []
        }

        for result in self.results:
            run_data = {
                "seed": result.seed,
                "comparison": result.get_comparison(),
                "summary_a": result.summary_a,
                "summary_b": result.summary_b,
            }
            export_data["runs"].append(run_data)

        # Agregar promedios globales si hay múltiples corridas
        if len(self.results) > 1:
            export_data["averaged_comparison"] = self._compute_averaged_comparison()

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False, default=str)

        print(f"[ABTestRunner] Resultados exportados a {filename}")
        return filename

    def _compute_averaged_comparison(self) -> Dict[str, Any]:
        """Promedia las métricas de todas las corridas para un resultado agregado."""
        all_comparisons = [r.get_comparison() for r in self.results]

        averaged = {}
        # Obtener todas las métricas numéricas
        if not all_comparisons:
            return averaged

        first = all_comparisons[0]["metrics_comparison"]
        for key in first:
            if "a_mean" in first[key]:
                a_means = [c["metrics_comparison"][key]["a_mean"]
                           for c in all_comparisons if key in c["metrics_comparison"]]
                b_means = [c["metrics_comparison"][key]["b_mean"]
                           for c in all_comparisons if key in c["metrics_comparison"]]

                if a_means and b_means:
                    avg_a = np.mean(a_means)
                    avg_b = np.mean(b_means)
                    diff = avg_b - avg_a
                    base = avg_a if avg_a != 0 else 1.0

                    averaged[key] = {
                        "avg_a_mean": round(float(avg_a), 4),
                        "avg_b_mean": round(float(avg_b), 4),
                        "avg_diff": round(float(diff), 4),
                        "avg_pct_change": round(float((diff / abs(base)) * 100), 2),
                        "winner": self.variant_a.name if diff < 0 else self.variant_b.name,
                    }

        return averaged
