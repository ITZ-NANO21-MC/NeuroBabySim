# ui/dashboard/app.py
"""Servidor web Flask para el Dashboard Cognitivo Interactivo"""

import threading
from flask import Flask, jsonify, render_template

app = Flask(__name__)
baby_agent_ref = None  # Referencia global al agente

def set_baby_agent(baby):
    """Establece la referencia global al agente."""
    global baby_agent_ref
    baby_agent_ref = baby

def start_dashboard_server(baby, port=5000):
    """Inicia el servidor Flask en un hilo en segundo plano."""
    set_baby_agent(baby)
    
    def run():
        # use_reloader=False es crucial al correr en un hilo secundario
        app.run(debug=False, host='0.0.0.0', port=port, use_reloader=False)
    
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    print(f"[Dashboard] Servidor web iniciado en http://localhost:{port}")
    return thread

@app.route('/')
def index():
    """Sirve la página principal del dashboard."""
    return render_template('index.html')

@app.route('/api/state')
def api_state():
    """Endpoint REST que retorna el estado cognitivo real del agente."""
    if baby_agent_ref is None:
        return jsonify({"error": "Agente no conectado"}), 503
        
    # Extraer Tabla Q real
    q_table_data = []
    if hasattr(baby_agent_ref, 'q_learning') and hasattr(baby_agent_ref.q_learning, 'q_table'):
        q_table = baby_agent_ref.q_learning.q_table
        action_names = getattr(baby_agent_ref.q_learning, 'action_space', [])
        
        # Ordenar por el valor Q máximo para mostrar los más relevantes primero
        sorted_states = sorted(
            q_table.items(), 
            key=lambda x: float(max(x[1])) if len(x[1]) > 0 else 0.0, 
            reverse=True
        )
        
        for state_tuple, q_values in sorted_states[:50]: # Límite de 50 para no saturar la UI
            state_str = str(state_tuple)
            
            action_dict = {}
            for i, name in enumerate(action_names):
                if i < len(q_values):
                    action_dict[name] = float(q_values[i])
                    
            q_table_data.append({
                'estado': state_str,
                'descripcion': f'Estado Q ({len(action_names)} acciones)',
                'valores': [round(float(v), 4) for v in q_values],
                'acciones': action_names,
                'mejor_accion': max(action_dict, key=action_dict.get) if action_dict else "Ninguna",
                'max_q': round(float(max(q_values)), 4) if len(q_values) > 0 else 0.0
            })

    # Extraer Grafo Semántico real
    grafo = {'nodos': [], 'aristas': []}
    if hasattr(baby_agent_ref, 'semantic_memory') and hasattr(baby_agent_ref.semantic_memory, 'graph'):
        nx_graph = baby_agent_ref.semantic_memory.graph
        for node, data in nx_graph.nodes(data=True):
            grafo['nodos'].append({
                'id': str(node),
                'propiedades': {k: str(v) for k, v in data.items() if k != 'activation'},
                'activacion': data.get('activation', 0.5)
            })
        for u, v, data in nx_graph.edges(data=True):
            grafo['aristas'].append({
                'origen': str(u),
                'destino': str(v),
                'relacion': data.get('relation', 'associated'),
                'fuerza': data.get('weight', 0.5)
            })

    metricas = {
        'total_entradas_q': len(baby_agent_ref.learning_system.q_table) if hasattr(baby_agent_ref, 'learning_system') else 0,
        'total_conceptos': len(grafo['nodos']),
        'total_relaciones': len(grafo['aristas']),
        'tick': getattr(baby_agent_ref, 'age', 0),
        'hunger': getattr(baby_agent_ref, 'hunger', 0.0),
        'energy': getattr(baby_agent_ref, 'energy', 0.0)
    }

    return jsonify({
        'q_table': q_table_data,
        'grafo_semantico': grafo,
        'metricas': metricas
    })
