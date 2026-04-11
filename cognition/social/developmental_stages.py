# cognition/social/developmental_stages.py
"""DevelopmentalStageTracker: Rastrea etapas de desarrollo cognitivo del agente bebe.

Implementa 3 etapas de desarrollo basadas en la teoria de Piaget:
- Reflex (0): Acciones innatas unicamente (llorar, mover aleatorio). Sin memoria episodica/semantica.
- Sensorimotor (1): Memoria episodica habilitada. Q-learning basico. Sin imitacion.
- Preoperacional (2): Imitacion habilitada. Conceptos abstractos. Senales sociales.

Las transiciones se basan en hitos cuantificables:
- Stage 0->1: Comer 10 manzanas
- Stage 1->2: Imitar 5 acciones diferentes exitosamente
"""

import time
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field


class DevelopmentalStage(Enum):
    """Etapas de desarrollo cognitivo."""
    REFLEX = 0            # Solo acciones innatas
    SENSORIMOTOR = 1      # Memoria episodica + Q-learning basico
    PREOPERATIONAL = 2    # Imitacion + conceptos abstractos + social


@dataclass
class StageConfig:
    """Configuracion de una etapa de desarrollo."""
    name: str
    description: str
    stage: DevelopmentalStage

    # Capacidades habilitadas
    episodic_memory_enabled: bool = False
    semantic_memory_enabled: bool = False
    q_learning_enabled: bool = False
    imitation_enabled: bool = False
    social_signals_enabled: bool = False
    curiosity_enabled: bool = False

    # Acciones disponibles (si vacio, todas las que permita el sistema base)
    allowed_actions: Optional[set] = None

    # Acciones innatas (siempre disponibles en etapa reflex)
    innate_actions: set = field(default_factory=lambda: {'cry', 'move_up', 'move_down', 'move_left', 'move_right', 'explore'})


# Configuracion de cada etapa
STAGE_CONFIGS: Dict[DevelopmentalStage, StageConfig] = {
    DevelopmentalStage.REFLEX: StageConfig(
        name="Reflex",
        description="Solo acciones innatas: llorar, mover aleatorio. Come si hay comida cerca.",
        stage=DevelopmentalStage.REFLEX,
        episodic_memory_enabled=False,
        semantic_memory_enabled=False,
        q_learning_enabled=False,
        imitation_enabled=False,
        social_signals_enabled=False,
        curiosity_enabled=False,
        allowed_actions={'cry', 'move_up', 'move_down', 'move_left', 'move_right', 'explore', 'eat'},
    ),
    DevelopmentalStage.SENSORIMOTOR: StageConfig(
        name="Sensorimotor",
        description="Memoria episodica + Q-learning basico. Observacion social pasiva.",
        stage=DevelopmentalStage.SENSORIMOTOR,
        episodic_memory_enabled=True,
        semantic_memory_enabled=False,
        q_learning_enabled=True,
        imitation_enabled=False,
        social_signals_enabled=True,  # Puede observar para registrar imitaciones pasivas
        curiosity_enabled=True,
        allowed_actions=None,  # Todas las acciones disponibles
    ),
    DevelopmentalStage.PREOPERATIONAL: StageConfig(
        name="Preoperational",
        description="Imitacion + conceptos abstractos + senales sociales",
        stage=DevelopmentalStage.PREOPERATIONAL,
        episodic_memory_enabled=True,
        semantic_memory_enabled=True,
        q_learning_enabled=True,
        imitation_enabled=True,
        social_signals_enabled=True,
        curiosity_enabled=True,
        allowed_actions=None,  # Todas las acciones disponibles
    ),
}


@dataclass
class StageTransition:
    """Registro de una transicion de etapa."""
    from_stage: DevelopmentalStage
    to_stage: DevelopmentalStage
    tick: int
    timestamp: float
    milestone_name: str
    milestone_progress: float  # 0.0 a 1.0


