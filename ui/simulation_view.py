# ui/simulation_view.py
"""Vista principal de la simulacion — extendida para Phase 3 multi-agente."""

from ui.memory_viewer import MemoryViewer
from core.config import Config
import pygame
import numpy as np

# Colores por rol (Phase 3 multi-agent)
ROLE_COLORS = {
    'baby': (100, 200, 255),       # Azul claro
    'caregiver': (100, 255, 100),   # Verde
    'peer': (255, 200, 100),        # Amarillo
    'stranger': (200, 100, 100),    # Rojo suave
}

ROLE_SHAPES = {
    'baby': 'circle',
    'caregiver': 'square',
    'peer': 'triangle',
    'stranger': 'diamond',
}


class SimulationView:
    """Vista principal de la simulacion"""

    def __init__(self, config, world, agent, population_manager=None):
        self.config = config
        self.world = world
        self.agent = agent
        self.population_manager = population_manager  # Phase 3

        # Inicializar PyGame
        self.fonts = Config.init_pygame()
        self.screen = pygame.display.set_mode((Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT))
        caption = "Neuro Baby Simulator - Phase 3"
        pygame.display.set_caption(caption)

        # Dimensiones del layout reorganizado
        self.world_width = 700
        self.ui_panel_width = 300
        self.bottom_panel_height = 180
        self.main_area_height = Config.WINDOW_HEIGHT - self.bottom_panel_height

        # Superficies para diferentes areas
        self.world_surface = pygame.Surface((self.world_width, self.main_area_height))
        self.ui_surface = pygame.Surface((self.ui_panel_width, self.main_area_height))
        self.bottom_surface = pygame.Surface((Config.WINDOW_WIDTH, self.bottom_panel_height))

        # Estado de UI
        self.show_debug = False
        self.paused = False
        self.fullscreen = False
        self.last_action_msg = ""
        self.action_history = []
        self.max_history = 20

        # Sistema de secciones del panel lateral
        self.ui_sections = ['Agent Info', 'Stats', 'Development', 'Time', 'Controls']
        self.current_section = 'Agent Info'

        # Anadir visualizador de memoria
        self.memory_viewer = MemoryViewer(self.fonts)
        self.show_cognitive_panel = True

    def _draw_cognitive_panel(self):
        """Dibuja el panel de sistemas cognitivos en la parte inferior"""
        if not self.show_cognitive_panel:
            return

        # Dibujar titulo del panel cognitivo
        title = self.fonts['medium'].render("COGNITIVE SYSTEMS MONITOR", True, (200, 200, 255))
        self.bottom_surface.blit(title, (10, 5))

        # Dibujar visualizador de memoria ocupando todo el ancho disponible
        self.memory_viewer.draw(self.bottom_surface, self.agent, 10, 30)

    def render(self):
        """Renderiza toda la escena"""
        # Limpiar superficies
        self.world_surface.fill((0, 0, 0))
        self.ui_surface.fill(Config.COLORS['panel'])
        self.bottom_surface.fill((30, 30, 40))

        # Dibujar mundo
        self.world.draw(self.world_surface)

        # Dibujar agente(s)
        if self.population_manager is not None:
            self._draw_all_agents()
        else:
            self.agent.draw(self.world_surface)

        # Dibujar encuentros sociales (lineas entre agentes cercanos)
        if self.population_manager is not None:
            self._draw_social_connections()

        # Dibujar UI lateral
        self._draw_ui_panel()

        # Dibujar panel Wizard of Oz (Fase 5)
        self._draw_wizard_panel()

        # Dibujar panel cognitivo inferior
        self._draw_cognitive_panel()

        # Combinar superficies en pantalla principal
        self.screen.blit(self.world_surface, (0, 0))
        self.screen.blit(self.ui_surface, (self.world_width, 0))
        self.screen.blit(self.bottom_surface, (0, self.main_area_height))

        # Actualizar pantalla
        pygame.display.flip()

    # ------------------------------------------------------------------
    # Phase 3: Multi-agent rendering
    # ------------------------------------------------------------------

    def _draw_all_agents(self):
        """Dibuja todos los agentes de la poblacion con indicadores de rol."""
        if self.population_manager is None:
            return

        for agent in self.population_manager.agents:
            role = getattr(agent, 'role', 'baby')
            color = ROLE_COLORS.get(role, ROLE_COLORS['baby'])
            shape = ROLE_SHAPES.get(role, 'circle')
            self._draw_agent_shape(agent, color, shape)

    def _draw_agent_shape(self, agent, color, shape):
        """Dibuja un agente con forma y color especificos, con overlay de emoción."""
        x, y = int(agent.x), int(agent.y)
        size = agent.size

        # Obtener color de emoción si existe
        emotion_color = None
        if hasattr(agent, 'get_emotion_display_info'):
            emotion_info = agent.get_emotion_display_info()
            if emotion_info.get('color'):
                emotion_color = emotion_info['color']

        # Usar color de emoción si existe, sino usar color de rol
        draw_color = emotion_color if emotion_color else color

        if shape == 'circle':
            pygame.draw.circle(self.world_surface, draw_color,
                               (x + size // 2, y + size // 2), size // 2)
        elif shape == 'square':
            pygame.draw.rect(self.world_surface, draw_color,
                             pygame.Rect(x, y, size, size), border_radius=3)
        elif shape == 'triangle':
            points = [
                (x + size // 2, y),
                (x, y + size),
                (x + size, y + size),
            ]
            pygame.draw.polygon(self.world_surface, draw_color, points)
        elif shape == 'diamond':
            points = [
                (x + size // 2, y),
                (x + size, y + size // 2),
                (x + size // 2, y + size),
                (x, y + size // 2),
            ]
            pygame.draw.polygon(self.world_surface, draw_color, points)

        # Indicador de estado (ojos o punto central)
        state_color = self._get_state_indicator_color(agent)
        if shape == 'circle':
            pygame.draw.circle(self.world_surface, state_color,
                               (x + size // 2, y + size // 2), size // 5)
        else:
            pygame.draw.circle(self.world_surface, state_color,
                               (x + size // 2, y + size // 2), size // 5)

        # Icono de emoción sobre el agente
        if hasattr(agent, 'get_emotion_display_info'):
            emotion_info = agent.get_emotion_display_info()
            icon = emotion_info.get('icon', '')
            if icon and emotion_info.get('intensity', 0) > 0.2:
                # Dibujar icono de emoción encima del agente
                icon_surface = self.fonts['small'].render(icon, True, (255, 255, 255))
                self.world_surface.blit(icon_surface, (x - 3, y - 18))

        # Etiqueta de rol debajo del agente (debug)
        if self.show_debug:
            agent_role = getattr(agent, 'role', 'unk')
            label = self.fonts['small'].render(agent_role[:3], True, (255, 255, 255))
            self.world_surface.blit(label, (x - 5, y + size + 2))

    def _get_state_indicator_color(self, agent):
        """Devuelve color del indicador basado en el estado del agente."""
        state = agent.state.value if hasattr(agent.state, 'value') else str(agent.state)
        color_map = {
            'normal': (255, 255, 255),
            'hungry': (255, 200, 100),
            'starving': (255, 100, 100),
            'tired': (100, 100, 255),
            'dead': (80, 80, 80),
        }
        return color_map.get(state, (255, 255, 255))

    def _draw_wizard_panel(self):
        """Dibuja el panel de estado del Modo Wizard of Oz en la esquina superior izquierda."""
        # Buscar al cuidador
        caregiver = None
        if self.population_manager:
            for a in self.population_manager.agents:
                if getattr(a, 'role', '') == 'caregiver':
                    caregiver = a
                    break
        if caregiver is None:
            return

        # Dimensiones del panel
        panel_w = 280
        panel_h = 70
        margin = 8

        # Fondo semi-transparente
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel_surf.fill((20, 20, 30, 180))

        # Linea 1: Estado del modo
        is_wizard = getattr(caregiver, 'wizard_mode', False)
        if is_wizard:
            mode_color = (100, 255, 100)
            mode_text = "WIZARD MODE ON"
        else:
            mode_color = (150, 150, 150)
            mode_text = "AUTO MODE"
        dot_x = margin
        dot_y = margin + 4
        pygame.draw.circle(panel_surf, mode_color, (dot_x + 5, dot_y + 3), 5)
        label = self.fonts['small'].render(mode_text, True, mode_color)
        panel_surf.blit(label, (dot_x + 14, margin))

        # Linea 1 (derecha): Objeto en mano
        holding = getattr(caregiver, 'holding_object', None)
        if holding:
            obj_name = holding.type.value.upper() if hasattr(holding.type, 'value') else str(holding.type)
            inv_text = f"Mano: {obj_name}"
            inv_color = (255, 220, 100)
        else:
            inv_text = "Mano: [vacio]"
            inv_color = (120, 120, 120)
        inv_label = self.fonts['small'].render(inv_text, True, inv_color)
        panel_surf.blit(inv_label, (panel_w // 2 + 10, margin))

        # Linea 2: Controles
        ctrl_text = "Flechas:mover | G:agarrar | D:soltar | V:dar"
        ctrl_label = self.fonts['small'].render(ctrl_text, True, (180, 180, 200))
        panel_surf.blit(ctrl_label, (margin, margin + 20))

        # Linea 3: Posicion del cuidador
        pos_text = f"Pos: ({int(caregiver.x)}, {int(caregiver.y)})"
        pos_label = self.fonts['small'].render(pos_text, True, (140, 140, 160))
        panel_surf.blit(pos_label, (margin, margin + 40))

        # Dibujar borde
        pygame.draw.rect(panel_surf, mode_color, (0, 0, panel_w, panel_h), 1, border_radius=4)

        # Blit sobre la world_surface
        self.world_surface.blit(panel_surf, (4, 4))

    def _draw_social_connections(self):
        """Dibuja lineas entre agentes cercanos para mostrar encuentros."""
        if self.population_manager is None:
            return

        encounters = self.population_manager.get_social_encounters(radius=150.0)
        for encounter in encounters:
            agent_a = self._find_agent_by_name(encounter['agent_a'])
            agent_b = self._find_agent_by_name(encounter['agent_b'])
            if agent_a and agent_b:
                # Linea semitransparente
                alpha_surface = pygame.Surface((self.world_width, self.main_area_height),
                                               pygame.SRCALPHA)
                start = (int(agent_a.x) + agent_a.size // 2,
                         int(agent_a.y) + agent_a.size // 2)
                end = (int(agent_b.x) + agent_b.size // 2,
                       int(agent_b.y) + agent_b.size // 2)
                pygame.draw.line(alpha_surface, (150, 150, 255, 80), start, end, 1)
                self.world_surface.blit(alpha_surface, (0, 0))

        # Sprint 5: Dibujar señales de comunicación activas
        self._draw_communication_signals()

    def _draw_communication_signals(self):
        """Dibuja señales de comunicación activas sobre los agentes emisores."""
        if self.population_manager is None:
            return

        # Obtener señales activas del simulador
        active_signals = getattr(self.population_manager, 'world', None)
        # Acceder desde el simulador principal (necesita referencia)
        # Por ahora, dibujamos desde los agentes directamente

        for agent in self.population_manager.agents:
            if not hasattr(agent, 'communication_system'):
                continue

            # Obtener señales emitidas por este agente
            for signal in agent.communication_system.active_signals:
                if signal.sender_id != agent.name:
                    continue

                if not signal.is_active(agent.age):
                    continue

                config = signal.get_config()
                x, y = int(signal.position[0]), int(signal.position[1])

                # Dibujar arco/gesto de señal
                gesture_color = config['gesture_color']
                gesture_radius = config['gesture_radius']

                # Arco semitransparente
                alpha_surface = pygame.Surface((gesture_radius * 2, gesture_radius * 2),
                                               pygame.SRCALPHA)
                center_offset = (gesture_radius, gesture_radius)

                # Dibujar círculo hueco con color de señal
                pygame.draw.circle(
                    alpha_surface,
                    (*gesture_color, 100),  # RGBA
                    center_offset,
                    gesture_radius,
                    2  # Grosor de línea
                )

                self.world_surface.blit(
                    alpha_surface,
                    (x - gesture_radius, y - gesture_radius)
                )

                # Dibujar vocalización (texto)
                vocalization = signal.text if hasattr(signal, 'text') and signal.text else config.get('vocalization', '')
                vocalization_color = config['vocalization_color']

                text_surface = self.fonts['small'].render(vocalization, True, vocalization_color)
                text_rect = text_surface.get_rect(center=(x, y - gesture_radius - 10))
                self.world_surface.blit(text_surface, text_rect)

    def _find_agent_by_name(self, name):
        """Busca un agente por nombre en la poblacion."""
        if self.population_manager is None:
            return None
        for agent in self.population_manager.agents:
            if agent.name == name:
                return agent
        return None

    def _draw_ui_panel(self):
        """Dibuja el panel de UI lateral con sistema de secciones"""
        y_offset = 10

        # Dibujar titulo principal
        title = self.fonts['large'].render("NEURO BABY SIM", True, Config.COLORS['text'])
        self.ui_surface.blit(title, (10, y_offset))
        y_offset += 40

        # Dibujar botones de secciones
        self._draw_section_buttons(y_offset)
        y_offset += 40

        # Dibujar contenido de la seccion actual
        if self.current_section == 'Agent Info':
            self._draw_agent_info(y_offset)
        elif self.current_section == 'Stats':
            self._draw_stats(y_offset)
        elif self.current_section == 'Development':
            self._draw_development(y_offset)
        elif self.current_section == 'Time':
            self._draw_time_section(y_offset)
        elif self.current_section == 'Controls':
            self._draw_controls(y_offset)

    def _draw_section_buttons(self, y_offset):
        """Dibuja los botones de seccion en el panel lateral"""
        button_width = 60
        button_height = 25
        button_spacing = 5

        for i, section in enumerate(self.ui_sections):
            button_x = 10 + i * (button_width + button_spacing)
            button_y = y_offset

            # Determinar color basado en seleccion
            if section == self.current_section:
                color = (100, 200, 100)
            else:
                color = (80, 80, 120)

            # Dibujar boton
            pygame.draw.rect(self.ui_surface, color,
                           (button_x, button_y, button_width, button_height),
                           border_radius=3)

            # Texto del boton
            text = self.fonts['small'].render(section, True, (255, 255, 255))
            text_x = button_x + (button_width - text.get_width()) // 2
            text_y = button_y + (button_height - text.get_height()) // 2
            self.ui_surface.blit(text, (text_x, text_y))

    def _draw_agent_info(self, y_offset):
        """Dibuja informacion del agente"""
        # Estado de simulacion
        status_color = (100, 255, 100) if not self.paused else (255, 100, 100)
        status_text = "RUNNING" if not self.paused else "PAUSED"
        status = self.fonts['medium'].render(f"Status: {status_text}", True, status_color)
        self.ui_surface.blit(status, (10, y_offset))
        y_offset += 30

        # Poblacion (Phase 3)
        if self.population_manager is not None:
            pop_stats = self.population_manager.get_population_statistics()
            pop_text = f"Agents: {pop_stats['total_agents']} | " + \
                       ", ".join(f"{r}:{c}" for r, c in pop_stats['by_role'].items())
            pop_label = self.fonts['small'].render(pop_text, True, (180, 180, 255))
            self.ui_surface.blit(pop_label, (10, y_offset))
            y_offset += 20

        # Informacion del agente principal
        agent_section = self.fonts['medium'].render("--- AGENT INFO ---", True, Config.COLORS['text'])
        self.ui_surface.blit(agent_section, (10, y_offset))
        y_offset += 25

        # Estadisticas del agente
        stats = [
            f"Name: {self.agent.name}",
            f"Role: {getattr(self.agent, 'role', 'baby')}",
            f"Age: {self.agent.age} ticks",
            f"State: {self.agent.state.value}",
            "",
            f"Energy: {self.agent.energy:.1f}%",
            f"Hunger: {self.agent.hunger:.1f}%",
            "",
            f"Steps: {self.agent.stats['steps_taken']}",
            f"Apples: {self.agent.stats['apples_eaten']}",
            f"Cries: {self.agent.stats['times_cried']}",
            f"Distance: {self.agent.stats['distance_traveled']:.1f}",
        ]

        for stat in stats:
            if stat:  # Saltar lineas vacias
                text = self.fonts['small'].render(stat, True, Config.COLORS['text'])
                self.ui_surface.blit(text, (10, y_offset))
            y_offset += 20

        y_offset += 10

        # Ultima accion
        action_title = self.fonts['medium'].render("--- LAST ACTION ---", True, Config.COLORS['text'])
        self.ui_surface.blit(action_title, (10, y_offset))
        y_offset += 25

        action_text = self.fonts['small'].render(self.last_action_msg, True, (255, 255, 200))
        self.ui_surface.blit(action_text, (10, y_offset))

    def _draw_development(self, y_offset):
        """Dibuja informacion de la etapa de desarrollo (Sprint 4)."""
        dev_title = self.fonts['medium'].render("--- DEVELOPMENT ---", True, Config.COLORS['text'])
        self.ui_surface.blit(dev_title, (10, y_offset))
        y_offset += 25

        if hasattr(self.agent, 'development_tracker'):
            lines = self.agent.development_tracker.get_stage_display_lines()
            for line in lines:
                text = self.fonts['small'].render(line, True, Config.COLORS['text'])
                self.ui_surface.blit(text, (10, y_offset))
                y_offset += 20

            y_offset += 10

            # Capacidades
            cap_title = self.fonts['small'].render("--- CAPABILITIES ---", True, (180, 180, 255))
            self.ui_surface.blit(cap_title, (10, y_offset))
            y_offset += 20

            stats = self.agent.development_tracker.get_statistics()
            caps = stats.get('capabilities', {})
            for cap_name, enabled in caps.items():
                status = "ON" if enabled else "OFF"
                color = (100, 255, 100) if enabled else (255, 100, 100)
                label = f"  {cap_name}: {status}"
                text = self.fonts['small'].render(label, True, color)
                self.ui_surface.blit(text, (10, y_offset))
                y_offset += 18

            y_offset += 10

            # Transiciones
            if stats.get('total_transitions', 0) > 0:
                trans_title = self.fonts['small'].render("--- TRANSITIONS ---", True, (180, 180, 255))
                self.ui_surface.blit(trans_title, (10, y_offset))
                y_offset += 20

                if 'last_transition' in stats:
                    lt = stats['last_transition']
                    trans_line = f"  {lt['from']} -> {lt['to']} (tick {lt['tick']})"
                    text = self.fonts['small'].render(trans_line, True, (200, 255, 200))
                    self.ui_surface.blit(text, (10, y_offset))
                    y_offset += 18
        else:
            no_dev = self.fonts['small'].render("Development system not available", True, (255, 100, 100))
            self.ui_surface.blit(no_dev, (10, y_offset))
            y_offset += 20

    def _draw_stats(self, y_offset):
        """Dibuja estadisticas de la simulacion"""
        stats_title = self.fonts['medium'].render("--- SIMULATION STATS ---", True, Config.COLORS['text'])
        self.ui_surface.blit(stats_title, (10, y_offset))
        y_offset += 25

        # Estadisticas de memoria
        if hasattr(self.agent, 'episodic_memory'):
            mem_stats = self.agent.episodic_memory.get_statistics()
            memory_lines = [
                f"Episodic Memory: {mem_stats['count']}",
                f"Semantic Concepts: {self.agent.semantic_memory.get_statistics()['total_concepts']}",
                f"Working Slots: {self.agent.working_memory.get_statistics()['slot_count']}",
            ]
        else:
            memory_lines = ["Memory systems not available"]

        for line in memory_lines:
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            self.ui_surface.blit(text, (10, y_offset))
            y_offset += 20

        y_offset += 10

        # Estadisticas sociales (Phase 3)
        if hasattr(self.agent, 'get_social_statistics'):
            social_title = self.fonts['medium'].render("--- SOCIAL STATS ---", True, Config.COLORS['text'])
            self.ui_surface.blit(social_title, (10, y_offset))
            y_offset += 25

            social_stats = self.agent.get_social_statistics()
            social_lines = [
                f"Nearby agents: {social_stats['nearby_agents']}",
                f"Observed actions: {social_stats['observed_actions_count']}",
                f"Roles observed: {', '.join(social_stats['roles_observed'])}",
            ]
            for line in social_lines:
                text = self.fonts['small'].render(line, True, Config.COLORS['text'])
                self.ui_surface.blit(text, (10, y_offset))
                y_offset += 20
            y_offset += 10

        # Estadisticas de aprendizaje
        learning_title = self.fonts['medium'].render("--- LEARNING STATS ---", True, Config.COLORS['text'])
        self.ui_surface.blit(learning_title, (10, y_offset))
        y_offset += 25

        if hasattr(self.agent, 'q_learning'):
            q_stats = self.agent.q_learning.get_statistics()
            learning_lines = [
                f"Q-Table Size: {q_stats['q_table_size']}",
                f"Updates: {q_stats['total_updates']}",
                f"Success Rate: {q_stats['success_rate']:.2f}",
            ]
        else:
            learning_lines = ["Learning systems not available"]

        for line in learning_lines:
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            self.ui_surface.blit(text, (10, y_offset))
            y_offset += 20

    def _draw_time_section(self, y_offset):
        """Dibuja informacion del tiempo y dia"""
        time_title = self.fonts['medium'].render("--- TIME & DAY ---", True, Config.COLORS['text'])
        self.ui_surface.blit(time_title, (10, y_offset))
        y_offset += 25

        # Informacion del dia
        day_info = [
            f"Day: {self.world.day_count + 1}",
            f"Time: {self._get_time_description()}",
            f"Progress: {self.world.time_of_day * 100:.1f}%",
        ]

        for line in day_info:
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            self.ui_surface.blit(text, (10, y_offset))
            y_offset += 20

        y_offset += 10

        # Barra de progreso del dia
        bar_width = 200
        bar_height = 15
        bar_x = 10
        bar_y = y_offset

        # Fondo de barra
        pygame.draw.rect(self.ui_surface, (60, 60, 80),
                        (bar_x, bar_y, bar_width, bar_height))

        # Progreso
        progress = self.world.time_of_day
        fill_width = int(bar_width * progress)
        time_color = self._get_time_color(progress)
        pygame.draw.rect(self.ui_surface, time_color,
                        (bar_x, bar_y, fill_width, bar_height))

        # Marcadores de tiempo
        time_labels = ["Dawn", "Noon", "Dusk", "Night"]
        for i, label in enumerate(time_labels):
            x_pos = bar_x + int(bar_width * (i / 4))
            pygame.draw.line(self.ui_surface, (100, 100, 120),
                           (x_pos, bar_y - 5), (x_pos, bar_y + bar_height + 5), 1)

            label_text = self.fonts['small'].render(label, True, (150, 150, 150))
            label_x = x_pos - label_text.get_width() // 2
            self.ui_surface.blit(label_text, (label_x, bar_y - 20))

    def _draw_controls(self, y_offset):
        """Dibuja controles de la simulacion"""
        controls_title = self.fonts['medium'].render("--- CONTROLS ---", True, Config.COLORS['text'])
        self.ui_surface.blit(controls_title, (10, y_offset))
        y_offset += 25

        controls = [
            "SPACE: Pause/Resume",
            "R: Reset simulation",
            "D: Toggle debug view",
            "M: Toggle cognitive panel",
            "P: Toggle fullscreen",
            "C: Add apple at cursor",
            "F: Add fire at cursor",
            "B: Add bed at cursor",
            "W: Add water at cursor",
            "T: Add tree at cursor",
            "K: Add rock at cursor",
            "ESC: Quit",
        ]

        for control in controls:
            text = self.fonts['small'].render(control, True, (200, 200, 255))
            self.ui_surface.blit(text, (10, y_offset))
            y_offset += 20

    def _get_time_description(self):
        """Obtiene descripcion textual de la hora del dia"""
        progress = self.world.time_of_day
        if progress < 0.25:
            return "Dawn"
        elif progress < 0.5:
            return "Morning"
        elif progress < 0.75:
            return "Afternoon"
        else:
            return "Night"

    def _get_time_color(self, progress):
        """Obtiene color basado en la hora del dia"""
        if progress < 0.25:
            return (255, 200, 100)
        elif progress < 0.5:
            return (150, 200, 255)
        elif progress < 0.75:
            return (255, 150, 100)
        else:
            return (100, 100, 150)

    def toggle_fullscreen(self):
        """Alterna entre modo pantalla completa y modo ventana"""
        self.fullscreen = not self.fullscreen

        if self.fullscreen:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT))

        pygame.display.set_caption("Neuro Baby Simulator - Phase 3")

    def update_action_message(self, message):
        """Actualiza el mensaje de ultima accion"""
        self.last_action_msg = message
        self.action_history.insert(0, message)
        if len(self.action_history) > self.max_history:
            self.action_history.pop()

    def handle_events(self):
        """Maneja eventos de PyGame"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Verificar clic en visualizador de memoria
                if self.show_cognitive_panel:
                    mouse_pos = pygame.mouse.get_pos()
                    if mouse_pos[1] >= self.main_area_height:
                        viewer_pos = (mouse_pos[0] - 10, mouse_pos[1] - self.main_area_height - 30)
                        if self.memory_viewer.handle_click(viewer_pos, True, 10, 30):
                            return True

                # Verificar clic en botones de seccion del panel lateral
                mouse_pos = pygame.mouse.get_pos()
                if mouse_pos[0] >= self.world_width and mouse_pos[1] < self.main_area_height:
                    panel_x = mouse_pos[0] - self.world_width
                    panel_y = mouse_pos[1]

                    section_y = 50
                    button_width = 60
                    button_height = 25
                    button_spacing = 5

                    for i, section in enumerate(self.ui_sections):
                        button_x = 10 + i * (button_width + button_spacing)
                        button_y = section_y

                        if (button_x <= panel_x <= button_x + button_width and
                            button_y <= panel_y <= button_y + button_height):
                            self.current_section = section
                            return True

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                    return True
                elif event.key == pygame.K_r:
                    return "reset"
                elif event.key == pygame.K_d:
                    return ("wizard", "drop")
                elif event.key == pygame.K_g:
                    return ("wizard", "grab")
                elif event.key == pygame.K_v:
                    return ("wizard", "give")
                elif event.key == pygame.K_UP:
                    return ("wizard", "up")
                elif event.key == pygame.K_DOWN:
                    return ("wizard", "down")
                elif event.key == pygame.K_LEFT:
                    return ("wizard", "left")
                elif event.key == pygame.K_RIGHT:
                    return ("wizard", "right")
                elif event.key == pygame.K_c:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "apple", (grid_x, grid_y))
                elif event.key == pygame.K_f:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "fire", (grid_x, grid_y))
                elif event.key == pygame.K_x:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        return ("remove_object", (mouse_x, mouse_y))
                elif event.key == pygame.K_b:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "bed", (grid_x, grid_y))
                elif event.key == pygame.K_w:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "water", (grid_x, grid_y))
                elif event.key == pygame.K_t:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "tree", (grid_x, grid_y))
                elif event.key == pygame.K_k:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.world_width and mouse_y < self.main_area_height:
                        grid_x = (mouse_x // Config.GRID_SIZE) * Config.GRID_SIZE
                        grid_y = (mouse_y // Config.GRID_SIZE) * Config.GRID_SIZE
                        return ("add_object", "rock", (grid_x, grid_y))
                elif event.key == pygame.K_m:
                    return "toggle_cognitive"
                elif event.key == pygame.K_p:
                    self.toggle_fullscreen()
                    return True

        return True
