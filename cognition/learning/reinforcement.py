# cognition/learning/reinforcement.py
import numpy as np
from collections import defaultdict
import random
from typing import Dict, List, Tuple, Optional
import math

class QLearning:
    """Implementación de Q-learning para aprendizaje por refuerzo"""
    
    def __init__(self, state_size: int, action_space: List[str],
                 learning_rate: float = 0.1, discount_factor: float = 0.95,
                 exploration_rate: float = 0.3):
        self.state_size = state_size
        self.action_space = action_space
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.initial_exploration_rate = exploration_rate
        self.exploration_rate = exploration_rate
        
        # Parámetros para decaimiento de exploración
        self.exploration_decay_rate = 0.9995  # Decae 0.05% por actualización
        self.min_exploration_rate = 0.10  # C3.5: AUMENTADO de 0.05 a 0.10 — más exploración

        # Tabla Q: estado -> acción -> valor Q
        self.q_table = defaultdict(lambda: np.zeros(len(action_space)))

        # Estadísticas de aprendizaje
        self.learning_stats = {
            'updates': 0,
            'explorations': 0,
            'exploitations': 0,
            'total_reward': 0.0,
            'recent_rewards': [],
            'convergence': 0.0
        }

        # Memoria de experiencias recientes para replay
        self.recent_experiences = []
        self.max_experiences = 1000

        # C3.7: Tracking para reset de Q-table cuando success_rate bajo prolongado
        self.low_success_ticks = 0  # Cuántas actualizaciones consecutivas con success < 20%
        self.low_success_threshold = 500  # Resetear después de 500 updates con success < 20%
        
    def choose_action(self, state: Tuple, use_epsilon: bool = True) -> Tuple[int, str, bool]:
        """Elige una acción usando política epsilon-greedy"""
        state_key = self._state_to_key(state)
        
        # Inicializar si es un estado nuevo
        if state_key not in self.q_table:
            self.q_table[state_key] = np.random.uniform(-0.1, 0.1, len(self.action_space))
        
        # Decisión: explorar o explotar
        if use_epsilon and random.random() < self.exploration_rate:
            # Exploración: acción aleatoria
            action_idx = random.randint(0, len(self.action_space) - 1)
            is_exploration = True
            self.learning_stats['explorations'] += 1
        else:
            # Explotación: mejor acción según Q-table
            action_idx = np.argmax(self.q_table[state_key])
            is_exploration = False
            self.learning_stats['exploitations'] += 1
        
        return action_idx, self.action_space[action_idx], is_exploration
    
    def learn(self, state: Tuple, action_idx: int,
              reward: float, next_state: Tuple, done: bool):
        """Actualiza la Q-table usando la ecuación de Bellman"""
        state_key = self._state_to_key(state)
        next_state_key = self._state_to_key(next_state)

        # Inicializar estados nuevos
        if state_key not in self.q_table:
            self.q_table[state_key] = np.random.uniform(-0.1, 0.1, len(self.action_space))
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = np.random.uniform(-0.1, 0.1, len(self.action_space))

        # Q-learning update
        current_q = self.q_table[state_key][action_idx]

        if done:
            target = reward
        else:
            target = reward + self.discount_factor * np.max(self.q_table[next_state_key])

        # Actualizar valor Q
        new_q = current_q + self.learning_rate * (target - current_q)
        self.q_table[state_key][action_idx] = new_q

        # Actualizar estadísticas
        self.learning_stats['updates'] += 1
        self.learning_stats['total_reward'] += reward

        # Guardar experiencia para replay
        experience = (state, action_idx, reward, next_state, done)
        self.recent_experiences.append(experience)
        if len(self.recent_experiences) > self.max_experiences:
            self.recent_experiences.pop(0)

        # Aplicar decaimiento a la tasa de exploración
        self._decay_exploration_rate()

        # C3.7: Verificar si necesita reset de Q-table por success rate bajo prolongado
        self._check_and_reset_q_table()

        # Calcular convergencia (variación en valores Q)
        self._update_convergence()

        return new_q - current_q  # Delta Q

    def _decay_exploration_rate(self):
        """Aplica decaimiento exponencial a la tasa de exploración"""
        self.exploration_rate = max(
            self.min_exploration_rate,
            self.exploration_rate * self.exploration_decay_rate
        )

    def _check_and_reset_q_table(self):
        """C3.7: Reset Q-table si success_rate < 20% por 500+ updates consecutivos."""
        # Calcular success rate reciente (últimos 200 experiences)
        recent = self.recent_experiences[-200:]
        if len(recent) < 100:
            return  # No suficientes datos aún

        success_rate = sum(1 for exp in recent if exp[2] > 0) / len(recent)

        if success_rate < 0.20:
            self.low_success_ticks += 1
            if self.low_success_ticks >= self.low_success_threshold:
                print(f"[Q-Learning] Resetting Q-table after {self.low_success_ticks} updates with success_rate={success_rate:.2f}")
                self.reset_q_table()
                self.low_success_ticks = 0
        else:
            # Reset counter si el success rate mejora
            if self.low_success_ticks > 0:
                self.low_success_ticks = max(0, self.low_success_ticks - 10)

    def reset_q_table(self):
        """Resetea la Q-table a valores aleatorios pequeños y restaura exploration_rate."""
        # Resetear todos los valores Q a aleatorios pequeños
        for state_key in self.q_table:
            self.q_table[state_key] = np.random.uniform(-0.1, 0.1, len(self.action_space))

        # Restaurar exploration_rate a nivel inicial para re-explorar
        self.exploration_rate = self.initial_exploration_rate

        # Limpiar experiencias recientes para evitar sesgo
        self.recent_experiences.clear()

        print(f"[Q-Learning] Q-table reset complete. Exploration rate restored to {self.exploration_rate:.2f}")
    
    def experience_replay(self, batch_size: int = 32):
        """Replay de experiencias pasadas para mejorar aprendizaje"""
        if len(self.recent_experiences) < batch_size:
            return 0
        
        # Muestrear experiencias aleatorias
        batch = random.sample(self.recent_experiences, batch_size)
        total_delta = 0
        
        for state, action_idx, reward, next_state, done in batch:
            delta = self.learn(state, action_idx, reward, next_state, done)
            total_delta += abs(delta)
        
        return total_delta / batch_size
    
    def _state_to_key(self, state: Tuple) -> str:
        """Convierte un estado a clave hashable para la Q-table"""
        # Para estados simples, usar tupla
        if isinstance(state, (tuple, list)):
            # Discretizar valores continuos
            discretized = []
            for val in state:
                if isinstance(val, (int, np.integer)):
                    discretized.append(val)
                elif isinstance(val, float):
                    # Discretizar en bins de 0.1
                    discretized.append(round(val * 10) / 10)
                else:
                    discretized.append(str(val))
            return str(tuple(discretized))
        else:
            return str(state)
    
    def _update_convergence(self):
        """Actualiza métrica de convergencia"""
        if self.learning_stats['updates'] < 100:
            self.learning_stats['convergence'] = 0.0
            return
        
        # Calcular variación en valores Q recientes
        recent_q_values = []
        for state_key in list(self.q_table.keys())[-100:]:
            recent_q_values.extend(self.q_table[state_key])
        
        if len(recent_q_values) > 0:
            # Desviación estándar normalizada
            std = np.std(recent_q_values)
            mean = np.mean(np.abs(recent_q_values))
            if mean > 0:
                self.learning_stats['convergence'] = 1.0 / (1.0 + std / mean)
            else:
                self.learning_stats['convergence'] = 0.0
    
    def get_best_action(self, state: Tuple) -> Tuple[int, str, float]:
        """Obtiene la mejor acción para un estado dado"""
        state_key = self._state_to_key(state)
        
        if state_key not in self.q_table:
            return -1, "unknown", 0.0
        
        action_idx = np.argmax(self.q_table[state_key])
        q_value = self.q_table[state_key][action_idx]
        
        return action_idx, self.action_space[action_idx], q_value
    
    def get_state_value(self, state: Tuple) -> float:
        """Obtiene el valor V(s) = max_a Q(s,a)"""
        state_key = self._state_to_key(state)
        
        if state_key not in self.q_table:
            return 0.0
        
        return np.max(self.q_table[state_key])
    
    def get_policy(self) -> Dict[str, List[str]]:
        """Obtiene la política aprendida (estado -> mejor acción)"""
        policy = {}
        
        for state_key, q_values in self.q_table.items():
            best_action_idx = np.argmax(q_values)
            best_action = self.action_space[best_action_idx]
            
            if best_action not in policy:
                policy[best_action] = []
            policy[best_action].append(state_key)
        
        return policy
    
    def get_statistics(self) -> Dict:
        """Devuelve estadísticas de aprendizaje"""
        # Calcular tasa de éxito reciente
        recent_rewards = [exp[2] for exp in self.recent_experiences[-100:]]
        success_rate = sum(1 for r in recent_rewards if r > 0) / len(recent_rewards) if recent_rewards else 0

        return {
            'q_table_size': len(self.q_table),
            'total_updates': self.learning_stats['updates'],
            'exploration_rate': self.exploration_rate,
            'initial_exploration_rate': self.initial_exploration_rate,
            'min_exploration_rate': self.min_exploration_rate,
            'exploration_count': self.learning_stats['explorations'],
            'exploitation_count': self.learning_stats['exploitations'],
            'total_reward': self.learning_stats['total_reward'],
            'avg_recent_reward': np.mean(recent_rewards) if recent_rewards else 0,
            'convergence': self.learning_stats['convergence'],
            'success_rate': success_rate,
            'experience_buffer_size': len(self.recent_experiences)
        }
    
    def save(self, filepath: str):
        """Guarda la Q-table a disco"""
        import pickle
        with open(filepath, 'wb') as f:
            pickle.dump({
                'q_table': dict(self.q_table),
                'learning_stats': self.learning_stats,
                'action_space': self.action_space
            }, f)
    
    def load(self, filepath: str):
        """Carga la Q-table desde disco"""
        import pickle
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.q_table = defaultdict(lambda: np.zeros(len(self.action_space)), data['q_table'])
            self.learning_stats = data['learning_stats']