class DevelopmentalStageTracker:
    """Rastrea el desarrollo cognitivo del agente bebe.

    Monitorea hitos de aprendizaje y gestiona las transiciones entre
    etapas de desarrollo, habilitando/deshabilitando capacidades segun la etapa.
    """

    def __init__(self):
        self.current_stage = DevelopmentalStage.REFLEX
        self.stage_config = STAGE_CONFIGS[self.current_stage]

        # Hito para Stage 0->1: comer manzanas
        self.apples_eaten = 0
        self.apples_to_sensorimotor = 10

        # Hito para Stage 1->2: imitar acciones diferentes
        self.imitated_actions: set = set()
        self.imitations_to_preoperational = 5

        # Historial de transiciones
        self.transitions: List[StageTransition] = []

        # Log de eventos de desarrollo
        self.development_log: List[Dict] = []
        self.max_log_entries = 500

        # Milestone tracking general
        self.total_imitations = 0
        self.total_eat_actions = 0

    # ------------------------------------------------------------------
    # Milestone tracking
    # ------------------------------------------------------------------

    def record_eat_success(self):
        """Registra una accion de comer exitosa."""
        self.apples_eaten += 1
        self.total_eat_actions += 1
        self._log_event('eat_success', {'apples_eaten': self.apples_eaten})

    def record_imitation(self, action: str):
        """Registra una imitacion exitosa de una accion.

        Args:
            action: Nombre de la accion imitada.
        """
        self.imitated_actions.add(action)
        self.total_imitations += 1
        self._log_event('imitation', {
            'action': action,
            'unique_imitated_actions': len(self.imitated_actions),
        })

    def check_milestones(self, current_tick: int) -> Optional[StageTransition]:
        """Verifica si se alcanzo algun hito para transicionar de etapa.

        Args:
            current_tick: Tick actual de la simulacion.

        Returns:
            StageTransition si hubo transicion, None si no.
        """
        transition = None

        if self.current_stage == DevelopmentalStage.REFLEX:
            if self.apples_eaten >= self.apples_to_sensorimotor:
                transition = self._transition_to(
                    DevelopmentalStage.SENSORIMOTOR, current_tick,
                    'apples_eaten', self.apples_eaten / self.apples_to_sensorimotor
                )

        elif self.current_stage == DevelopmentalStage.SENSORIMOTOR:
            if len(self.imitated_actions) >= self.imitations_to_preoperational:
                transition = self._transition_to(
                    DevelopmentalStage.PREOPERATIONAL, current_tick,
                    'imitated_actions', len(self.imitated_actions) / self.imitations_to_preoperational
                )

        return transition

    def _transition_to(self, new_stage: DevelopmentalStage, tick: int,
                       milestone_name: str, progress: float) -> StageTransition:
        """Ejecuta la transicion a una nueva etapa.

        Args:
            new_stage: La nueva etapa de desarrollo.
            tick: Tick actual.
            milestone_name: Nombre del hito alcanzado.
            progress: Progreso del hito (>= 1.0).

        Returns:
            StageTransition con los detalles de la transicion.
        """
        old_stage = self.current_stage
        self.current_stage = new_stage
        self.stage_config = STAGE_CONFIGS[new_stage]

        transition = StageTransition(
            from_stage=old_stage,
            to_stage=new_stage,
            tick=tick,
            timestamp=time.time(),
            milestone_name=milestone_name,
            milestone_progress=min(progress, 1.0),
        )
        self.transitions.append(transition)

        self._log_event('stage_transition', {
            'from': old_stage.name,
            'to': new_stage.name,
            'milestone': milestone_name,
            'tick': tick,
        })

        print(f"[Development] Stage transition: {old_stage.name} -> {new_stage.name} "
              f"(tick {tick}, milestone: {milestone_name})")

        return transition

    # ------------------------------------------------------------------
    # Capability checks
    # ------------------------------------------------------------------

    def is_capability_enabled(self, capability: str) -> bool:
        """Verifica si una capacidad esta habilitada en la etapa actual.

        Args:
            capability: 'episodic_memory', 'semantic_memory', 'q_learning',
                        'imitation', 'social_signals', 'curiosity'

        Returns:
            True si la capacidad esta habilitada.
        """
        capability_map = {
            'episodic_memory': self.stage_config.episodic_memory_enabled,
            'semantic_memory': self.stage_config.semantic_memory_enabled,
            'q_learning': self.stage_config.q_learning_enabled,
            'imitation': self.stage_config.imitation_enabled,
            'social_signals': self.stage_config.social_signals_enabled,
            'curiosity': self.stage_config.curiosity_enabled,
        }
        return capability_map.get(capability, False)

    def is_action_allowed(self, action: str) -> bool:
        """Verifica si una accion esta permitida en la etapa actual.

        En etapa Reflex, solo las acciones innatas estan disponibles.
        En etapas avanzadas, todas las acciones estan disponibles.

        Args:
            action: Nombre de la accion.

        Returns:
            True si la accion esta permitida.
        """
        if self.stage_config.allowed_actions is None:
            return True  # Todas las acciones permitidas
        return action in self.stage_config.allowed_actions

    def get_allowed_actions(self) -> set:
        """Devuelve el conjunto de acciones permitidas en la etapa actual."""
        if self.stage_config.allowed_actions is None:
            return set()  # Sin restricciones
        return set(self.stage_config.allowed_actions)

    # ------------------------------------------------------------------
    # Milestone progress
    # ------------------------------------------------------------------

    def get_milestone_progress(self) -> Dict[str, Any]:
        """Devuelve el progreso actual hacia el siguiente hito.

        Returns:
            Dict con 'current_milestone', 'progress' (0-1), 'description'.
        """
        if self.current_stage == DevelopmentalStage.REFLEX:
            progress = min(self.apples_eaten / self.apples_to_sensorimotor, 1.0)
            return {
                'current_stage': self.current_stage.name,
                'next_stage': 'Sensorimotor',
                'milestone': f'Eat {self.apples_to_sensorimotor} apples',
                'progress': progress,
                'current_value': self.apples_eaten,
                'target_value': self.apples_to_sensorimotor,
            }
        elif self.current_stage == DevelopmentalStage.SENSORIMOTOR:
            progress = min(len(self.imitated_actions) / self.imitations_to_preoperational, 1.0)
            return {
                'current_stage': self.current_stage.name,
                'next_stage': 'Preoperational',
                'milestone': f'Imitate {self.imitations_to_preoperational} different actions',
                'progress': progress,
                'current_value': len(self.imitated_actions),
                'target_value': self.imitations_to_preoperational,
                'imitated_actions': list(self.imitated_actions),
            }
        else:
            return {
                'current_stage': self.current_stage.name,
                'next_stage': None,
                'milestone': 'Maximum stage reached',
                'progress': 1.0,
            }

    # ------------------------------------------------------------------
    # Statistics & logging
    # ------------------------------------------------------------------

    def _log_event(self, event_type: str, details: Dict):
        """Registra un evento de desarrollo."""
        entry = {
            'type': event_type,
            'stage': self.current_stage.name,
            'tick_details': details,
            'timestamp': time.time(),
        }
        self.development_log.append(entry)
        if len(self.development_log) > self.max_log_entries:
            self.development_log = self.development_log[-self.max_log_entries:]

    def get_statistics(self) -> Dict[str, Any]:
        """Devuelve estadisticas del desarrollo.

        Returns:
            Dict con estadisticas completas de la etapa de desarrollo.
        """
        stats = {
            'current_stage': self.current_stage.name,
            'stage_description': self.stage_config.description,
            'stage_value': self.current_stage.value,
            'total_transitions': len(self.transitions),
            'apples_eaten': self.apples_eaten,
            'total_eat_actions': self.total_eat_actions,
            'total_imitations': self.total_imitations,
            'unique_imitated_actions': len(self.imitated_actions),
            'imitated_actions': list(self.imitated_actions),
            'milestone_progress': self.get_milestone_progress(),
        }

        if self.transitions:
            last = self.transitions[-1]
            stats['last_transition'] = {
                'from': last.from_stage.name,
                'to': last.to_stage.name,
                'tick': last.tick,
                'milestone': last.milestone_name,
            }

        # Capabilities enabled
        stats['capabilities'] = {
            'episodic_memory': self.stage_config.episodic_memory_enabled,
            'semantic_memory': self.stage_config.semantic_memory_enabled,
            'q_learning': self.stage_config.q_learning_enabled,
            'imitation': self.stage_config.imitation_enabled,
            'social_signals': self.stage_config.social_signals_enabled,
            'curiosity': self.stage_config.curiosity_enabled,
        }

        return stats

    def get_stage_display_lines(self) -> List[str]:
        """Devuelve lineas de texto para mostrar en el panel de desarrollo.

        Returns:
            Lista de strings para renderizar en la UI.
        """
        milestone = self.get_milestone_progress()
        lines = [
            f"Stage: {milestone['current_stage']}",
            f"Description: {self.stage_config.description}",
        ]

        if milestone['next_stage']:
            bar_len = 20
            filled = int(bar_len * milestone['progress'])
            bar = "█" * filled + "░" * (bar_len - filled)
            lines.append(f"Next: {milestone['next_stage']}")
            lines.append(f"Milestone: [{bar}] {milestone['progress']*100:.0f}%")
            lines.append(f"  {milestone['current_value']}/{milestone['target_value']}")
        else:
            lines.append("Stage: MAX LEVEL REACHED")

        if self.transitions:
            lines.append(f"Transitions: {len(self.transitions)}")

        return lines

    def reset(self):
        """Reinicia el tracker a su estado inicial."""
        self.current_stage = DevelopmentalStage.REFLEX
        self.stage_config = STAGE_CONFIGS[self.current_stage]
        self.apples_eaten = 0
        self.imitated_actions = set()
        self.transitions = []
        self.development_log = []
        self.total_imitations = 0
        self.total_eat_actions = 0
