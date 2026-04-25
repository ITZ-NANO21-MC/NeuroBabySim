# cognition/social/communication.py
"""CommunicationSystem: Sistema de señales básicas (gestos + vocalizaciones).

Implementa 4 tipos de señales:
- food_here: Indica ubicación de comida (dirige atención)
- danger: Alerta de peligro (induce miedo)
- help: Solicitud de ayuda (atrae agentes cercanos)
- play: Invitación a jugar (induce curiosidad)

Cada señal tiene:
- Gesto: Animación visual (arco de color sobre el agente)
- Vocalización: Etiqueta de texto mostrada cerca del agente
- Significado semántico: Efecto en el receptor (atención, emoción)
"""

import numpy as np
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import time


class SignalType(Enum):
    """Tipos de señales de comunicación."""
    FOOD_HERE = "food_here"
    DANGER = "danger"
    HELP = "help"
    PLAY = "play"
    SPEECH = "speech"


# Configuración de cada tipo de señal
SIGNAL_CONFIGS = {
    SignalType.FOOD_HERE: {
        'gesture_color': (255, 200, 0),      # Amarillo dorado
        'gesture_radius': 40,                  # Radio del arco visual
        'vocalization': "¡Comida aquí!",       # Texto en español
        'vocalization_color': (255, 255, 150),
        'duration_ticks': 30,                  # Duración de la señal
        'emotion_induced': None,               # No induce emoción directa
        'attention_target': 'object',          # Dirige atención a objeto
        'target_object_type': 'apple',         # Tipo de objeto objetivo
    },
    SignalType.DANGER: {
        'gesture_color': (255, 50, 50),       # Rojo intenso
        'gesture_radius': 50,
        'vocalization': "¡Peligro!",
        'vocalization_color': (255, 100, 100),
        'duration_ticks': 40,
        'emotion_induced': 'fear',             # Induce miedo
        'emotion_intensity': 0.7,
        'attention_target': 'direction',       # Dirige atención a dirección
    },
    SignalType.HELP: {
        'gesture_color': (200, 200, 255),     # Azul claro
        'gesture_radius': 45,
        'vocalization': "¡Ayuda!",
        'vocalization_color': (150, 150, 255),
        'duration_ticks': 50,
        'emotion_induced': None,
        'attention_target': 'location',        # Dirige atención a ubicación
    },
    SignalType.PLAY: {
        'gesture_color': (100, 255, 150),     # Verde brillante
        'gesture_radius': 35,
        'vocalization': "¡Juguemos!",
        'vocalization_color': (150, 255, 200),
        'duration_ticks': 35,
        'emotion_induced': 'curiosity',        # Induce curiosidad
        'emotion_intensity': 0.5,
        'attention_target': 'agent',           # Dirige atención al agente emisor
    },
    SignalType.SPEECH: {
        'gesture_color': (200, 200, 255),
        'gesture_radius': 40,
        'vocalization': "",
        'vocalization_color': (255, 255, 255),
        'duration_ticks': 50,
        'emotion_induced': None,
        'attention_target': 'agent',
    }
}


@dataclass
class CommunicationSignal:
    """Representa una señal de comunicación emitida por un agente.

    Attributes:
        signal_type: Tipo de señal (food_here, danger, help, play)
        sender_id: ID/nombre del agente emisor
        sender_role: Rol del agente emisor
        position: Posición (x, y) donde se emitió la señal
        target_position: Posición objetivo (opcional, para food_here/danger)
        tick_emitted: Tick en que se emitió la señal
        duration: Duración en ticks de la señal
        text: Texto de la señal
        received_by: Lista de agentes que han recibido esta señal
    """
    signal_type: SignalType
    sender_id: str
    sender_role: str
    position: Tuple[float, float]
    target_position: Optional[Tuple[float, float]] = None
    tick_emitted: int = 0
    duration: int = 30
    text: str = ""
    received_by: List[str] = field(default_factory=list)

    def is_active(self, current_tick: int) -> bool:
        """Verifica si la señal está activa en el tick actual."""
        return (current_tick - self.tick_emitted) < self.duration

    def get_config(self) -> Dict[str, Any]:
        """Obtiene la configuración de esta señal."""
        return SIGNAL_CONFIGS[self.signal_type]

    def to_dict(self) -> Dict[str, Any]:
        """Convierte a diccionario para logging/serialización."""
        return {
            'signal_type': self.signal_type.value,
            'sender_id': self.sender_id,
            'sender_role': self.sender_role,
            'position': self.position,
            'target_position': self.target_position,
            'tick_emitted': self.tick_emitted,
            'duration': self.duration,
            'text': self.text,
            'received_by': self.received_by.copy(),
        }


