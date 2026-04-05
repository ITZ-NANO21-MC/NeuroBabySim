# ui/memory_viewer.py
import pygame
from core.config import Config

class MemoryViewer:
    """Visualizador de memoria para la UI"""
    
    def __init__(self, fonts):
        self.fonts = fonts
        self.show_detailed = False
        self.selected_component = 'episodic'  # episodic, semantic, working
        
    def draw(self, surface, agent, x: int, y: int):
        """Dibuja el visualizador de memoria"""
        # Título
        title = self.fonts['medium'].render("COGNITIVE SYSTEMS", True, (200, 200, 255))
        surface.blit(title, (x, y))
        y += 25
        
        # Botones para seleccionar componente
        components = [
            ('episodic', 'Episodic Memory'),
            ('semantic', 'Semantic Memory'),
            ('working', 'Working Memory'),
            ('learning', 'Learning Stats'),
            ('perception', 'Perception'),
            ('emotion', 'Emotion'),
        ]
        
        button_width = 120
        button_height = 25
        button_spacing = 5
        
        for i, (comp_id, comp_name) in enumerate(components):
            button_x = x + i * (button_width + button_spacing)
            button_y = y
            
            # Determinar color basado en selección
            if comp_id == self.selected_component:
                color = (100, 200, 100)
            else:
                color = (80, 80, 120)
            
            # Dibujar botón
            pygame.draw.rect(surface, color, 
                           (button_x, button_y, button_width, button_height),
                           border_radius=3)
            
            # Texto del botón
            text = self.fonts['small'].render(comp_name, True, (255, 255, 255))
            text_x = button_x + (button_width - text.get_width()) // 2
            text_y = button_y + (button_height - text.get_height()) // 2
            surface.blit(text, (text_x, text_y))
        
        y += button_height + 15
        
        # Mostrar información del componente seleccionado
        if agent:
            if self.selected_component == 'episodic':
                self._draw_episodic_memory(surface, agent, x, y)
            elif self.selected_component == 'semantic':
                self._draw_semantic_memory(surface, agent, x, y)
            elif self.selected_component == 'working':
                self._draw_working_memory(surface, agent, x, y)
            elif self.selected_component == 'learning':
                self._draw_learning_stats(surface, agent, x, y)
            elif self.selected_component == 'perception':
                self._draw_perception_stats(surface, agent, x, y)
            elif self.selected_component == 'emotion':
                self._draw_emotion_stats(surface, agent, x, y)
    
    def _draw_episodic_memory(self, surface, agent, x: int, y: int):
        """Dibuja información de memoria episódica"""
        stats = agent.episodic_memory.get_statistics()
        
        # Estadísticas básicas
        info_lines = [
            f"Total Memories: {stats['count']}",
            f"Avg Importance: {stats['avg_importance']:.2f}",
            f"Max Importance: {stats['max_importance']:.2f}",
            f"Access Pattern: {stats['access_pattern']:.2f}",
        ]
        
        for i, line in enumerate(info_lines):
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            surface.blit(text, (x, y + i * 20))
        
        y += len(info_lines) * 20 + 10
        
        # Últimas memorias
        last_memories = list(agent.episodic_memory.memories)[-5:] if agent.episodic_memory.memories else []
        
        title = self.fonts['small'].render("Recent Memories:", True, (200, 200, 100))
        surface.blit(title, (x, y))
        y += 20
        
        for i, memory in enumerate(last_memories):
            memory_text = f"{memory.action}: {memory.reward:.2f}"
            if len(memory_text) > 30:
                memory_text = memory_text[:27] + "..."
            
            text = self.fonts['small'].render(memory_text, True, 
                (255, 200, 100) if memory.reward > 0 else (200, 100, 100))
            surface.blit(text, (x + 10, y + i * 18))
    
    def _draw_semantic_memory(self, surface, agent, x: int, y: int):
        """Dibuja información de memoria semántica"""
        stats = agent.semantic_memory.get_statistics()
        
        # Estadísticas básicas
        info_lines = [
            f"Total Concepts: {stats['total_concepts']}",
            f"Total Relations: {stats['total_relations']}",
            f"Avg Degree: {stats['avg_degree']:.2f}",
            f"Avg Activation: {stats['avg_activation']:.2f}",
        ]
        
        for i, line in enumerate(info_lines):
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            surface.blit(text, (x, y + i * 20))
        
        y += len(info_lines) * 20 + 10
        
        # Categorías
        title = self.fonts['small'].render("Categories:", True, (200, 200, 100))
        surface.blit(title, (x, y))
        y += 20
        
        for i, (category, count) in enumerate(stats.get('categories', {}).items()):
            text = self.fonts['small'].render(f"{category}: {count}", True, (180, 180, 255))
            surface.blit(text, (x + 10, y + i * 18))
        
        y += len(stats.get('categories', {})) * 18 + 10
        
        # Conceptos más activados
        if hasattr(agent.semantic_memory, 'concepts'):
            concepts = sorted(agent.semantic_memory.concepts.items(),
                            key=lambda x: x[1]['activation'],
                            reverse=True)[:5]
            
            if concepts:
                title = self.fonts['small'].render("Most Active Concepts:", True, (200, 200, 100))
                surface.blit(title, (x, y))
                y += 20
                
                for i, (name, data) in enumerate(concepts):
                    text = self.fonts['small'].render(
                        f"{name}: {data['activation']:.2f}", 
                        True, (255, 200, 100)
                    )
                    surface.blit(text, (x + 10, y + i * 18))
    
    def _draw_working_memory(self, surface, agent, x: int, y: int):
        """Dibuja información de memoria de trabajo"""
        stats = agent.working_memory.get_statistics()
        contents = agent.working_memory.get_contents()
        
        # Estadísticas básicas
        info_lines = [
            f"Slots Used: {stats['slot_count']}/{stats['capacity']}",
            f"Avg Activation: {stats['avg_activation']:.2f}",
            f"Has Focus: {'Yes' if stats['has_focus'] else 'No'}",
            f"Attention Cycle: {stats['attention_cycle']}",
        ]
        
        for i, line in enumerate(info_lines):
            text = self.fonts['small'].render(line, True, Config.COLORS['text'])
            surface.blit(text, (x, y + i * 20))
        
        y += len(info_lines) * 20 + 10
        
        # Contenido actual
        title = self.fonts['small'].render("Current Contents:", True, (200, 200, 100))
        surface.blit(title, (x, y))
        y += 20
        
        for i, slot in enumerate(contents[:5]):  # Mostrar primeros 5
            content_type = slot['content'].get('type', 'unknown')
            importance = slot['importance']
            activation = slot['activation']
            
            text = self.fonts['small'].render(
                f"{content_type}: imp={importance:.2f}, act={activation:.2f}",
                True, (180, 180, 255)
            )
            surface.blit(text, (x + 10, y + i * 18))
    
    def _draw_learning_stats(self, surface, agent, x: int, y: int):
        """Dibuja estadísticas de aprendizaje"""
        q_stats = agent.q_learning.get_statistics()
        cur_stats = agent.curiosity_module.get_statistics()
        
        # Estadísticas Q-learning
        q_lines = [
            "Q-Learning:",
            f"  Table Size: {q_stats['q_table_size']}",
            f"  Updates: {q_stats['total_updates']}",
            f"  Success Rate: {q_stats['success_rate']:.2f}",
            f"  Convergence: {q_stats['convergence']:.2f}",
            f"  Explore/Exploit: {q_stats['exploration_count']}/{q_stats['exploitation_count']}",
        ]
        
        for i, line in enumerate(q_lines):
            color = (200, 200, 255) if i == 0 else Config.COLORS['text']
            text = self.fonts['small'].render(line, True, color)
            surface.blit(text, (x, y + i * 18))
        
        y += len(q_lines) * 18 + 10
        
        # Estadísticas curiosidad
        cur_lines = [
            "Curiosity:",
            f"  Level: {cur_stats['current_curiosity']:.2f}",
            f"  Avg Novelty: {cur_stats['avg_novelty']:.2f}",
            f"  Unique States: {cur_stats['unique_states']}",
            f"  Total Visits: {cur_stats['total_visits']}",
        ]
        
        for i, line in enumerate(cur_lines):
            color = (200, 200, 255) if i == 0 else Config.COLORS['text']
            text = self.fonts['small'].render(line, True, color)
            surface.blit(text, (x, y + i * 18))
    
    def _draw_perception_stats(self, surface, agent, x: int, y: int):
        """Dibuja estadísticas de percepción"""
        vis_stats = agent.visual_perception.get_statistics()
        int_stats = agent.interoception.get_statistics()
        
        # Estadísticas visuales
        vis_lines = [
            "Visual Perception:",
            f"  Buffer Size: {vis_stats['buffer_size']}",
            f"  FOV Radius: {vis_stats['fov_radius']}",
            f"  Resolution: {vis_stats['resolution']}",
            f"  Avg Salience: {vis_stats['avg_salience']:.2f}",
        ]
        
        for i, line in enumerate(vis_lines):
            color = (200, 200, 255) if i == 0 else Config.COLORS['text']
            text = self.fonts['small'].render(line, True, color)
            surface.blit(text, (x, y + i * 18))
        
        y += len(vis_lines) * 18 + 10
        
        # Estadísticas interoceptivas
        int_lines = [
            "Interoception:",
            f"  Valence: {int_stats['current_valence']:.2f}",
            f"  Arousal: {int_stats['current_arousal']:.2f}",
            f"  Pain: {int_stats['current_pain']:.2f}",
            f"  Comfort: {int_stats['current_comfort']:.2f}",
            f"  Critical States: {int_stats['critical_states']}",
        ]
        
        for i, line in enumerate(int_lines):
            color = (200, 200, 255) if i == 0 else Config.COLORS['text']
            text = self.fonts['small'].render(line, True, color)
            surface.blit(text, (x, y + i * 18))

    def _draw_emotion_stats(self, surface, agent, x: int, y: int):
        """Dibuja información del sistema emocional."""
        if not hasattr(agent, 'emotional_machine'):
            text = self.fonts['small'].render("No emotional system", True, Config.COLORS['text'])
            surface.blit(text, (x, y))
            return

        em = agent.emotional_machine
        state = em.state

        # Barra de intensidad
        bar_width = 200
        bar_height = 15
        intensity_width = int(bar_width * state.intensity)

        lines = [
            f"Primary Emotion: {state.primary_emotion.value.upper()}",
            f"Intensity: {state.intensity:.2f}",
            f"Valence: {state.valence:+.2f}",
            f"Arousal: {state.arousal:.2f}",
            f"Ticks since change: {state.ticks_since_change}",
            f"Exploration modifier: {em.get_exploration_modifier():.2f}",
            f"Movement modifier: {em.get_movement_modifier():.2f}",
        ]

        for i, line in enumerate(lines):
            color = (200, 200, 255) if i == 0 else Config.COLORS['text']
            text = self.fonts['small'].render(line, True, color)
            surface.blit(text, (x, y + i * 18))

        # Barra de intensidad
        bar_y = y + len(lines) * 18 + 5
        pygame.draw.rect(surface, (60, 60, 80), (x, bar_y, bar_width, bar_height), border_radius=3)
        if intensity_width > 0:
            bar_color = (
                max(0, min(255, int(255 * state.intensity))),
                max(0, min(255, int(200 * (1 - state.intensity)))),
                0
            )
            pygame.draw.rect(surface, bar_color,
                             (x, bar_y, intensity_width, bar_height), border_radius=3)

    def handle_click(self, mouse_pos, mouse_click, viewer_x=0, viewer_y=0):
        """Maneja clics en el visualizador"""
        if not mouse_click:
            return False

        # Componentes disponibles
        components = ['episodic', 'semantic', 'working', 'learning', 'perception', 'emotion']

        # Verificar clic en botones de componentes
        button_width = 120
        button_height = 25
        button_spacing = 5

        # Los botones se dibujan empezando desde viewer_x, viewer_y (después del título que ocupa 25px)
        start_x = viewer_x
        start_y = viewer_y

        for i, comp_id in enumerate(components):
            button_x = start_x + i * (button_width + button_spacing)
            button_y = start_y

            if (button_x <= mouse_pos[0] <= button_x + button_width and
                button_y <= mouse_pos[1] <= button_y + button_height):
                self.selected_component = comp_id
                return True

        return False
