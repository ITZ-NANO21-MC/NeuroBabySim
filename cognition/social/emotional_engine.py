# cognition/social/emotional_engine.py
"""Motor emocional avanzado: emociones discretas, expresión y contagio social."""

import numpy as np
from enum import Enum
from typing import Dict, Optional, Any
from dataclasses import dataclass


class EmotionType(Enum):
    """Tipos de emociones discretas."""
    JOY = "joy"
    FEAR = "fear"
    SADNESS = "sadness"
    ANGER = "anger"
    CURIOSITY = "curiosity"
    NEUTRAL = "neutral"


@dataclass
class EmotionalState:
    """Estado emocional actual del agente."""
    primary_emotion: EmotionType = EmotionType.NEUTRAL
    intensity: float = 0.0          # 0.0 a 1.0
    valence: float = 0.0            # -1.0 (negativo) a +1.0 (positivo)
    arousal: float = 0.0            # 0.0 (calma) a 1.0 (excitación)
    ticks_since_change: int = 0     # Ticks desde el último cambio emocional

    def to_dict(self) -> Dict[str, Any]:
        return {
            'primary_emotion': self.primary_emotion.value,
            'intensity': self.intensity,
            'valence': self.valence,
            'arousal': self.arousal,
            'ticks_since_change': self.ticks_since_change,
        }


# Perfil de cada emoción: (valence, arousal_base)
EMOTION_PROFILES: Dict[EmotionType, tuple] = {
    EmotionType.JOY:       (0.8, 0.6),
    EmotionType.FEAR:      (-0.8, 0.7),
    EmotionType.SADNESS:   (-0.7, 0.3),
    EmotionType.ANGER:     (-0.6, 0.8),
    EmotionType.CURIOSITY: (0.4, 0.5),
    EmotionType.NEUTRAL:   (0.0, 0.2),
}


