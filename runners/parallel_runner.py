# runners/parallel_runner.py
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import multiprocessing
import sqlite3
from runners.headless_runner import HeadlessSimulator
from core.data_manager import DataManager

def run_single_simulation(sim_id, max_ticks, config_overrides=None):
    """Punto de entrada independiente para cada proceso en el pool."""
    sim = HeadlessSimulator(sim_id=str(sim_id), config_overrides=config_overrides)
    return sim.run(max_ticks=max_ticks)

class ParallelSimulationRunner:
    """
    Gestor para ejecutar multiples simulaciones headless en paralelo
    y consolidar los resultados de SQLite de forma segura.
    """
    def __init__(self, num_processes=None, save_dir="saves"):
        self.num_processes = num_processes or multiprocessing.cpu_count()
        self.save_dir = save_dir
        os.makedirs(self.save_dir, exist_ok=True)
        
    def run_batch(self, num_simulations, max_ticks=1000, config_overrides=None):
        print(f"=== Iniciando {num_simulations} simulaciones usando {self.num_processes} núcleos ===")
        
        args = [(i, max_ticks, config_overrides) for i in range(num_simulations)]
        
        # Ejecucion en paralelo
        with multiprocessing.Pool(processes=self.num_processes) as pool:
            results = pool.starmap(run_single_simulation, args)
            
        print("\n=== Consolidando Bases de Datos Temporales ===")
        self._consolidate_databases(results)
        self._print_brain_report(results)
        return results

    def _consolidate_databases(self, results):
        """Une todas las bases de datos memory_X.db en el memory.db principal."""
        main_db = os.path.join(self.save_dir, "memory.db")
        
        # Asegurar que la BD principal tenga la estructura (usando init del DataManager)
        dm = DataManager(save_dir=self.save_dir, db_name="memory.db")
        
        conn_main = sqlite3.connect(main_db)
        cursor_main = conn_main.cursor()
        
        for res in results:
            temp_db_name = res['db_name']
            temp_db_path = os.path.join(self.save_dir, temp_db_name)
            
            if not os.path.exists(temp_db_path):
                continue
                
            try:
                # Unir la DB temporal y hacer un INSERT SELECT masivo
                cursor_main.execute(f"ATTACH DATABASE '{temp_db_path}' AS temp_db")
                
                # Verificar si existen tablas en la temporal antes de insertar
                cursor_main.execute("SELECT name FROM temp_db.sqlite_master WHERE type='table' AND name='episodic_events'")
                if cursor_main.fetchone():
                    cursor_main.execute("""
                        INSERT INTO main.episodic_events 
                        (agent_id, tick, event_type, object_id, location_x, location_y, emotion_context, reward)
                        SELECT agent_id, tick, event_type, object_id, location_x, location_y, emotion_context, reward 
                        FROM temp_db.episodic_events
                    """)
                    conn_main.commit()
                
                cursor_main.execute("DETACH DATABASE temp_db")
                
                # Eliminar archivo temporal tras consolidar
                os.remove(temp_db_path)
                print(f"[Consolidación] {temp_db_name} -> OK")
            except Exception as e:
                print(f"[Consolidación ERROR] Falló al unir {temp_db_name}: {e}")
                
        conn_main.close()
        print(f"Todas las simulaciones se han guardado exitosamente en '{main_db}'.")

    def _print_brain_report(self, results):
        """Imprime un reporte clasificatorio de los cerebros generados (Universos Independientes)."""
        print("\n" + "=" * 70)
        print("🧠  REPORTE DE CEREBROS GENERADOS (Universos Independientes)")
        print("=" * 70)
        print(f"{'Universo':<20} {'Estado':<10} {'Edad':<10} {'Hambre':<10} {'Tiempo':<10} {'Archivos'}")
        print("-" * 70)
        
        # Ordenar por edad (mayor edad = sobrevivió más)
        sorted_results = sorted(results, key=lambda r: r['final_age'], reverse=True)
        
        for i, res in enumerate(sorted_results):
            marker = " 🏆" if i == 0 else ""
            baby_name = res.get('baby_name', f"Baby-Sim{res['sim_id']}")
            pkl_file = res.get('brain_files', {}).get('pkl', 'N/A')
            
            print(f"{baby_name:<20} {res['final_state']:<10} {res['final_age']:<10} "
                  f"{res['final_hunger']:<10.1f} {res['stats']['simulation_time']:<10.2f} "
                  f"{pkl_file}{marker}")
        
        best = sorted_results[0]
        best_name = best.get('baby_name', f"Baby-Sim{best['sim_id']}")
        
        print("-" * 70)
        print(f"\n🏆 MEJOR CEREBRO: {best_name} (Edad: {best['final_age']}, Estado: {best['final_state']})")
        print(f"   Para cargar este cerebro en modo gráfico:")
        print(f"   python3 main_v3.py --load_brain {best_name}")
        print("=" * 70)
        
        return best_name
        
if __name__ == "__main__":
    runner = ParallelSimulationRunner()
    
    # Ejemplo: Correr 4 simulaciones de 200 ticks cada una
    results = runner.run_batch(num_simulations=4, max_ticks=200)
    
    print("\n=== Resultados Resumidos ===")
    for r in results:
        baby_name = r.get('baby_name', f"Baby-Sim{r['sim_id']}")
        print(f"Sim {r['sim_id']}: Bebé={baby_name}, Estado={r['final_state']}, Edad={r['final_age']}, Tiempo={r['stats']['simulation_time']:.2f}s")

