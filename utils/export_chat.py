# utils/export_chat.py
"""
Script para exportar el historial de chat a formato Markdown.
"""

import json
import os
import sys

def export_to_markdown(jsonl_path, output_md_path):
    if not os.path.exists(jsonl_path):
        print(f"Error: No se encontró el archivo de log en {jsonl_path}")
        return False

    print(f"Leyendo logs de {jsonl_path}...")
    
    messages = []
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                step = json.loads(line)
                step_type = step.get('type')
                source = step.get('source')
                
                # Filtrar entradas relevantes: entradas del usuario y respuestas del modelo
                if step_type == 'USER_INPUT' and source == 'USER_EXPLICIT':
                    content = step.get('content', '')
                    messages.append(('Usuario', content))
                elif step_type == 'PLANNER_RESPONSE' and source == 'MODEL':
                    content = step.get('content', '')
                    messages.append(('Antigravity', content))
            except Exception as e:
                # Omitir líneas corruptas
                continue

    if not messages:
        print("No se encontraron mensajes del usuario o de la IA en el log.")
        return False

    print(f"Exportando {len(messages)} mensajes a {output_md_path}...")
    
    with open(output_md_path, 'w', encoding='utf-8') as out:
        out.write("# Historial de Conversación - NeuroBabySim\n\n")
        out.write(f"Generado automáticamente el: {os.popen('date').read().strip()}\n\n---\n\n")
        
        for role, text in messages:
            out.write(f"### 👤 {role}\n\n")
            # Para evitar romper el formato si hay markdown anidado, lo escribimos tal cual
            out.write(f"{text.strip()}\n\n")
            out.write("---\n\n")
            
    print("Exportación completada con éxito.")
    return True

if __name__ == '__main__':
    log_path = "/home/nano/.gemini/antigravity/brain/c9c63b5f-b10d-4adb-937b-0ff20294dad7/.system_generated/logs/transcript.jsonl"
    out_path = "/home/nano/Documentos/NeuroBabySim/doc/historial_conversacion.md"
    
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
        
    export_to_markdown(log_path, out_path)
