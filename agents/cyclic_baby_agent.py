import random
from collections import defaultdict
from typing import Tuple
import networkx as nx

from cognition.learning.cyclic_engine import CyclicEngine

PERCEPTION_ENERGY_DECAY = 0.01
CURIOSITY_BOOST = 0.05
NEARBY_DISTANCE = 5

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

    def dissipate(self, action, outcome):
        """
        EL RETORNO (1 - 1):
        La acción altera el entorno y disipa la energía (ej. comer baja el hambre).
        El sistema aprende (el Potencial cambia) y vuelve a un nuevo estado de equilibrio (un nuevo 0).
        """
        # 1. Disipar la energía basada en el resultado
        if action == 'eat':
            self.energy['hunger'] *= 0.5
        elif action == 'sleep':
            self.energy['fatigue'] *= 0.2
            
        # 2. El residuo de la acción se convierte en aprendizaje (El nuevo 0)
        # Aquí actualizaremos la q_table y el semantic_graph
        pass
