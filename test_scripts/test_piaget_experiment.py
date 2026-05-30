# test_scripts/test_piaget_experiment.py
"""
Validación Psicológica — Semana 1: Prueba de Piaget (Permanencia del Objeto).

Hipótesis:
    Un agente BabyAgentV3 con Q-learning activo continuará eligiendo acciones de
    búsqueda (navigate_to_food, explore) después de que la manzana desaparezca
    de su campo visual. Esto evidencia un modelo interno del mundo — el objeto
    "sigue existiendo" aunque no sea visible.

Criterios de éxito:
    1. El bebé elige >= MIN_SEARCH_ACTIONS acciones de búsqueda post-ocultamiento.
    2. El bebé sobrevive los TOTAL_TICKS sin morir de hambre/energía.
    3. La Q-table tiene >= MIN_Q_ENTRIES entradas (aprendizaje activo ocurrió).
    4. El bebé alcanza la etapa Sensoriomotora o superior (stage >= 1).

Ejecutar:
    python test_scripts/test_piaget_experiment.py
    python -m unittest test_scripts.test_piaget_experiment -v
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments.runner import ExperimentRunner
from experiments.prebuilt.piaget import get_config, HIDE_TICK, SEARCH_ACTIONS

# ──────────────────────────────────────────────
# Parámetros del experimento
# ──────────────────────────────────────────────
TOTAL_TICKS       = 300   # Duración total
MIN_SEARCH_ACTIONS = 5    # Mínimo de acciones de búsqueda post-ocultamiento
MIN_Q_ENTRIES      = 10   # Mínimo de entradas en Q-table (aprendizaje activo)


class TestPiagetObjectPermanence(unittest.TestCase):
    """Valida el Test de Permanencia del Objeto de Piaget sobre BabyAgentV3."""

    @classmethod
    def setUpClass(cls):
        """Ejecuta la simulación headless UNA vez y guarda resultados."""
        print("\n" + "="*60)
        print("🧪 PRUEBA DE PIAGET — Permanencia del Objeto")
        print("="*60)
        print(f"   Duración: {TOTAL_TICKS} ticks")
        print(f"   Ocultamiento de manzana: tick {HIDE_TICK}")
        print(f"   Acciones de búsqueda monitoreadas: {SEARCH_ACTIONS}")
        print("="*60)

        config = get_config(max_ticks=TOTAL_TICKS)
        runner = ExperimentRunner(config)

        # Obtener referencia directa al baby
        cls.baby = runner.population_manager.get_main_baby()
        if cls.baby is None:
            raise RuntimeError("No se encontró agente baby en la simulación.")

        # Contadores para los assertions
        cls.search_actions_before_hide = 0
        cls.search_actions_after_hide  = 0
        cls.action_log = []   # Log completo de acciones con tick

        alive = [a for a in runner.population_manager.agents
                 if a.state.value != 'dead']

        for tick in range(1, TOTAL_TICKS + 1):
            # 1. Actualizar mundo
            runner.world.update(0.1)

            # 2. Ejecutar eventos programados (mover manzana en tick HIDE_TICK)
            runner._handle_scheduled_events(tick)

            # 3. Preparar contexto de percepción
            world_objects = [
                {
                    'type': obj.type,
                    'position': obj.get_position(),
                    'properties': obj.properties
                }
                for obj in runner.world.objects
            ]
            other_agents = [a for a in alive if a is not cls.baby]

            # 4. Ciclo perceive → decide → ejecutar
            perception = cls.baby.perceive(world_objects, other_agents)
            result     = cls.baby.choose_action(perception)
            action     = result[0] if isinstance(result, tuple) else result

            # 5. Registrar acción antes/después del ocultamiento
            cls.action_log.append({'tick': tick, 'action': action})
            if action in SEARCH_ACTIONS:
                if tick <= HIDE_TICK:
                    cls.search_actions_before_hide += 1
                else:
                    cls.search_actions_after_hide += 1

            # 6. Ejecutar acción (V3 acepta other_agents como parámetro opcional)
            cls.baby.execute_action(action, runner.world, other_agents)

            # 7. Actualizar sistemas cognitivos periódicamente
            if tick % 10 == 0:
                cls.baby.update_cognitive_systems()
            if tick % 1000 == 0:
                cls.baby.consolidate_memories()

            # 8. Recolectar métricas
            runner.data_collector.collect(tick, alive)

            # Progreso por consola
            if tick % 100 == 0 or tick == HIDE_TICK:
                label = " ← [MANZANA OCULTA]" if tick == HIDE_TICK else ""
                print(f"   Tick {tick:4d}/{TOTAL_TICKS} | "
                      f"Hambre: {cls.baby.hunger:5.1f} | "
                      f"Energía: {cls.baby.energy:5.1f} | "
                      f"Acción: {action}{label}")

        cls.summary = runner.data_collector.get_summary()

        # Reporte final
        print("\n" + "─"*60)
        print(f"   Búsquedas PRE-ocultamiento  (ticks 1-{HIDE_TICK}):    "
              f"{cls.search_actions_before_hide}")
        print(f"   Búsquedas POST-ocultamiento (ticks {HIDE_TICK+1}-{TOTAL_TICKS}): "
              f"{cls.search_actions_after_hide}")
        q_size = cls.summary.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        print(f"   Tamaño Q-table final:                         {q_size}")
        stage = getattr(
            getattr(cls.baby, 'development_tracker', None),
            'current_stage', None
        )
        print(f"   Etapa de desarrollo final:                    {stage}")
        print("─"*60)

    # ──────────────────────────────────────────────
    # Tests
    # ──────────────────────────────────────────────

    def test_1_baby_searches_after_object_disappears(self):
        """[Piaget] El bebé debe buscar la comida después de su desaparición."""
        self.assertGreaterEqual(
            self.search_actions_after_hide,
            MIN_SEARCH_ACTIONS,
            f"Esperadas >= {MIN_SEARCH_ACTIONS} búsquedas post-ocultamiento, "
            f"obtenidas: {self.search_actions_after_hide}. "
            f"El bebé no demostró permanencia del objeto."
        )

    def test_2_search_actions_occur_both_phases(self):
        """[Piaget] El bebé debe buscar en ambas fases (antes y después)."""
        self.assertGreater(
            self.search_actions_before_hide, 0,
            "El bebé no realizó ninguna búsqueda ANTES del ocultamiento."
        )
        self.assertGreater(
            self.search_actions_after_hide, 0,
            "El bebé no realizó ninguna búsqueda DESPUÉS del ocultamiento."
        )

    def test_3_baby_survives_full_experiment(self):
        """[Piaget] El bebé debe sobrevivir los {TOTAL_TICKS} ticks completos."""
        self.assertNotEqual(
            self.baby.state.value, 'dead',
            f"El bebé murió durante el experimento. "
            f"Estado final: {self.baby.state.value}, "
            f"Hambre: {self.baby.hunger:.1f}, Energía: {self.baby.energy:.1f}"
        )

    def test_4_q_learning_is_active(self):
        """[Piaget] La Q-table debe contener aprendizaje activo."""
        q_size = self.summary.get('metrics', {}).get('q_table_size', {}).get('final', 0)
        self.assertGreater(
            q_size, MIN_Q_ENTRIES,
            f"Q-table demasiado pequeña ({q_size} entradas). "
            f"El Q-learning no está activo."
        )

    def test_5_hunger_stays_manageable(self):
        """[Piaget] El hambre promedio debe mantenerse < 80 (sobrevivencia básica)."""
        hunger_mean = self.summary.get('metrics', {}).get('hunger', {}).get('mean', 100)
        self.assertLess(
            hunger_mean, 80,
            f"Hambre promedio muy alta: {hunger_mean:.1f}. "
            f"El bebé no gestionó su supervivencia básica."
        )

    def test_6_action_variety_shows_learning(self):
        """[Piaget] El bebé debe haber usado al menos 3 tipos distintos de acciones."""
        unique_actions = set(entry['action'] for entry in self.action_log)
        self.assertGreaterEqual(
            len(unique_actions), 3,
            f"El bebé solo usó {len(unique_actions)} acción(es) distintas: "
            f"{unique_actions}. Se esperan >= 3."
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
