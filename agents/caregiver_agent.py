# agents/caregiver_agent.py
"""CaregiverAgent: Agente experto que ensena y protege al bebe."""

import os
import random
import numpy as np
from typing import Dict, List, Tuple, Optional

from core.config import Config
from core.constants import ObjectType, SocialEventType
from agents.base_agent import BaseAgent
from agents.role_profiles import RoleProfile
from cognition.social.emotional_engine import EmotionalStateMachine, EmotionalExpressionSystem
from cognition.social.communication import CommunicationSystem, SignalType
from cognition.language import Vocabulary, GrammarEngine, ProductionSystem
from cognition.language.gemini_connector import GeminiCaregiverConnector


class TeachingBehavior:
    """Comportamiento de ensenanza: decide cuando y como demostrar acciones."""

    def __init__(self, caregiver):
        self.caregiver = caregiver
        self.teaching_active = False
        self.current_demonstration = None
        self.demonstration_steps = []
        self.demonstration_step_idx = 0

        # Tipos de demostraciones disponibles
        self.demonstrations = {
            'eat': {
                'actions': ['navigate_to_food', 'eat'],
                'trigger': 'baby_hunger',
            },
            'rest': {
                'actions': ['navigate_to_bed', 'rest'],
                'trigger': 'baby_fatigue',
            },
            'drink': {
                'actions': ['navigate_to_water', 'drink'],
                'trigger': 'baby_thirst',
            },
            'avoid_fire': {
                'actions': ['navigate_away_danger'],
                'trigger': 'baby_near_fire',
            },
        }

    def should_teach(self, baby_agent) -> Optional[str]:
        """Determina si debe ensenar algo al bebe.

        Returns:
            Tipo de demostracion ('eat', 'drink', 'rest', 'avoid_fire') o None
        """
        # Verificar cooldown
        if self.caregiver.demonstration_cooldown > 0:
            return None

        # Priorizar por necesidades del bebe
        if baby_agent.hunger > 30:
            return 'eat'
        elif baby_agent.energy < 40:
            return 'rest'
        elif baby_agent.hunger < 20 and baby_agent.energy > 70:
            # Bebe en buen estado: ensenar a beber (hidratacion preventiva)
            return 'drink'

        return None

    def start_demonstration(self, demo_type: str, baby_agent):
        """Inicia una demostracion para el bebe."""
        self.teaching_active = True
        self.current_demonstration = demo_type
        self.demonstration_step_idx = 0

        config = self.demonstrations[demo_type]
        self.demonstration_steps = config['actions'].copy()

        self.caregiver.teaching_mode = True
        self.caregiver.target_baby = baby_agent

    def get_next_action(self, world_objects=None) -> Optional[str]:
        """Obtiene la siguiente accion de la demostracion."""
        if not self.teaching_active:
            return None

        if self.demonstration_step_idx >= len(self.demonstration_steps):
            self.finish_demonstration()
            return None

        action = self.demonstration_steps[self.demonstration_step_idx]
        return action

    def step_completed(self):
        """Marca un paso de la demostracion como completado."""
        self.demonstration_step_idx += 1

    def finish_demonstration(self):
        """Finaliza la demostracion actual."""
        self.teaching_active = False
        self.current_demonstration = None
        self.demonstration_steps = []
        self.demonstration_step_idx = 0

        self.caregiver.teaching_mode = False
        self.caregiver.target_baby = None
        self.caregiver.demonstration_cooldown = 30  # Reducido de 60 a 30 para teaching mas frecuente