class SignalEmitter:
    """Sistema de emisión de señales por un agente.

    Decide cuándo y qué señal emitir basado en el contexto.
    """

    def __init__(self, agent, signal_radius: float = 200.0):
        """
        Args:
            agent: Agente emisor (referencia)
            signal_radius: Radio máximo de alcance de la señal
        """
        self.agent = agent
        self.signal_radius = signal_radius
        self.emission_cooldowns: Dict[SignalType, int] = {
            st: 0 for st in SignalType
        }
        self.cooldown_ticks = {
            SignalType.FOOD_HERE: 50,
            SignalType.DANGER: 20,
            SignalType.HELP: 100,
            SignalType.PLAY: 60,
            SignalType.SPEECH: 10,
        }

    def emit_signal(self, signal_type: SignalType,
                    target_position: Optional[Tuple[float, float]] = None,
                    current_tick: int = 0, duration: int = 20, text: str = "") -> Optional[CommunicationSignal]:
        """Emite una señal si no está en cooldown.

        Args:
            signal_type: Tipo de señal a emitir
            target_position: Posición objetivo (para food_here/danger)
            current_tick: Tick actual de la simulación

        Returns:
            CommunicationSignal emitida o None si está en cooldown
        """
        # Verificar cooldown
        if self.emission_cooldowns[signal_type] > 0:
            return None

        # Crear señal
        agent_pos = (self.agent.x, self.agent.y)
        config = SIGNAL_CONFIGS[signal_type]

        signal = CommunicationSignal(
            signal_type=signal_type,
            sender_id=self.agent.name,
            sender_role=getattr(self.agent, 'role', 'unknown'),
            position=agent_pos,
            target_position=target_position,
            tick_emitted=current_tick,
            duration=config.get('duration_ticks', duration),
            text=text
        )

        # Aplicar cooldown
        self.emission_cooldowns[signal_type] = self.cooldown_ticks[signal_type]

        return signal

    def should_emit_danger(self, danger_position: Tuple[float, float],
                           current_tick: int) -> Optional[CommunicationSignal]:
        """Emite señal de peligro si hay fuego/obstáculo cercano.

        Args:
            danger_position: Posición del peligro
            current_tick: Tick actual

        Returns:
            Señal emitida o None
        """
        dist = np.sqrt(
            (danger_position[0] - self.agent.x) ** 2 +
            (danger_position[1] - self.agent.y) ** 2
        )

        # Emitir si el peligro está cerca (pero el agente está a salvo)
        if 50 < dist < 150:
            return self.emit_signal(SignalType.DANGER, danger_position, current_tick)

        return None

    def should_emit_food(self, food_position: Tuple[float, float],
                         current_tick: int) -> Optional[CommunicationSignal]:
        """Emite señal de comida si el agente encontró comida y otros tienen hambre."""
        dist = np.sqrt(
            (food_position[0] - self.agent.x) ** 2 +
            (food_position[1] - self.agent.y) ** 2
        )

        # Emitir si encontró comida recientemente
        if dist < 30 and self.agent.hunger > 20:
            return self.emit_signal(SignalType.FOOD_HERE, food_position, current_tick)

        return None

    def should_emit_play(self, nearby_agents: List,
                         current_tick: int) -> Optional[CommunicationSignal]:
        """Emite señal de juego si el agente está en buen estado y hay peers cerca."""
        if (self.agent.energy > 60 and self.agent.hunger < 30
                and len(nearby_agents) > 0):
            return self.emit_signal(SignalType.PLAY, current_tick=current_tick)

        return None

    def update_cooldowns(self):
        """Decrementa los cooldowns de todas las señales."""
        for signal_type in self.emission_cooldowns:
            if self.emission_cooldowns[signal_type] > 0:
                self.emission_cooldowns[signal_type] -= 1


