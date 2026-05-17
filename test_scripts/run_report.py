#!/usr/bin/env python3
# run_report.py
"""
Genera reportes HTML/Markdown a partir de archivos JSON de experimentos existentes.
Uso: python run_report.py <archivo.json> [html|md]
"""

import sys
import os

# Agrega la raíz del proyecto al path para soportar ejecuciones locales y globales
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from experiments.report_generator import ReportGenerator


def main():
    if len(sys.argv) < 2:
        print("Uso: python run_report.py <archivo.json> [html|md]")
        print("  html = Genera reporte HTML (por defecto)")
        print("  md   = Genera reporte Markdown")
        print("\nEjemplos:")
        print("  python run_report.py logs/experiments/template_01_20260517.json")
        print("  python run_report.py logs/ab_tests/ab_result.json md")
        return

    json_path = sys.argv[1]
    output_format = sys.argv[2] if len(sys.argv) >= 3 else "html"

    if not os.path.exists(json_path):
        print(f"[ERROR] Archivo no encontrado: {json_path}")
        return

    try:
        # Detectar si es un test A/B o un experimento individual
        import json
        with open(json_path, 'r') as f:
            data = json.load(f)

        if data.get("test_type") == "AB_Test":
            print(f"Detectado: Test A/B")
            report_path = ReportGenerator.from_ab_test_json(json_path, output_format)
        else:
            print(f"Detectado: Experimento individual")
            report_path = ReportGenerator.from_experiment_json(json_path, output_format)

        print(f"\n✅ Reporte generado: {report_path}")

    except Exception as e:
        print(f"\n[ERROR] Falló la generación del reporte: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