class EmotionalStateMachine:
    """Máquina de estados emocionales discretos.

    Emociones: joy, fear, sadness, anger, curiosity.
    Cada emoción tiene valence y arousal que modulan:
    - exploration_rate
    - movement_speed
    - Q-values (sesgo en decisión)

    Las emociones decaen naturalmente hacia neutral en 50-100 ticks.
    """

    def __init__(self, decay_min: int = 50, decay_max: int = 100):
        self.state = EmotionalState()
        self.decay_min = decay_min
        self.decay_max = decay_max
        self.decay_ticks = np.random.randint(decay_min, decay_max + 1)

        # Historial emocional
        self.emotion_history: list = []
        self.max_history = 200

        # Umbrales de activación
        self.activation_threshold = 0.3

    def update(self, reward: float, context: Optional[Dict] = None) -> EmotionalState:
        """Actualiza el estado emocional basado en recompensa y contexto.

        Args:
            reward: Recompensa recibida (-1.0 a +1.0)
            context: Contexto adicional (nearby_danger, social_interaction, etc.)

        Returns:
            Nuevo estado emocional
        """
        context = context or {}

        # Determinar emoción basada en recompensa y contexto
        new_emotion, new_intensity = self._determine_emotion(reward, context)

        # Transición emocional
        if new_emotion != self.state.primary_emotion:
            self.state.primary_emotion = new_emotion
            self.state.intensity = new_intensity
            self.state.ticks_since_change = 0

            # Actualizar valence y arousal del perfil
            valence, arousal = EMOTION_PROFILES[new_emotion]
            self.state.valence = valence * new_intensity
            self.state.arousal = arousal * new_intensity

            # Registrar en historial
            self.emotion_history.append({
                'emotion': new_emotion.value,
                'intensity': new_intensity,
                'tick': len(self.emotion_history),
            })
            if len(self.emotion_history) > self.max_history:
                self.emotion_history = self.emotion_history[-self.max_history:]
        else:
            # Misma emoción: reforzar o mantener intensidad
            self.state.intensity = max(self.state.intensity, new_intensity)
            self.state.valence = EMOTION_PROFILES[new_emotion][0] * self.state.intensity
            self.state.arousal = EMOTION_PROFILES[new_emotion][1] * self.state.intensity
            self.state.ticks_since_change += 1

        # Decaimiento natural hacia neutral
        self._apply_decay()

        return self.state

    def _determine_emotion(self, reward: float, context: Dict) -> tuple:
        """Determina la emoción e intensidad basada en recompensa y contexto.

        Returns:
            (EmotionType, intensity)
        """
        # Contexto prioritario: peligro cercano
        if context.get('nearby_danger', False):
            intensity = min(1.0, context.get('danger_intensity', 0.5) * 1.5)
            if intensity > self.activation_threshold:
                return EmotionType.FEAR, intensity

        # Interacción social
        if context.get('social_interaction', False):
            social_role = context.get('social_role', 'unknown')
            social_reward = context.get('social_reward', 0.0)
            if social_reward > 0.3:
                return EmotionType.JOY, min(1.0, social_reward)
            elif social_reward < -0.3:
                return EmotionType.FEAR, min(1.0, abs(social_reward))

        # Basado en recompensa
        if reward > 0.5:
            return EmotionType.JOY, min(1.0, reward)
        elif reward < -0.5:
            # Dolor/frustración → enojo o tristeza
            if context.get('blocked', False):
                return EmotionType.ANGER, min(1.0, abs(reward))
            else:
                return EmotionType.SADNESS, min(1.0, abs(reward) * 0.7)
        elif reward > 0.1:
            return EmotionType.CURIOSITY, min(0.6, reward * 0.8)
        elif abs(reward) < 0.1:
            return EmotionType.NEUTRAL, 0.0

        return EmotionType.NEUTRAL, 0.0

    def _apply_decay(self):
        """Aplica decaimiento natural hacia estado neutral."""
        if self.state.primary_emotion == EmotionType.NEUTRAL:
            return

        self.state.ticks_since_change += 1

        # Decaimiento exponencial suave
        decay_rate = 1.0 / self.decay_ticks
        decay_factor = np.exp(-decay_rate * self.state.ticks_since_change)

        self.state.intensity *= decay_factor
        self.state.valence = EMOTION_PROFILES[self.state.primary_emotion][0] * self.state.intensity
        self.state.arousal = EMOTION_PROFILES[self.state.primary_emotion][1] * self.state.intensity

        # Si intensidad es muy baja, volver a neutral
        if self.state.intensity < 0.05:
            self.state.primary_emotion = EmotionType.NEUTRAL
            self.state.intensity = 0.0
            self.state.valence = 0.0
            self.state.arousal = 0.2  # Arousal baseline
            self.state.ticks_since_change = 0
            self.decay_ticks = np.random.randint(self.decay_min, self.decay_max + 1)

    def get_exploration_modifier(self) -> float:
        """Modifica la tasa de exploración basada en emoción actual.

        C3.6: El modificador nunca baja de 0.5 para evitar congelar completamente
        la exploración incluso con fear intenso.

        Returns:
            Multiplicador: fear → 0.5 (mínimo), curiosity → 1.3 (+30%), otros → 1.0
        """
        if self.state.primary_emotion == EmotionType.FEAR:
            return 0.5  # C3.6: AUMENTADO de 0.4 — fear reduce pero no congela
        elif self.state.primary_emotion == EmotionType.CURIOSITY:
            return 1.3  # Curiosity increases exploration by 30%
        elif self.state.primary_emotion == EmotionType.ANGER:
            return 0.8  # Anger slightly reduces exploration
        elif self.state.primary_emotion == EmotionType.JOY:
            return 1.1  # Joy slightly increases exploration
        return 1.0

    def get_movement_modifier(self) -> float:
        """Modifica velocidad de movimiento basada en arousal.

        Returns:
            Multiplicador de velocidad (0.5 a 1.5)
        """
        base = 1.0
        modifier = base + (self.state.arousal - 0.5) * 0.5
        return max(0.5, min(1.5, modifier))

    def get_q_value_bias(self, action: str) -> float:
        """Sesgo en Q-values basado en emoción.

        Returns:
            Bias a sumar al Q-value de la acción
        """
        if self.state.intensity < 0.1:
            return 0.0

        emotion = self.state.primary_emotion

        # Fear: evitar acciones de exploración
        if emotion == EmotionType.FEAR and action in ('explore', 'move_up', 'move_down', 'move_left', 'move_right'):
            return -self.state.intensity * 0.3

        # Curiosity: favorecer exploración
        if emotion == EmotionType.CURIOSITY and action == 'explore':
            return self.state.intensity * 0.2

        # Joy: favorecer acciones positivas
        if emotion == EmotionType.JOY and action in ('eat', 'drink', 'rest'):
            return self.state.intensity * 0.15

        # Anger: favorecer acciones impulsivas
        if emotion == EmotionType.ANGER and action in ('move_up', 'move_down', 'move_left', 'move_right'):
            return self.state.intensity * 0.1

        return 0.0

    def reset(self):
        """Resetea el estado emocional a neutral."""
        self.state = EmotionalState()
        self.decay_ticks = np.random.randint(self.decay_min, self.decay_max + 1)

    def apply_emotion_induction(self, emotion_effect: Dict):
        """Aplica emoción inducida externamente (por señales de comunicación).

        Args:
            emotion_effect: Dict con 'emotion' (str) e 'intensity' (float)
        """
        emotion_map = {
            'fear': EmotionType.FEAR,
            'curiosity': EmotionType.CURIOSITY,
            'joy': EmotionType.JOY,
            'sadness': EmotionType.SADNESS,
            'anger': EmotionType.ANGER,
        }

        emotion_type = emotion_map.get(emotion_effect['emotion'])
        if emotion_type and emotion_effect['intensity'] > 0.1:
            # Actualizar emoción solo si la intensidad inducida es significativa
            self.state.primary_emotion = emotion_type
            self.state.intensity = max(self.state.intensity, emotion_effect['intensity'])
            # Actualizar valence/arousal
            valence, arousal = EMOTION_PROFILES[emotion_type]
            self.state.valence = valence * self.state.intensity
            self.state.arousal = arousal * self.state.intensity
            self.state.ticks_since_change = 0

    def get_statistics(self) -> Dict[str, Any]:
        """Devuelve estadísticas del sistema emocional."""
        emotion_counts = {e.value: 0 for e in EmotionType}
        for entry in self.emotion_history:
            emotion_counts[entry['emotion']] = emotion_counts.get(entry['emotion'], 0) + 1

        return {
            'current_emotion': self.state.to_dict(),
            'emotion_distribution': emotion_counts,
            'total_emotion_changes': len(self.emotion_history),
            'avg_intensity': (
                np.mean([e['intensity'] for e in self.emotion_history])
                if self.emotion_history else 0.0
            ),
        }


