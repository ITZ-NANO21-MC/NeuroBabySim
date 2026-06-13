# Instrucciones para OpenCode

## Objetivo
Implementar la "Adquisición de Lenguaje Híbrido" integrando la API de Gemini para que el CaregiverAgent genere lenguaje natural basado en el contexto.

## Tarea 1: Crear `cognition/language/gemini_connector.py`
Crea este nuevo archivo con una clase `GeminiCaregiverConnector`.
- Usa la librería estándar `requests`.
- Endpoint: `https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=REDACTED`
- El método principal `request_speech_async(context_str, callback)` debe lanzar un `threading.Thread` para no bloquear Pygame.
- Dentro del hilo, construye el JSON:
  `{"contents": [{"parts": [{"text": "Eres un cuidador hablando a un bebe. Contexto: " + context_str + ". Genera UNA frase corta (max 4 palabras) en espanol que dirias. Sin comillas ni explicaciones."}]}]}`
- Extrae la respuesta de `response.json()['candidates'][0]['content']['parts'][0]['text']`.
- Si hay una excepción HTTP, el except debe llamar al `callback("Mira esto")`.
- Una vez obtenida la respuesta, limpia espacios/saltos de línea y llama a `callback(texto)`.

## Tarea 2: Modificar `agents/caregiver_agent.py`
- Importa: `from cognition.language.gemini_connector import GeminiCaregiverConnector`
- En el `__init__`, inicializa: `self.gemini_connector = GeminiCaregiverConnector()`
- Localiza la sección "Sprint 9: Producir lenguaje".
- Reemplaza el bloque if duro de `speech_text = "go food"` por:
  Si `success and np.random.random() < 0.2`:
    Crea el contexto, ej: `context = f"El cuidador hace la accion {action_taken}. El bebe cercano puede tener hambre."`
    Crea una función callback:
    `def on_speech_ready(text):`
        `self.communication_system.emit(SignalType.SPEECH, current_tick=0, text=text)`
    `self.gemini_connector.request_speech_async(context, on_speech_ready)`

## Restricciones
1. Comentarios en español.
2. Indentación de 4 espacios.
3. No rompas nada existente en `caregiver_agent.py`.
4. NO uses `sudo` ni intentes instalar dependencias globales. Usa solo librerías estándar o las ya instaladas en el entorno virtual (`requests` ya está).
