# agents/baby_agent.py
import random
import numpy as np
from core.config import Config
from core.constants import ActionType, AgentState
from agents.base_agent import BaseAgent

class BabyAgent(BaseAgent):
    """Agente bebé con comportamiento aleatorio inicial"""
    
    def __init__(self, x, y, name="Baby"):
        super().__init__(x, y, name)
        
        # Comportamiento aleatorio inicial
        self.action_weights = {
            ActionType.MOVE_UP: 1.0,
            ActionType.MOVE_DOWN: 1.0,
            ActionType.MOVE_LEFT: 1.0,
            ActionType.MOVE_RIGHT: 1.0,
            ActionType.EAT: 0.5,     # Menos probable al inicio
            ActionType.DRINK: 0.3,
            ActionType.REST: 0.2,
            ActionType.CRY: 0.8,     # Reflejo innato
            ActionType.EXPLORE: 1.5,  # Alta curiosidad inicial
        }
        
        # Memoria simple para aprendizaje futuro
        self.last_actions = []
        self.action_history_size = 50
        
    def choose_action(self):
        """Elige una acción basada en pesos aleatorios"""
        # Ajustar pesos basado en estado interno
        adjusted_weights = self._adjust_weights_by_state()
        
        # Seleccionar acción aleatoriamente
        actions = list(adjusted_weights.keys())
        weights = list(adjusted_weights.values())
        
        # Normalizar pesos
        total_weight = sum(weights)
        if total_weight > 0:
            normalized_weights = [w / total_weight for w in weights]
            chosen_action = np.random.choice(actions, p=normalized_weights)
        else:
            chosen_action = random.choice(actions)
        
        # Guardar en historial
        self.last_actions.append(chosen_action)
        if len(self.last_actions) > self.action_history_size:
            self.last_actions.pop(0)
        
        return chosen_action
    
    def _adjust_weights_by_state(self):
        """Ajusta los pesos de acción basado en el estado interno"""
        weights = self.action_weights.copy()
        
        # Ajustar basado en hambre
        if self.hunger > 70:
            weights[ActionType.EAT] *= 3.0
            weights[ActionType.DRINK] *= 2.0
        elif self.hunger > 40:
            weights[ActionType.EAT] *= 1.5
        
        # Ajustar basado en energía
        if self.energy < 30:
            weights[ActionType.REST] *= 2.5
            # Reducir movimiento cuando cansado
            for move_action in [ActionType.MOVE_UP, ActionType.MOVE_DOWN, 
                               ActionType.MOVE_LEFT, ActionType.MOVE_RIGHT]:
                weights[move_action] *= 0.5
        
        # Si está muriendo, llorar más
        if self.state == AgentState.STARVING or self.energy < 20:
            weights[ActionType.CRY] *= 2.0
        
        return weights
    
    def execute_action(self, action, world):
        """Ejecuta la acción elegida en el mundo"""
        result_msg = ""
        
        if action == ActionType.MOVE_UP:
            success = self.move(0, -Config.AGENT_SPEED, world)
            result_msg = "Moving up" if success else "Blocked moving up"
            
        elif action == ActionType.MOVE_DOWN:
            success = self.move(0, Config.AGENT_SPEED, world)
            result_msg = "Moving down" if success else "Blocked moving down"
            
        elif action == ActionType.MOVE_LEFT:
            success = self.move(-Config.AGENT_SPEED, 0, world)
            result_msg = "Moving left" if success else "Blocked moving left"
            
        elif action == ActionType.MOVE_RIGHT:
            success = self.move(Config.AGENT_SPEED, 0, world)
            result_msg = "Moving right" if success else "Blocked moving right"
            
        elif action == ActionType.EAT:
            success, msg = self.eat(world)
            result_msg = msg
            
        elif action == ActionType.DRINK:
            success, msg = self.drink(world)
            result_msg = msg
            
        elif action == ActionType.REST:
            success, msg = self.rest(world)
            result_msg = msg
            
        elif action == ActionType.CRY:
            success, msg = self.cry()
            result_msg = msg
            
        elif action == ActionType.EXPLORE:
            # Explorar: movimiento aleatorio
            dx = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            dy = random.uniform(-Config.AGENT_SPEED, Config.AGENT_SPEED)
            success = self.move(dx, dy, world)
            result_msg = f"Exploring ({dx:.1f}, {dy:.1f})"
        
        else:
            success = False
            result_msg = f"Unknown action: {action}"
        
        return success, result_msg
    
    def update(self, world):
        """Actualiza el agente: elige y ejecuta una acción"""
        if self.state == AgentState.DEAD:
            return False, "Agent is dead"
        
        # Actualizar estado interno
        self.update_internal_state()
        
        # Elegir acción
        action = self.choose_action()
        
        # Ejecutar acción
        success, msg = self.execute_action(action, world)
        
        # Ajustar pesos basado en resultado (aprendizaje simple)
        if success and "Ate" in msg:
            # Reforzar acción de comer
            self.action_weights[ActionType.EAT] = min(5.0, 
                self.action_weights[ActionType.EAT] * 1.1)
        
        return True, f"{action.value}: {msg}"