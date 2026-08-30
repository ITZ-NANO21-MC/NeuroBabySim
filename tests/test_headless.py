import sys
import os
import unittest
import tempfile

# Añadir la raíz del proyecto al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from runners.headless_runner import HeadlessSimulator

class TestHeadlessSimulator(unittest.TestCase):
    """Pruebas unitarias para la ejecución de simulaciones en modo headless."""

    def setUp(self):
        """Prepara el entorno aislado temporal para la simulación."""
        self.temp_dir = tempfile.TemporaryDirectory()
        # Inicializar el simulador pasando el directorio temporal
        self.simulator = HeadlessSimulator(
            sim_id="test_headless",
            save_dir=self.temp_dir.name
        )

    def tearDown(self):
        """Limpia el entorno temporal."""
        self.temp_dir.cleanup()

    def test_headless_execution(self):
        """Prueba que el simulador pueda correr 100 ticks sin crashear y guarde sus archivos."""
        max_ticks = 100
        
        # Ejecutar la simulación
        result = self.simulator.run(max_ticks=max_ticks)
        
        # Verificar que el diccionario de retorno tenga la estructura esperada
        self.assertIn('sim_id', result)
        self.assertIn('baby_name', result)
        self.assertIn('stats', result)
        self.assertEqual(result['sim_id'], "test_headless")
        
        # Verificar que las estadísticas reflejen los ticks ejecutados
        self.assertGreaterEqual(result['stats']['total_ticks'], max_ticks)
        
        # Extraer nombres de archivos esperados
        baby_name = result['baby_name']
        pkl_file = f"{baby_name}_brain.pkl"
        json_file = f"{baby_name}_state.json"
        db_file = result['db_name']
        
        # Verificar que los archivos realmente se crearon en la carpeta temporal
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir.name, pkl_file)), "El archivo .pkl del cerebro no se guardó.")
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir.name, json_file)), "El archivo .json del estado no se guardó.")
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir.name, db_file)), "La base de datos SQLite no se creó.")

if __name__ == '__main__':
    unittest.main()