class SignalReceiver:
    """Sistema de recepción e interpretación de señales.

    Procesa señales entrantes y genera efectos en el agente:
    - Modulación de atención hacia objetos/direcciones
    - Inducción de emociones (danger→miedo, play→curiosidad)
    - Influencia en la toma de decisiones (Q-learning bias)
    """

    def __init__(self, agent, reception_radius: float = 200.0):
        """
        Args:
            agent: Agente receptor (referencia)
            reception_radius: Radio máximo para recibir señales
        """
        self.agent = agent
        self.reception_radius = reception_radius
        self.recent_signals: List[CommunicationSignal] = []
        self.max_recent_signals = 50

        # Sensibilidad por tipo de señal (afecta probabilidad de atención)
        self.signal_sensitivity: Dict[SignalType, float] = {
            SignalType.FOOD_HERE: 0.7,
            SignalType.DANGER: 0.95,    # Muy sensible a peligro
            SignalType.HELP: 0.5,
            SignalType.PLAY: 0.6,
        }

        # Efectos de atención activos
        self.active_attention_effects: List[Dict] = []

    def receive_signal(self, signal: CommunicationSignal,
                       current_tick: int) -> Optional[Dict]:
        """Procesa una señal recibida y genera efectos.

        Args:
            signal: Señal recibida
            current_tick: Tick actual

        Returns:
            Dict con efectos generados o None si fue ignorada
        """
        # Verificar distancia
        dist = np.sqrt(
            (signal.position[0] - self.agent.x) ** 2 +
            (signal.position[1] - self.agent.y) ** 2
        )

        if dist > self.reception_radius:
            return None

        # Verificar sensibilidad (probabilidad de prestar atención)
        sensitivity = self.signal_sensitivity[signal.signal_type]
        if np.random.random() > sensitivity:
            return None

        # Marcar como recibida
        signal.received_by.append(self.agent.name)

        # Generar efectos
        effects = self._generate_effects(signal, dist)

        # Almacenar en historial
        self.recent_signals.append(signal)
        if len(self.recent_signals) > self.max_recent_signals:
            self.recent_signals = self.recent_signals[-self.max_recent_signals:]

        return effects

    def _generate_effects(self, signal: CommunicationSignal,
                          distance: float) -> Dict[str, Any]:
        """Genera efectos de la señal en el agente.

        Returns:
            Dict con:
            - attention_target: Tipo y posición de atención
            - emotion_induced: Emoción inducida (si aplica)
            - q_bias: Bias para Q-learning
            - attention_strength: Intensidad del efecto (0-1)
        """
        config = signal.get_config()
        distance_factor = 1.0 - (distance / self.reception_radius)
        attention_strength = distance_factor * 0.8  # Máx 80% de atención

        effects = {
            'signal_type': signal.signal_type.value,
            'sender_id': signal.sender_id,
            'attention_strength': attention_strength,
            'emotion_induced': None,
            'q_bias': {},
            'text': signal.text,
        }

        # Efecto de atención según tipo
        target_type = config['attention_target']
        if target_type == 'object':
            effects['attention_target'] = {
                'type': 'object',
                'object_type': config.get('target_object_type', 'apple'),
                'position': signal.target_position,
            }
            # Bias hacia acción de comer
            effects['q_bias'] = {'eat': attention_strength * 0.3}

        elif target_type == 'direction':
            # Peligro: dirigir atención away de la dirección
            if signal.target_position:
                dx = self.agent.x - signal.target_position[0]
                dy = self.agent.y - signal.target_position[1]
                effects['attention_target'] = {
                    'type': 'direction',
                    'vector': (dx, dy),
                }
                # Bias hacia navegación de peligro
                effects['q_bias'] = {'navigate_away_danger': attention_strength * 0.5}

        elif target_type == 'location':
            # Ayuda: ir hacia la ubicación del emisor
            effects['attention_target'] = {
                'type': 'location',
                'position': signal.position,
            }
            # Bias hacia acercamiento
            effects['q_bias'] = {'approach_caregiver': attention_strength * 0.2}

        elif target_type == 'agent':
            # Jugar: prestar atención al emisor
            effects['attention_target'] = {
                'type': 'agent',
                'agent_id': signal.sender_id,
                'position': signal.position,
            }
            # Bias hacia exploración/juego
            effects['q_bias'] = {'explore': attention_strength * 0.25}

        # Efecto emocional
        induced_emotion = config.get('emotion_induced')
        if induced_emotion:
            intensity = config.get('emotion_intensity', 0.5) * attention_strength
            effects['emotion_induced'] = {
                'emotion': induced_emotion,
                'intensity': intensity,
            }

        return effects

    def apply_emotion_induction(self, emotional_machine, emotion_effect: Dict):
        """Aplica emoción inducida por señal al motor emocional.

        Args:
            emotional_machine: EmotionalStateMachine del agente
            emotion_effect: Dict con 'emotion' y 'intensity'
        """
        from cognition.social.emotional_engine import EmotionType

        emotion_map = {
            'fear': EmotionType.FEAR,
            'curiosity': EmotionType.CURIOSITY,
            'joy': EmotionType.JOY,
            'sadness': EmotionType.SADNESS,
            'anger': EmotionType.ANGER,
        }

        emotion_type = emotion_map.get(emotion_effect['emotion'])
        if emotion_type:
            # Actualizar emoción solo si la intensidad inducida es significativa
            if emotion_effect['intensity'] > 0.1:
                emotional_machine.state.primary_emotion = emotion_type
                emotional_machine.state.intensity = max(
                    emotional_machine.state.intensity,
                    emotion_effect['intensity']
                )
                # Actualizar valence/arousal
                from cognition.social.emotional_engine import EMOTION_PROFILES
                valence, arousal = EMOTION_PROFILES[emotion_type]
                emotional_machine.state.valence = valence * emotional_machine.state.intensity
                emotional_machine.state.arousal = arousal * emotional_machine.state.intensity

    def get_attention_bias_for_action(self, action: str) -> float:
        """Obtiene bias de atención para una acción específica basado en señales recientes.

        Args:
            action: Acción a evaluar

        Returns:
            Bias a sumar a la decisión (positivo = favorecer)
        """
        total_bias = 0.0

        for effect in self.active_attention_effects:
            q_bias = effect.get('q_bias', {})
            if action in q_bias:
                total_bias += q_bias[action]

        return total_bias

    def update(self, current_tick: int):
        """Actualiza efectos de atención (expira señales viejas)."""
        # Limpiar efectos expirados
        self.active_attention_effects = [
            eff for eff in self.active_attention_effects
            if (current_tick - eff.get('tick_applied', 0)) < eff.get('duration', 30)
        ]

    def add_attention_effect(self, effect: Dict, current_tick: int):
        """Agrega un efecto de atención activo.

        Args:
            effect: Dict con efectos de la señal
            current_tick: Tick actual
        """
        effect['tick_applied'] = current_tick
        effect['duration'] = 30  # Ticks que dura el efecto
        self.active_attention_effects.append(effect)

    def get_recent_signals(self, count: int = 10) -> List[Dict]:
        """Obtiene las señales recientes."""
        return [s.to_dict() for s in self.recent_signals[-count:]]

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas del sistema de recepción."""
        signal_counts = {st.value: 0 for st in SignalType}
        for signal in self.recent_signals:
            signal_counts[signal.signal_type.value] += 1

        return {
            'reception_radius': self.reception_radius,
            'recent_signals_count': len(self.recent_signals),
            'signal_distribution': signal_counts,
            'active_attention_effects': len(self.active_attention_effects),
            'signal_sensitivity': {st.value: v for st, v in self.signal_sensitivity.items()},
        }


class CommunicationSystem:
    """Sistema completo de comunicación: emite y recibe señales.

    Coordina SignalEmitter y SignalReceiver para un agente.
    """

    def __init__(self, agent, signal_radius: float = 200.0):
        self.agent = agent
        self.signal_radius = signal_radius
        self.emitter = SignalEmitter(agent, signal_radius)
        self.receiver = SignalReceiver(agent, signal_radius)

        # Buffer global de señales activas (compartido entre agentes)
        # Se actualiza desde el bucle principal de simulación
        self.active_signals: List[CommunicationSignal] = []

    def emit(self, signal_type: SignalType,
             target_position: Optional[Tuple[float, float]] = None,
             current_tick: int = 0, text: str = "") -> Optional[CommunicationSignal]:
        """Emite una señal y la agrega al buffer global."""
        signal = self.emitter.emit_signal(signal_type, target_position, current_tick, text=text)
        if signal:
            self.active_signals.append(signal)
        return signal

    def receive_signals(self, all_active_signals: List[CommunicationSignal],
                        current_tick: int) -> List[Dict]:
        """Procesa todas las señales activas del buffer global.

        Args:
            all_active_signals: Lista de señales activas en el mundo
            current_tick: Tick actual

        Returns:
            Lista de efectos generados por señales recibidas
        """
        effects = []

        for signal in all_active_signals:
            # Ignorar señales propias
            if signal.sender_id == self.agent.name:
                continue

            # Ignorar señales expiradas
            if not signal.is_active(current_tick):
                continue

            # Intentar recibir señal
            effect = self.receiver.receive_signal(signal, current_tick)
            if effect:
                effects.append(effect)

        return effects

    def update(self, current_tick: int):
        """Actualiza sistemas de comunicación (cooldowns, efectos expirados)."""
        self.emitter.update_cooldowns()
        self.receiver.update(current_tick)

        # Limpiar señales globales expiradas
        self.active_signals = [
            s for s in self.active_signals
            if s.is_active(current_tick)
        ]

    def get_statistics(self) -> Dict[str, Any]:
        """Estadísticas completas del sistema de comunicación."""
        return {
            'emitter': {
                'signal_radius': self.signal_radius,
                'cooldowns': {st.value: cd for st, cd in self.emitter.emission_cooldowns.items()},
            },
            'receiver': self.receiver.get_statistics(),
            'active_signals_count': len(self.active_signals),
        }
