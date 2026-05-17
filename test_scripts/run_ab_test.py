#!/usr/bin/env python3
# run_ab_test.py
"""
Script de entrada para ejecutar tests A/B comparando dos configuraciones de agente.
Uso: python run_ab_test.py [config_a.yaml] [config_b.yaml]
     python run_ab_test.py  (ejecuta demo con exploración alta vs baja)
"""

import sys
import os

# Agrega la raíz del proyecto al path para soportar ejecuciones locales y globales
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from experiments.designer import ExperimentDesigner, ExperimentConfig
from experiments.ab_test_runner import ABTestRunner, ABVariant
from experiments.report_generator import ReportGenerator


def create_demo_config():
    """Crea una configuración base compartida para el demo A/B."""
    return {
        "experiment_id": "ab_demo",
        "name": "Demo A/B",
        "description": "Comparación de exploración alta vs baja",
        "max_ticks": 1000,
        "collect_interval": 10,
        "environment": {
            "world_width": 800,
            "world_height": 600,
            "initial_objects": [
                {"type": "apple", "position": [400, 300]},
                {"type": "water", "position": [200, 400]},
            ]
        },
        "population": {
            "baby": 1,
            "caregiver": 1,
            "peer": 0,
            "stranger": 0
        },
        "scheduled_events": []
    }


def main():
    if len(sys.argv) >= 3:
        # Modo: dos archivos de configuración
        config_a = ExperimentDesigner.load_from_file(sys.argv[1])
        config_b = ExperimentDesigner.load_from_file(sys.argv[2])

        name_a = sys.argv[1] if len(sys.argv) < 5 else sys.argv[3]
        name_b = sys.argv[2] if len(sys.argv) < 5 else sys.argv[4]

        variant_a = ABVariant(name=name_a, config=config_a)
        variant_b = ABVariant(name=name_b, config=config_b)
    else:
        # Modo demo: misma config, diferentes parámetros de exploración
        print("Uso: python run_ab_test.py [config_a.yaml] [config_b.yaml]")
        print("Ejecutando demo: Exploración Alta (0.7) vs Exploración Baja (0.1)\n")

        base = create_demo_config()
        config = ExperimentConfig(base)

        variant_a = ABVariant(
            name="Exploración Alta (ε=0.7)",
            config=config,
            agent_overrides={"q_learning.exploration_rate": 0.7}
        )
        variant_b = ABVariant(
            name="Exploración Baja (ε=0.1)",
            config=config,
            agent_overrides={"q_learning.exploration_rate": 0.1}
        )

    try:
        # Ejecutar test A/B
        runner = ABTestRunner(variant_a, variant_b, seed=42, num_runs=1)
        results = runner.run()

        # Exportar datos crudos JSON
        json_path = runner.export_results()

        # Generar reportes HTML y Markdown
        html_path = ReportGenerator.from_ab_test_json(json_path, output_format="html")
        md_path = ReportGenerator.from_ab_test_json(json_path, output_format="md")

        print(f"\n🎉 ¡Test A/B completado!")
        print(f"   📄 Datos: {json_path}")
        print(f"   🌐 Reporte HTML: {html_path}")
        print(f"   📝 Reporte Markdown: {md_path}")

    except Exception as e:
        print(f"\n[ERROR] Falló el test A/B: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