class EmotionalExpressionSystem:
    """Sistema de expresión emocional: traduce emociones a representaciones visuales.

    Cada emoción primaria se mapea a un color y un indicador visual.
    """

    # Colores RGB para cada emoción
    EMOTION_COLORS = {
        EmotionType.JOY:       (255, 255, 0),    # Amarillo brillante
        EmotionType.FEAR:      (128, 0, 128),     # Púrpura oscuro
        EmotionType.SADNESS:   (0, 100, 255),     # Azul
        EmotionType.ANGER:     (255, 69, 0),      # Rojo-naranja
        EmotionType.CURIOSITY: (0, 255, 128),     # Verde menta
        EmotionType.NEUTRAL:   None,              # Sin cambio de color
    }

    # Iconos/etiquetas para cada emoción
    EMOTION_ICONS = {
        EmotionType.JOY:       "😊",
        EmotionType.FEAR:      "😨",
        EmotionType.SADNESS:   "😢",
        EmotionType.ANGER:     "😠",
        EmotionType.CURIOSITY: "🤔",
        EmotionType.NEUTRAL:   "",
    }

    def get_expression_color(self, emotional_state: EmotionalState) -> Optional[tuple]:
        """Obtiene el color asociado a la emoción actual.

        Returns:
            Tupla RGB o None si es neutral
        """
        if emotional_state.intensity < 0.1:
            return None

        base_color = self.EMOTION_COLORS.get(emotional_state.primary_emotion)
        if base_color is None:
            return None

        # Mezclar con color base según intensidad
        r, g, b = base_color
        intensity = emotional_state.intensity
        return (int(r * intensity), int(g * intensity), int(b * intensity))

    def get_expression_icon(self, emotional_state: EmotionalState) -> str:
        """Obtiene el icono/emoji asociado a la emoción actual."""
        if emotional_state.intensity < 0.1:
            return ""
        return self.EMOTION_ICONS.get(emotional_state.primary_emotion, "")

    def get_display_info(self, emotional_state: EmotionalState) -> Dict[str, Any]:
        """Información completa para renderizado en UI."""
        return {
            'emotion': emotional_state.primary_emotion.value,
            'intensity': emotional_state.intensity,
            'color': self.get_expression_color(emotional_state),
            'icon': self.get_expression_icon(emotional_state),
            'valence': emotional_state.valence,
            'arousal': emotional_state.arousal,
        }


