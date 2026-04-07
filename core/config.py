# core/config.py
import pygame

class Config:
    """Configuración centralizada del sistema"""
    
    # Ventana y renderizado
    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 700
    WORLD_WIDTH = 800
    WORLD_HEIGHT = 600
    GRID_SIZE = 20
    TICK_RATE = 30  # FPS objetivo
    
    # Colores
    COLORS = {
        'background': (25, 25, 40),
        'panel': (40, 40, 60),
        'text': (220, 220, 220),
        'grid': (60, 60, 80),
        'agent': (100, 200, 255),
        'apple': (255, 50, 50),
        'fire': (255, 150, 50),
        'bed': (139, 69, 19),
        'water': (50, 150, 255),
    }
    
    # Agente
    AGENT_SIZE = 15
    AGENT_START_POSITION = (400, 300)
    AGENT_START_ENERGY = 100
    AGENT_START_HUNGER = 30  # Empezar con hambre moderada
    AGENT_METABOLISM = 0.02  # Energía perdida por tick (REDUCIDO de 0.05 → 0.03 → 0.02)
    AGENT_HUNGER_RATE = 0.05  # Hambre ganada por tick (REDUCIDO de 0.15 → 0.08 → 0.05)
    AGENT_MOVE_COST = 0.003  # Energía para moverse (REDUCIDO de 0.01 → 0.005 → 0.003)
    AGENT_SPEED = 2.5
    
    # Objetos del mundo
    OBJECT_ENERGY_VALUES = {
        'apple': 40,   # AUMENTADO de 30 a 40 — más energía por comida
        'water': 20,   # AUMENTADO de 15 a 20 — más hidratación
    }
    
    # UI
    FONT_SIZE_SMALL = 14
    FONT_SIZE_MEDIUM = 18
    FONT_SIZE_LARGE = 24
    
    # Tiempo
    DAY_LENGTH = 10000  # Ticks para un día completo
    DAY_COLOR = (200, 230, 255)
    NIGHT_COLOR = (30, 30, 60)
    
    @classmethod
    def init_pygame(cls):
        """Inicializa PyGame y devuelve configuración de fuentes"""
        pygame.init()
        fonts = {
            'small': pygame.font.SysFont('Arial', cls.FONT_SIZE_SMALL),
            'medium': pygame.font.SysFont('Arial', cls.FONT_SIZE_MEDIUM),
            'large': pygame.font.SysFont('Arial', cls.FONT_SIZE_LARGE, bold=True)
        }
        return fonts
