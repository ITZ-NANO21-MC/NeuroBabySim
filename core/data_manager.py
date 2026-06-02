# core/data_manager.py
import json
import pickle
import sqlite3
import os
from typing import Dict, List, Any, Optional

class DataManager:
    """
    Motor de Persistencia para NeuroBabySim.
    Maneja 3 capas de almacenamiento:
    1. JSON: Para variables biológicas simples (estado del agente).
    2. Pickle: Para estructuras matemáticas (Q-tables, grafos de NetworkX).
    3. SQLite: Para grandes volúmenes de memorias episódicas (eventos).
    """
    def __init__(self, save_dir: str = "saves", db_name: str = "memory.db"):
        self.save_dir = save_dir
        os.makedirs(self.save_dir, exist_ok=True)
        self.db_path = os.path.join(self.save_dir, db_name)
        self._init_db()

    def _init_db(self):
        """Inicializa la base de datos masiva para eventos episódicos."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS episodic_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                tick INTEGER,
                event_type TEXT,
                object_id TEXT,
                location_x REAL,
                location_y REAL,
                emotion_context TEXT,
                reward REAL
            )
        ''')
        # Índice para búsquedas rápidas por agente y tick
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_agent_tick ON episodic_events(agent_id, tick)')
        conn.commit()
        conn.close()

    def save_state_json(self, agent_id: str, state_dict: Dict[str, Any]):
        """Guarda estado biológico y básico (JSON)."""
        filepath = os.path.join(self.save_dir, f"{agent_id}_state.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(state_dict, f, indent=4)

    def load_state_json(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Carga estado biológico y básico (JSON)."""
        filepath = os.path.join(self.save_dir, f"{agent_id}_state.json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def save_brain_pickle(self, agent_id: str, brain_dict: Dict[str, Any]):
        """Guarda estructuras complejas: Q-table, grafos semánticos (Pickle)."""
        filepath = os.path.join(self.save_dir, f"{agent_id}_brain.pkl")
        with open(filepath, 'wb') as f:
            pickle.dump(brain_dict, f)

    def load_brain_pickle(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Carga estructuras complejas (Pickle)."""
        filepath = os.path.join(self.save_dir, f"{agent_id}_brain.pkl")
        if os.path.exists(filepath):
            try:
                with open(filepath, 'rb') as f:
                    return pickle.load(f)
            except (EOFError, pickle.UnpicklingError, Exception) as e:
                print(f"[DataManager] Archivo pickle corrupto para '{agent_id}': {e}. Eliminando archivo dañado.")
                os.remove(filepath)
        return None

    def save_episodic_events_batch(self, agent_id: str, events: List[Any]):
        """Inserta eventos episódicos masivos en SQLite de forma eficiente."""
        if not events:
            return
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        records = []
        for e in events:
            # Extraer atributos manejando diccionarios o dataclasses/objetos
            tick = getattr(e, 'tick', e.get('tick', 0)) if isinstance(e, dict) else getattr(e, 'tick', 0)
            
            if isinstance(e, dict):
                event_type = e.get('action', e.get('type', 'unknown'))
            else:
                event_type = getattr(e, 'action', getattr(e, 'type', 'unknown'))
                
            obj_id = getattr(e, 'object_id', e.get('object_id', None)) if isinstance(e, dict) else getattr(e, 'object_id', None)
            
            # Ubicación
            loc = getattr(e, 'location', e.get('location', None)) if isinstance(e, dict) else getattr(e, 'location', None)
            loc_x = loc[0] if loc and isinstance(loc, (list, tuple)) and len(loc) >= 2 else None
            loc_y = loc[1] if loc and isinstance(loc, (list, tuple)) and len(loc) >= 2 else None
            
            emotion = str(getattr(e, 'emotion_context', e.get('emotion_context', ''))) if isinstance(e, dict) else str(getattr(e, 'emotion_context', ''))
            reward = getattr(e, 'reward', e.get('reward', 0.0)) if isinstance(e, dict) else getattr(e, 'reward', 0.0)
            
            records.append((agent_id, tick, event_type, obj_id, loc_x, loc_y, emotion, reward))
            
        cursor.executemany('''
            INSERT INTO episodic_events 
            (agent_id, tick, event_type, object_id, location_x, location_y, emotion_context, reward)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', records)
        conn.commit()
        conn.close()

    def load_episodic_events(self, agent_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Carga el historial reciente de memoria episódica desde SQLite."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM episodic_events 
            WHERE agent_id = ? 
            ORDER BY tick ASC LIMIT ?
        ''', (agent_id, limit))
        rows = cursor.fetchall()
        conn.close()
        
        events = []
        for row in rows:
            events.append({
                'tick': row['tick'],
                'type': row['event_type'],
                'object_id': row['object_id'],
                'location': (row['location_x'], row['location_y']) if row['location_x'] is not None else None,
                'emotion_context': row['emotion_context'],
                'reward': row['reward']
            })
        return events
        
    def clear_all_saves(self):
        """Elimina todos los datos persistentes (Útil para tests)."""
        for filename in os.listdir(self.save_dir):
            filepath = os.path.join(self.save_dir, filename)
            try:
                if os.path.isfile(filepath):
                    os.unlink(filepath)
            except Exception as e:
                pass
        self._init_db()  # Recrear la DB vacía