class CaregiverAgent(BaseAgent):
    """Agente cuidador: se mueve hacia el bebe cuando esta en necesidad,
    realiza acciones demostrativas cerca de objetos utiles."""

    def __init__(self, x: int, y: int, name: str = "Caregiver-1"):
        super().__init__(x, y, name)
        self.role = "caregiver"
        self.profile = RoleProfile.caregiver()
        self._last_action_msg = ""

        # Estado del cuidador
        self.teaching_mode = False
        self.target_baby = None
        self.demonstration_cooldown = 0
        
        # Modo Wizard of Oz (Fase 5)
        self.wizard_mode = False
        self.wizard_command = None

        # Sistema de ensenanza
        self.teaching_behavior = TeachingBehavior(self)

        # Sistema emocional
        self.emotional_machine = EmotionalStateMachine()
        self.emotional_expression = EmotionalExpressionSystem()

        # Sprint 5: Sistema de comunicación
        self.communication_system = CommunicationSystem(self, signal_radius=200.0)

        # Sprint 9: Language systems (Caregiver has full vocabulary)
        self.vocabulary = Vocabulary.create_full_vocabulary()
        self.grammar_engine = GrammarEngine(self.vocabulary)
        self.production_system = ProductionSystem(self.grammar_engine)
        
        # Conector a Gemini API para lenguaje natural
        self.gemini_connector = GeminiCaregiverConnector(
            api_key=os.environ.get("GEMINI_API_KEY", "")
        )

    def set_wizard_command(self, command: str):
        """Recibe un comando desde el teclado (Modo Wizard of Oz)"""
        self.wizard_mode = True
        self.wizard_command = command

    def perceive(self, world_objects: List, other_agents: List) -> Dict:
        """Percepcion simplificada del mundo y agentes cercanos."""
        nearby_objects = []
        for obj in world_objects:
            # Handle both dict and GameObject formats
            if isinstance(obj, dict):
                ox, oy = obj['position']
                obj_type = obj['type'].value if hasattr(obj['type'], 'value') else obj['type']
                props = obj['properties']
            else:
                ox, oy = obj.x, obj.y
                obj_type = obj.type.value if hasattr(obj.type, 'value') else str(obj.type)
                props = obj.properties
            dist = np.sqrt((ox - self.x) ** 2 + (oy - self.y) ** 2)
            if dist < 150:
                nearby_objects.append({
                    'type': obj_type,
                    'distance': dist,
                    'properties': props,
                })

        nearby_agents = []
        for agent in other_agents:
            dist = np.sqrt((agent.x - self.x) ** 2 + (agent.y - self.y) ** 2)
            if dist < 200:
                nearby_agents.append({
                    'agent': agent,
                    'role': getattr(agent, 'role', 'unknown'),
                    'distance': dist,
                    'hunger': agent.hunger,
                    'energy': agent.energy,
                })

        return {
            'nearby_objects': nearby_objects,
            'nearby_agents': nearby_agents,
        }

    def choose_action(self, perception: Dict) -> str:
        """Elige accion: busca activamente al baby, luego ensena."""
        # Modo Wizard of Oz: si hay un comando en cola, priorizarlo y deshabilitar modo
        if self.wizard_mode and self.wizard_command:
            cmd = self.wizard_command
            self.wizard_command = None
            self.wizard_mode = False  # Vuelve a auto si no se mantiene la tecla
            return cmd

        nearby_agents = perception.get('nearby_agents', [])
        nearby_objects = perception.get('nearby_objects', [])

        # Encontrar bebes cercanos
        babies = [a for a in nearby_agents if a['role'] == 'baby']

        # Si hay bebe cerca, verificar si debe ensenar
        if babies and self.demonstration_cooldown <= 0:
            baby = min(babies, key=lambda a: a['distance'])
            baby_agent = baby['agent']

            # Usar TeachingBehavior para decidir
            demo_type = self.teaching_behavior.should_teach(baby_agent)
            if demo_type:
                self.teaching_behavior.start_demonstration(demo_type, baby_agent)
                demo_action = self.teaching_behavior.get_next_action()
                if demo_action:
                    return demo_action

        # Si esta en modo demostracion, continuar
        if self.teaching_behavior.teaching_active:
            demo_action = self.teaching_behavior.get_next_action()
            if demo_action:
                return demo_action

        # Si NO hay bebe cerca -> buscarlo activamente
        if not babies:
            all_babies = [a for a in perception.get('nearby_agents', [])
                          if a['role'] == 'baby']
            if all_babies:
                # Baby esta en perception pero fuera de rango inmediato
                # (deberia estar en perception si esta dentro de 200px)
                pass
            else:
                # Intentar buscar en agentes mas lejanos
                # (perception solo incluye hasta 200px, pero podemos movernos en esa direccion)
                return self._seek_baby(nearby_agents)

        # Comportamiento autonomo: explorar, descansar
        if random.random() < 0.15:
            return 'rest'

        # Movimiento aleatorio con tendencia a explorar
        return random.choice(['move_up', 'move_down', 'move_left', 'move_right', 'explore'])

    def _seek_baby(self, nearby_agents: List) -> str:
        """Genera accion de busqueda del baby mas cercano."""
        babies = [a for a in nearby_agents if a['role'] == 'baby']
        if babies:
            nearest = min(babies, key=lambda a: a['distance'])
            agent_ref = nearest['agent']
            dx = agent_ref.x - self.x
            dy = agent_ref.y - self.y
            dist = np.sqrt(dx ** 2 + dy ** 2)
            if dist > 0:
                step = Config.AGENT_SPEED * self.profile.speed_multiplier
                nx, ny = dx / dist * step, dy / dist * step
                return f'seek_baby_{nx:.0f}_{ny:.0f}'

        # Sin baby visible: movimiento exploratorio con tendencia centrada
        return random.choice(['move_up', 'move_down', 'move_left', 'move_right', 'explore'])

    def execute_action(self, action: str, world, other_agents: List = None) -> Tuple[bool, str, float]:
        """Ejecuta la accion elegida."""
        reward = 0.0

        # Procesar comandos manuales de Wizard of Oz
        if action == 'up': return self.move(0, -Config.AGENT_SPEED * self.profile.speed_multiplier, world), "Wizard Move Up", 0.0
        if action == 'down': return self.move(0, Config.AGENT_SPEED * self.profile.speed_multiplier, world), "Wizard Move Down", 0.0
        if action == 'left': return self.move(-Config.AGENT_SPEED * self.profile.speed_multiplier, 0, world), "Wizard Move Left", 0.0
        if action == 'right': return self.move(Config.AGENT_SPEED * self.profile.speed_multiplier, 0, world), "Wizard Move Right", 0.0
        if action == 'grab':
            success, msg = self.grab_object(world)
            return success, f"Wizard Grab: {msg}", 0.0
        if action == 'drop':
            success, msg = self.drop_object(world)
            return success, f"Wizard Drop: {msg}", 0.0
        if action == 'give':
            # Busca al bebé para darle el objeto
            if other_agents:
                babies = [a for a in other_agents if getattr(a, 'role', '') == 'baby']
                if babies:
                    baby = babies[0]
                    success, msg = self.give_object_to(baby, world)
                    return success, f"Wizard Give: {msg}", 0.0
            return False, "Wizard Give: No baby found nearby", 0.0

        if action.startswith('seek_baby_'):
            parts = action.split('_')
            try:
                dx = float(parts[2])
                dy = float(parts[3])
                success = self.move(dx, dy, world)
                msg = "Caregiver seeking baby" if success else "Blocked seeking baby"
                reward = 0.1 if success else -0.02
            except (ValueError, IndexError):
                success = False
                msg = "Invalid seek_baby action"
                reward = -0.05
            action_taken = 'move_up'  # Accion base que el baby puede imitar

        elif action.startswith('move_'):
            dx, dy = {
                'move_up': (0, -Config.AGENT_SPEED),
                'move_down': (0, Config.AGENT_SPEED),
                'move_left': (-Config.AGENT_SPEED, 0),
                'move_right': (Config.AGENT_SPEED, 0),
            }.get(action, (0, 0))
            success = self.move(dx * self.profile.speed_multiplier,
                                dy * self.profile.speed_multiplier, world)
            msg = f"Caregiver {action.split('_')[1]}" if success else f"Blocked {action}"
            reward = -0.01 if success else -0.05
            action_taken = action if action in ('move_up', 'move_down', 'move_left', 'move_right') else 'move_up'

        elif action == 'explore':
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx * self.profile.speed_multiplier,
                                dy * self.profile.speed_multiplier, world)
            msg = f"Caregiver exploring ({dx:.1f}, {dy:.1f})"
            reward = 0.05
            action_taken = 'explore'

        elif action == 'rest':
            success, msg = self.rest(world)
            reward = 0.2
            action_taken = 'rest'

        elif action == 'eat':
            # Eat directly
            success, msg = self.eat(world)
            action_taken = 'eat'
            if success:
                reward = 1.5
            else:
                reward = -0.1

        elif action in ('teach_eat', 'approach_food', 'seek_food', 'navigate_to_food'):
            # Buscar comida y comer para demostrar al baby
            nearby = world.get_nearby_objects(self.get_position(), 150)
            food_objs = [o for o in nearby if o.type.value == 'apple']
            if food_objs:
                # Ordenar por distancia
                food_objs.sort(key=lambda o: np.sqrt((o.x - self.x)**2 + (o.y - self.y)**2))
                target = food_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.eat(world)
                    action_taken = 'eat'
                    if self.teaching_behavior.teaching_active:
                        self.teaching_behavior.step_completed()
                    reward = 1.5
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = f"Caregiver navigating to food (dist: {dist:.0f}px)"
                    reward = 0.1
                    action_taken = 'navigate_to_food'
            else:
                success = False
                msg = "No food nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action in ('approach_water', 'seek_water', 'navigate_to_water'):
            nearby = world.get_nearby_objects(self.get_position(), 150)
            water_objs = [o for o in nearby if o.type.value == 'water']
            if water_objs:
                target = water_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.drink(world)
                    action_taken = 'drink'
                    if self.teaching_behavior.teaching_active:
                        self.teaching_behavior.step_completed()
                    reward = 1.0
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = f"Caregiver navigating to water (dist: {dist:.0f}px)"
                    reward = 0.1
                    action_taken = 'navigate_to_water'
            else:
                success = False
                msg = "No water nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action in ('approach_bed', 'seek_bed', 'navigate_to_bed'):
            nearby = world.get_nearby_objects(self.get_position(), 150)
            bed_objs = [o for o in nearby if o.type.value == 'bed']
            if bed_objs:
                target = bed_objs[0]
                dx = target.x - self.x
                dy = target.y - self.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist < self.size * 2:
                    success, msg = self.rest(world)
                    action_taken = 'rest'
                    if self.teaching_behavior.teaching_active:
                        self.teaching_behavior.step_completed()
                    reward = 1.0
                else:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier, dist)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = f"Caregiver navigating to bed (dist: {dist:.0f}px)"
                    reward = 0.1
                    action_taken = 'navigate_to_bed'
            else:
                success = False
                msg = "No bed nearby to demonstrate"
                reward = -0.05
                action_taken = 'explore'

        elif action == 'navigate_away_danger':
            nearby = world.get_nearby_objects(self.get_position(), 150)
            fire_objs = [o for o in nearby if o.type.value == 'fire']
            if fire_objs:
                target = fire_objs[0]
                dx = self.x - target.x
                dy = self.y - target.y
                dist = np.sqrt(dx ** 2 + dy ** 2)
                if dist > 0:
                    step = min(Config.AGENT_SPEED * self.profile.speed_multiplier * 2, dist + 50)
                    nx, ny = dx / dist * step, dy / dist * step
                    success = self.move(nx, ny, world)
                    msg = f"Caregiver demonstrating fire avoidance (was {dist:.0f}px)"
                    if self.teaching_behavior.teaching_active:
                        self.teaching_behavior.step_completed()
                    reward = 1.5
                    action_taken = 'navigate_away_danger'
                else:
                    success = False
                    msg = "Already at safe distance from fire"
                    reward = 0.0
                    action_taken = 'explore'
            else:
                success = False
                msg = "No fire nearby to demonstrate avoidance"
                reward = -0.05
                action_taken = 'explore'
        else:
            success = False
            msg = f"Unknown caregiver action: {action}"
            reward = -0.05
            action_taken = 'explore'

        # Guardar accion real para observacion social
        self._last_action = action_taken

        # Sprint 5: Emitir señales basadas en contexto
        self._emit_contextual_signals(action, success, world)

        # Actualizar emoción basada en recompensa
        self.emotional_machine.update(reward)

        self._last_action_msg = msg
        self.update_internal_state()

        # Sprint 9: Producir lenguaje (instrucciones al bebé) con Gemini API
        if success and np.random.random() < 0.2:  # 20% chance to speak about its action
            # Determinar estado del bebé si lo conocemos
            baby_status = "Desconocido"
            if other_agents:
                babies = [a for a in other_agents if getattr(a, 'role', '') == 'baby']
                if babies:
                    baby = babies[0]
                    baby_status = f"hambre {baby.hunger:.0f}/100, energía {baby.energy:.0f}/100"
            
            context = f"El cuidador acaba de hacer la acción '{action_taken}'. Estado del bebé cercano: {baby_status}."

            def on_speech_ready(text):
                self.communication_system.emit(
                    SignalType.SPEECH, current_tick=0, text=text
                )
                print(f"[Gemini Speech] Cuidador dice: '{text}'")
            
            self.gemini_connector.request_speech_async(context, on_speech_ready)
        return success, msg, reward

    def update_internal_state(self):
        """Actualiza estado interno (simplificado para cuidador)."""
        self.energy = max(0, self.energy - Config.AGENT_METABOLISM * 0.5)
        self.hunger = min(100, self.hunger + Config.AGENT_HUNGER_RATE * 0.5)

        if self.energy <= 0:
            from core.constants import AgentState
            self.state = AgentState.DEAD
        elif self.hunger > 80:
            from core.constants import AgentState
            self.state = AgentState.HUNGRY
        else:
            from core.constants import AgentState
            self.state = AgentState.NORMAL

        self.age += 1

        if self.demonstration_cooldown > 0:
            self.demonstration_cooldown -= 1

        self.recent_positions.append((self.x, self.y))
        if len(self.recent_positions) > self.max_history:
            self.recent_positions.pop(0)

    # Sprint 3.2: Emotional display for UI rendering
    def get_emotion_display_info(self) -> Dict:
        """Obtiene información de emoción para renderizado en UI."""
        return self.emotional_expression.get_display_info(self.emotional_machine.state)

    # Sprint 3.3: Emotional contagion
    def apply_emotional_contagion(self, other_agents: List):
        """Aplica contagio emocional de agentes cercanos."""
        from cognition.social.emotional_engine import EmotionalContagion
        import numpy as np

        contagion = EmotionalContagion(max_distance=150.0)
        for agent in other_agents:
            if not hasattr(agent, 'emotional_machine'):
                continue
            dist = np.sqrt((agent.x - self.x) ** 2 + (agent.y - self.y) ** 2)
            if dist > contagion.max_distance:
                continue

            # Contagio DE otros agentes hacia mí
            source_emotion = agent.emotional_machine.state
            source_role = getattr(agent, 'role', 'unknown')
            receiver_role = getattr(self, 'role', 'caregiver')

            contagion.apply_contagion(
                self.emotional_machine, source_emotion, source_role, receiver_role, dist
            )

    # Sprint 5: Emisión de señales de comunicación
    def _emit_contextual_signals(self, action: str, success: bool, world):
        """Emite señales de comunicación basadas en el contexto de la acción.

        Args:
            action: Acción ejecutada
            success: Si fue exitosa
            world: Objeto del mundo para obtener objetos cercanos
        """
        # Actualizar communication system
        self.communication_system.update(self.age)

        # Obtener objetos cercanos del mundo
        world_objects = world.get_nearby_objects(self.get_position(), 150) if hasattr(world, 'get_nearby_objects') else []

        # Emitir señal de comida si comió exitosamente
        if action == 'eat' and success:
            # Buscar posición de comida cercana
            food_pos = self._find_nearby_food(world_objects)
            if food_pos:
                food_signal = self.communication_system.emit(
                    SignalType.FOOD_HERE, food_pos, self.age
                )
                if food_signal:
                    print(f"[Caregiver] Emitting food signal at {food_pos}")

        # Emitir señal de peligro si demostró evasión de fuego
        if action == 'navigate_away_danger' and success:
            fire_pos = self._find_nearby_fire(world_objects)
            if fire_pos:
                danger_signal = self.communication_system.emit(
                    SignalType.DANGER, fire_pos, self.age
                )
                if danger_signal:
                    print(f"[Caregiver] Emitting danger signal for fire at {fire_pos}")

    def _find_nearby_food(self, world_objects: List) -> Optional[Tuple[float, float]]:
        """Busca comida cercana y devuelve su posición."""
        for obj in world_objects:
            if isinstance(obj, dict):
                obj_type = obj['type'].value if hasattr(obj['type'], 'value') else obj['type']
                if obj_type == 'apple':
                    return obj['position']
            else:
                obj_type = obj.type.value if hasattr(obj.type, 'value') else str(obj.type)
                if obj_type == 'apple':
                    return (obj.x, obj.y)
        return None

    def _find_nearby_fire(self, world_objects: List) -> Optional[Tuple[float, float]]:
        """Busca fuego cercano y devuelve su posición."""
        for obj in world_objects:
            if isinstance(obj, dict):
                obj_type = obj['type'].value if hasattr(obj['type'], 'value') else obj['type']
                if obj_type == 'fire':
                    return obj['position']
            else:
                obj_type = obj.type.value if hasattr(obj.type, 'value') else str(obj.type)
                if obj_type == 'fire':
                    return (obj.x, obj.y)
        return None
