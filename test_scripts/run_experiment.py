#!/usr/bin/env python3
# run_experiment.py
"""
Script de entrada para ejecutar experimentos científicos de NeuroBabySim.
Uso: python run_experiment.py [ruta_al_config.json/yaml]
"""

import sys
import os

# Agrega la raíz del proyecto al path para soportar ejecuciones locales y globales
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from experiments.designer import ExperimentDesigner
from experiments.runner import ExperimentRunner

def main():
    if len(sys.argv) < 2:
        print("Uso: python run_experiment.py <ruta_al_config.json/yaml>")
        print("Como no especificaste un archivo, generaremos un archivo de prueba 'experiments/prebuilt/test_exp.yaml' y lo correremos.\n")
        
        test_file = "experiments/prebuilt/test_exp.yaml"
        if not os.path.exists(test_file):
            ExperimentDesigner.save_template(test_file)
            
        config_path = test_file
    else:
        config_path = sys.argv[1]

    print(f"Cargando experimento desde: {config_path}")
    
    try:
        # 1. Cargar el diseño
        config = ExperimentDesigner.load_from_file(config_path)
        
        # 2. Inicializar el Runner
        runner = ExperimentRunner(config)
        
        # 3. Ejecutar y generar reporte
        report_file = runner.run()
        
        print(f"\n¡Experimento finalizado! Revisa los resultados en: {report_file}")
        
    except Exception as e:
        print(f"\n[ERROR] Falló la ejecución del experimento: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Agrega el path del proyecto por si se ejecuta desde otro lado
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    main()
