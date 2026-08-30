import random
from collections import defaultdict
import networkx as nx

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

    def perceive(self, world_state):
        """El agente observa el universo que lo rodea y actualiza su Energía."""
        # Aquí actualizaremos self.current_state y self.energy basados en el entorno.
        pass

    def compute_activation(self, possible_actions):
        """
        EL CICLO (0 + 1): 
        Multiplicamos el Potencial (lo que sabe que puede hacer) 
        por la Energía (lo que necesita hacer).
        """
        activation = {}
        total_energy = sum(self.energy[k] * self.energy_weights[k] for k in self.energy)
        
        for act in possible_actions:
            # Cuánto vale esta acción según su experiencia pasada (0)
            potential_val = self.q_table[self.current_state][act] if self.current_state else 0.1
            
            # La activación es el Potencial impulsado por la Energía Total
            activation[act] = potential_val * total_energy
            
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
