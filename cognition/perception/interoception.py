# cognition/perception/interoception.py
import numpy as np
import time 
from typing import Dict

class InteroceptivePerception:
    """Sistema de percepción interna del agente (sensaciones corporales)"""
    
    def __init__(self):
        self.sensations = {}
        self.sensation_history = []
        self.history_limit = 100
        
        # Umbrales para diferentes sensaciones
        self.thresholds = {
            'hunger_pain': 70.0,  # Hambre > 70% duele
            'starvation': 90.0,    # Hambre > 90% es inminente muerte
            'exhaustion': 20.0,    # Energía < 20% es agotamiento
            'critical_energy': 5.0, # Energía < 5% es crítico
        }
        
        # Intensidades base de sensaciones
        self.base_intensities = {
            'hunger': 0.1,
            'fatigue': 0.05,
            'pain': 0.0,
            'comfort': 0.3,
            'discomfort': 0.0
        }
    
    def perceive(self, internal_state: Dict) -> Dict:
        """Procesa sensaciones internas del agente"""
        sensations = {}
        
        # Procesar hambre
        hunger = internal_state.get('hunger', 0)
        sensations['hunger'] = self._calculate_hunger_sensation(hunger)
        
        # Procesar energía (fatiga)
        energy = internal_state.get('energy', 100)
        sensations['fatigue'] = self._calculate_fatigue_sensation(energy)
        
        # Procesar dolor (combinación de factores negativos)
        sensations['pain'] = self._calculate_pain_sensation(hunger, energy)
        
        # Procesar comodidad/incomodidad
        sensations['comfort'] = self._calculate_comfort_sensation(hunger, energy)
        sensations['discomfort'] = 1.0 - sensations['comfort']
        
        # Detectar estados críticos
        sensations['critical'] = self._detect_critical_states(hunger, energy)
        
        # Calcular estado emocional general (simplificado)
        sensations['valence'] = self._calculate_valence(sensations)
        sensations['arousal'] = self._calculate_arousal(sensations)
        
        # Añadir metadatos
        sensations['timestamp'] = time.time()
        sensations['raw_values'] = {
            'hunger': hunger,
            'energy': energy
        }
        
        # Actualizar historial
        self._update_history(sensations)
        
        # Calcular tendencias
        sensations['trends'] = self._calculate_trends()
        
        self.sensations = sensations
        return sensations
    
    def _calculate_hunger_sensation(self, hunger: float) -> float:
        """Calcula intensidad de sensación de hambre"""
        # Función sigmoide para hambre
        if hunger < 30:
            return 0.0
        elif hunger > 90:
            return 1.0
        else:
            # Normalizar entre 30 y 90
            normalized = (hunger - 30) / 60
            return 1.0 / (1.0 + np.exp(-10 * (normalized - 0.5)))
    
    def _calculate_fatigue_sensation(self, energy: float) -> float:
        """Calcula intensidad de fatiga"""
        if energy > 70:
            return 0.0
        elif energy < 10:
            return 1.0
        else:
            # Fatiga aumenta cuando energía baja
            normalized = (70 - energy) / 60
            return normalized ** 2  # Cuadrático para que crezca rápido
    
    def _calculate_pain_sensation(self, hunger: float, energy: float) -> float:
        """Calcula sensación de dolor"""
        pain = 0.0
        
        # Dolor por hambre extrema
        if hunger > self.thresholds['hunger_pain']:
            hunger_pain = (hunger - self.thresholds['hunger_pain']) / (100 - self.thresholds['hunger_pain'])
            pain = max(pain, hunger_pain)
        
        # Dolor por agotamiento
        if energy < self.thresholds['exhaustion']:
            exhaustion_pain = (self.thresholds['exhaustion'] - energy) / self.thresholds['exhaustion']
            pain = max(pain, exhaustion_pain * 0.7)
        
        return min(1.0, pain)
    
    def _calculate_comfort_sensation(self, hunger: float, energy: float) -> float:
        """Calcula sensación de comodidad"""
        comfort = 1.0
        
        # Reducir comodidad por hambre
        if hunger > 30:
            hunger_discomfort = min(1.0, (hunger - 30) / 70)
            comfort -= hunger_discomfort * 0.6
        
        # Reducir comodidad por baja energía
        if energy < 70:
            fatigue_discomfort = (70 - energy) / 70
            comfort -= fatigue_discomfort * 0.4
        
        return max(0.0, comfort)
    
    def _detect_critical_states(self, hunger: float, energy: float) -> Dict:
        """Detecta estados críticos del agente"""
        critical = {
            'starvation_imminent': hunger > self.thresholds['starvation'],
            'energy_critical': energy < self.thresholds['critical_energy'],
            'exhausted': energy < self.thresholds['exhaustion'],
            'in_pain': False
        }
        
        # Dolor si hambre > umbral o energía muy baja
        critical['in_pain'] = (hunger > self.thresholds['hunger_pain'] or 
                              energy < self.thresholds['exhaustion'])
        
        return critical
    
    def _calculate_valence(self, sensations: Dict) -> float:
        """Calcula valencia (positivo/negativo) emocional"""
        # Valencia basada en comodidad y dolor
        valence = sensations['comfort'] - sensations['pain']
        
        # Ajustar por estados críticos
        if sensations['critical'].get('starvation_imminent', False):
            valence -= 0.3
        if sensations['critical'].get('energy_critical', False):
            valence -= 0.4
        
        return np.clip(valence, -1.0, 1.0)
    
    def _calculate_arousal(self, sensations: Dict) -> float:
        """Calcula arousal (activación) emocional"""
        arousal = 0.0
        
        # Estados críticos aumentan arousal
        if sensations['critical'].get('starvation_imminent', False):
            arousal += 0.6
        if sensations['critical'].get('energy_critical', False):
            arousal += 0.8
        if sensations['critical'].get('in_pain', False):
            arousal += 0.4
        
        # Hambre moderada también aumenta arousal
        if sensations['hunger'] > 0.3:
            arousal += sensations['hunger'] * 0.3
        
        return np.clip(arousal, 0.0, 1.0)
    
    def _update_history(self, current_sensations: Dict):
        """Actualiza el historial de sensaciones"""
        self.sensation_history.append(current_sensations)
        
        # Mantener tamaño limitado
        if len(self.sensation_history) > self.history_limit:
            self.sensation_history.pop(0)
    
    def _calculate_trends(self) -> Dict:
        """Calcula tendencias en las sensaciones"""
        if len(self.sensation_history) < 2:
            return {'hunger_trend': 0, 'fatigue_trend': 0, 'pain_trend': 0}
        
        # Usar últimos 10 puntos para calcular tendencia
        recent = self.sensation_history[-min(10, len(self.sensation_history)):]
        
        trends = {}
        
        # Calcular tendencia lineal simple
        for key in ['hunger', 'fatigue', 'pain']:
            values = [s[key] for s in recent]
            
            if len(values) > 1:
                # Regresión lineal simple
                x = np.arange(len(values))
                slope, _ = np.polyfit(x, values, 1)
                trends[f'{key}_trend'] = slope
            else:
                trends[f'{key}_trend'] = 0
        
        return trends
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas del sistema interoceptivo"""
        if not self.sensation_history:
            return {'history_size': 0, 'current_valence': 0, 'current_arousal': 0}
        
        current = self.sensation_history[-1] if self.sensation_history else {}
        
        return {
            'history_size': len(self.sensation_history),
            'current_valence': current.get('valence', 0),
            'current_arousal': current.get('arousal', 0),
            'current_pain': current.get('pain', 0),
            'current_comfort': current.get('comfort', 0),
            'critical_states': sum(1 for v in current.get('critical', {}).values() if v)
        }