class EmotionalContagion:
    """Contagio emocional entre agentes cercanos.

    Fórmula: contribution = valence × susceptibility × distance_factor × empathy

    Un agente con emoción intensa puede inducir esa emoción en agentes cercanos
    con intensidad reducida.
    """

    def __init__(self, max_distance: float = 150.0):
        self.max_distance = max_distance

        # Susceptibilidad por rol: qué tan propenso es cada rol a contagiarse
        self.susceptibility_by_role: Dict[str, float] = {
            'baby': 0.8,       # Bebé muy susceptible
            'caregiver': 0.4,  # Cuidador moderado
            'peer': 0.6,       # Peer susceptible
            'stranger': 0.2,   # Desconocido poco susceptible
        }

        # Empatía por rol: qué tan empático es cada rol (emite emoción)
        self.empathy_by_role: Dict[str, float] = {
            'baby': 0.5,
            'caregiver': 0.9,   # Cuidador muy empático
            'peer': 0.6,
            'stranger': 0.2,
        }

    def calculate_contagion(self, source_emotion: EmotionalState, source_role: str,
                            receiver_role: str, distance: float) -> Optional[Dict]:
        """Calcula el efecto de contagio emocional.

        Args:
            source_emotion: Estado emocional del agente fuente
            source_role: Rol del agente fuente
            receiver_role: Rol del agente receptor
            distance: Distancia entre agentes

        Returns:
            Dict con emoción contagiada o None si no hay efecto
        """
        if source_emotion.intensity < 0.1:
            return None

        if source_emotion.primary_emotion == EmotionType.NEUTRAL:
            return None

        if distance > self.max_distance:
            return None

        # Fórmula: contribution = valence × susceptibility × distance_factor × empathy
        valence = source_emotion.valence
        susceptibility = self.susceptibility_by_role.get(receiver_role, 0.5)
        empathy = self.empathy_by_role.get(source_role, 0.5)

        # Factor de distancia: decae linealmente
        distance_factor = 1.0 - (distance / self.max_distance)

        contribution = abs(valence) * susceptibility * distance_factor * empathy

        # Umbral mínimo para que haya contagio
        if contribution < 0.05:
            return None

        # Emoción contagiada con intensidad reducida
        contagion_intensity = min(1.0, contribution)

        return {
            'emotion': source_emotion.primary_emotion,
            'intensity': contagion_intensity,
            'valence': valence * contagion_intensity,
            'arousal': source_emotion.arousal * contagion_intensity,
            'contribution': contribution,
        }

    def apply_contagion(self, receiver_state_machine: EmotionalStateMachine,
                        source_emotion: EmotionalState, source_role: str,
                        receiver_role: str, distance: float) -> bool:
        """Aplica contagio emocional a un receptor.

        Args:
            receiver_state_machine: Máquina de estados del receptor
            source_emotion: Estado emocional de la fuente
            source_role: Rol de la fuente
            receiver_role: Rol del receptor
            distance: Distancia entre agentes

        Returns:
            True si se aplicó contagio, False en caso contrario
        """
        result = self.calculate_contagion(
            source_emotion, source_role,
            receiver_role,
            distance
        )

        if result is None:
            return False

        # Actualizar receptor con emoción contagiada (solo si es más intensa)
        current = receiver_state_machine.state
        if result['intensity'] > current.intensity * 0.5:
            receiver_state_machine.state.primary_emotion = result['emotion']
            receiver_state_machine.state.intensity = result['intensity']
            receiver_state_machine.state.valence = result['valence']
            receiver_state_machine.state.arousal = result['arousal']
            receiver_state_machine.state.ticks_since_change = 0
            return True

        return False

    def get_statistics(self) -> Dict[str, Any]:
        return {
            'max_distance': self.max_distance,
            'susceptibility_by_role': self.susceptibility_by_role,
            'empathy_by_role': self.empathy_by_role,
        }
