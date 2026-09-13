import random
from collections import defaultdict
from typing import Optional, Tuple
import networkx as nx

from cognition.learning.cyclic_engine import CyclicEngine
from cognition.learning.outcome import Outcome

PERCEPTION_ENERGY_DECAY = 0.01
CURIOSITY_BOOST = 0.05
NEARBY_DISTANCE = 5
AVAILABLE_ACTIONS = ("eat", "sleep", "move_up", "move_down", "move_left", "move_right")

# --- FILOSOFÍA HECHA CÓDIGO ---
# Este agente representa la teoría del ciclo 0+1 = 1-1.
# Aquí, la inteligencia no es seguir órdenes, sino la emergencia matemática
# del equilibrio entre el Potencial (0) y la Energía (1).

class CyclicBabyAgent:
    def __init__(self, name="Baby-V4-Cyclic"):
        self.name = name
        
        # ==========================================
        # EL POTENCIAL (0): La Estructura Vacía
        # Representa lo que el agente "sabe", pero que por sí solo no hace nada.
        # Es el lienzo en blanco (el vacío) esperando ser activado.
        # ==========================================
        self.q_table = defaultdict(lambda: defaultdict(float))  # Mapa estado -> acción
        self.semantic_graph = nx.Graph()                        # Red de conceptos
        self.episodic_buffer = []                               # Recuerdos recientes
        
        # ==========================================
        # LA ENERGÍA (1): La Causa / La Chispa
        # Representa la perturbación del vacío. Sin energía, no hay movimiento.
        # ==========================================
        self.energy = {
            'hunger': 0.5,      # Impulso de supervivencia
            'fatigue': 0.3,     # Impulso de descanso
            'curiosity': 0.8,   # Impulso de descubrir lo desconocido
            'social_urge': 0.5, # Impulso de conexión
            'error_arousal': 0.0 # Nivel de alerta ante el fracaso/sorpresa
        }
        
        # Pesos biológicos: ¿Qué energía importa más en este momento?
        self.energy_weights = {
            'hunger': 1.0, 
            'fatigue': 0.8, 
            'curiosity': 0.6, 
            'social_urge': 0.5, 
            'error_arousal': 0.9
        }
        
        self.current_state = None
        self.cyclic_engine = CyclicEngine(self)

    def derive_state(self) -> Tuple[int, int, int]:
        """Convierte la energía en una tupla de features binarizadas (umbral 0.5).

        Returns:
            Tupla (hambre_bin, fatiga_bin, curiosidad_bin): cada bit 1 si el
            valor correspondiente de la energía es >= 0.5, 0 en caso contrario.
            Si la energía está vacía o es None, devuelve (0, 0, 0).
        """
        if not self.energy:
            return (0, 0, 0)
        threshold = 0.5
        return (
            1 if self.energy.get("hunger", 0.0) >= threshold else 0,
            1 if self.energy.get("fatigue", 0.0) >= threshold else 0,
            1 if self.energy.get("curiosity", 0.0) >= threshold else 0,
        )

    def perceive(self, world_state):
        """El agente observa el universo que lo rodea y actualiza su Energía.

        Mínimo viable de la Tarea 1.3:
        - El hambre y la fatiga crecen lentamente con el tiempo (necesidad que aumenta).
        - Si hay una manzana cerca, la curiosidad se eleva (el agente "nota" la comida).
        - Al final se deriva y se guarda el estado actual binarizado.
        """
        if world_state is None:
            return

        # Decaimiento de necesidades básicas con el tiempo (cota superior 1.0)
        self.energy["hunger"] = min(1.0, self.energy.get("hunger", 0.0) + PERCEPTION_ENERGY_DECAY)
        self.energy["fatigue"] = min(1.0, self.energy.get("fatigue", 0.0) + PERCEPTION_ENERGY_DECAY)

        # Curiosidad facial: comida cercana llama la atención
        for obj in world_state:
            if obj.get("type") == "apple" and obj.get("distance", float("inf")) <= NEARBY_DISTANCE:
                self.energy["curiosity"] = min(
                    1.0, self.energy.get("curiosity", 0.0) + CURIOSITY_BOOST
                )
                break

        # Estado actual binarizado
        self.current_state = self.derive_state()

    def compute_activation(self, possible_actions):
        """
        EL CICLO (0 + 1):
        Multiplicamos el Potencial (lo que sabe que puede hacer)
        por la Energía (lo que necesita hacer).
        """
        if not possible_actions:
            return {}
        if self.current_state is None:
            self.current_state = self.derive_state()

        activation = {}
        energy_total = self.cyclic_engine.total_energy()
        for act in possible_actions:
            # Potencial conocido desde la Q-table (0)
            potential_val = self.cyclic_engine.potential(self.current_state, act)
            if potential_val == 0.0:
                # Acción nunca probada: default bajo, amplificado por curiosidad
                potential_val = 0.1 * (1 + self.energy.get("curiosity", 0.0))
            # La activación es el Potencial impulsado por la Energía Total
            activation[act] = potential_val * energy_total

        return activation

    def select_action(self, possible_actions):
        """Decide qué hacer basado en la mayor activación."""
        activ = self.compute_activation(possible_actions)
        if not activ:
            return random.choice(possible_actions)
        
        # Añadir un factor de caos/libre albedrío basado en la curiosidad
        if random.random() < (self.energy['curiosity'] * 0.2):
            return random.choice(possible_actions)
            
        return max(activ, key=activ.get)

    def execute_action(self, action: str, world_state=None) -> Outcome:
        """Construye el Outcome de una acción a partir del mundo percibido.

        NO muta self.energy: disipa el efecto sobre una copia local para derivar
        el next_state; la mutación real la aplica dissipate. Las señales
        (novelty/surprise/prediction_error) salen del mundo percibido.
        """
        world_state = world_state or []
        outcome = Outcome()

        # Registrar objetos percibidos en el grafo semántico y medir novedad
        novel_count = 0
        total_count = 0
        for obj in world_state:
            obj_type = obj.get("type")
            if not obj_type:
                continue
            total_count += 1
            if not self.semantic_graph.has_node(obj_type):
                self.semantic_graph.add_node(obj_type)
                novel_count += 1

        # Señales del mundo (solo en acciones de movimiento)
        if action in ("move_up", "move_down", "move_left", "move_right"):
            if total_count > 0:
                outcome.novelty = novel_count / total_count
                outcome.surprise = outcome.novelty * 0.5
                outcome.prediction_error = outcome.surprise

        # next_state: efecto simulado en copia local (sin mutar el agente)
        sim_energy = dict(self.energy)
        if action == "eat":
            sim_energy["hunger"] = min(1.0, max(0.0, sim_energy.get("hunger", 0.0) * 0.5))
        elif action == "sleep":
            sim_energy["fatigue"] = min(1.0, max(0.0, sim_energy.get("fatigue", 0.0) * 0.2))
        threshold = 0.5
        outcome.next_state = (
            1 if sim_energy.get("hunger", 0.0) >= threshold else 0,
            1 if sim_energy.get("fatigue", 0.0) >= threshold else 0,
            1 if sim_energy.get("curiosity", 0.0) >= threshold else 0,
        )

        return outcome

    def run_tick(self, world_state) -> Optional[Outcome]:
        """EL LATIDO: ejecuta el ciclo completo 0+1=1-1 en un tick.

        percibir → activar → decidir → ejecutar → disipar/aprender.
        Devuelve el Outcome del tick, o None si el mundo es None/no hay acciones.
        """
        if world_state is None:
            return None

        # 1. Percibir: decaimiento de necesidades + curiosidad por comida cercana
        self.perceive(world_state)

        # 2. Activar el Potencial con la Energía
        activation = self.compute_activation(AVAILABLE_ACTIONS)
        if not activation:
            return None

        # 3. Decidir (con caos/libre albedrío basado en curiosidad)
        action = self.select_action(AVAILABLE_ACTIONS)

        # 4. Ejecutar: construir el Outcome desde el mundo percibido
        outcome = self.execute_action(action, world_state)

        # 5. Disipar + aprender: muta energía, Bellman, episodio
        self.dissipate(action, outcome)

        return outcome

    def dissipate(self, action: str, outcome: Optional[Outcome]) -> None:
        """
        EL RETORNO (1 - 1):
        La acción altera el entorno y disipa la energía (ej. comer baja el hambre).
        El residuo se convierte en aprendizaje (el nuevo 0'): el motor actualiza
        la Q-table y el grafo semántico, y el ciclo vuelve a un nuevo equilibrio.
        """
        # Guard clauses: sin acción o sin resultado no hay disipación que aplicar
        if action is None or outcome is None:
            return

        # 1. Disipar la energía basada en la acción ejecutada
        if action == 'eat':
            self.energy['hunger'] = min(1.0, max(0.0, self.energy['hunger'] * 0.5))
        elif action == 'sleep':
            self.energy['fatigue'] = min(1.0, max(0.0, self.energy['fatigue'] * 0.2))

        # 2. La sorpresa apaga la curiosidad; el error de predicción queda marcado
        surprise = getattr(outcome, 'surprise', 0.0)
        self.energy['curiosity'] = min(
            1.0, max(0.0, self.energy.get('curiosity', 0.0) * (1 - 0.1 * surprise))
        )
        prediction_error = getattr(outcome, 'prediction_error', 0.0)
        self.energy['error_arousal'] = min(1.0, max(0.0, prediction_error))

        # 3. Estado en el que se decidió la acción (guard por si se llama aislado)
        if self.current_state is None:
            self.current_state = self.derive_state()

        # 4. El motor ejecuta el aprendizaje: muta q_table + grafo semántico
        reward = self.cyclic_engine.learn(self.current_state, action, outcome)

        # 5. El residuo de la acción queda registrado como episodio (memoria)
        self.episodic_buffer.append(
            (self.current_state, action, reward, getattr(outcome, 'next_state', None))
        )
