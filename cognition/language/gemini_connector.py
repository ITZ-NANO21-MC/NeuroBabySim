# cognition/language/gemini_connector.py

import json
import threading
import requests
import time

class GeminiCaregiverConnector:
    """Conector asincrono para la API de Gemini (Free Tier) para la generacion de lenguaje."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        # Usamos gemini-flash-latest ya que 1.5 fue deprecado en tu API
        self.endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={self.api_key}"
        self.last_request_time = 0
        self.cooldown_seconds = 6.0  # Limitar a ~10 requests por minuto (limite gratuito es 15 RPM)

    def request_speech_async(self, context_str: str, callback):
        """Hace la petición a Gemini en un hilo separado para no bloquear la simulación."""
        if not self.api_key:
            # Sin credenciales configuradas: respuesta por defecto, sin peticiones a la API.
            callback("Toma, bebe")
            return

        current_time = time.time()
        # Prevenir el error 429 Too Many Requests (Rate limit)
        if current_time - self.last_request_time < self.cooldown_seconds:
            return # Estamos en cooldown, no hacer spam a la API
            
        self.last_request_time = current_time
        
        thread = threading.Thread(target=self._request_speech_sync, args=(context_str, callback))
        thread.daemon = True
        thread.start()

    def _request_speech_sync(self, context_str: str, callback):
        """Ejecución sincrona de la petición HTTP."""
        prompt = (
            "Eres un cuidador hablándole a un bebé en una simulación. "
            f"Contexto: {context_str}. "
            "Genera UNA frase corta (máximo 4 palabras) en español que dirías. Sin comillas ni explicaciones."
        )

        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ]
        }

        headers = {
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(self.endpoint, headers=headers, json=payload, timeout=5)
            response.raise_for_status()
            data = response.json()

            # Extraer el texto de la respuesta de Gemini
            text_response = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            clean_text = text_response.strip().replace('"', '').replace('\n', ' ')
            
            if clean_text:
                callback(clean_text)
            else:
                callback("Toma, bebe") # Fallback
                
        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json()
            except:
                error_msg = e.response.text
            print(f"[Gemini Error] Falló HTTP {e.response.status_code}: {error_msg}")
            callback("Toma, bebe")
        except Exception as e:
            print(f"[Gemini Error] Falló la petición a la API: {e}")
            callback("Toma, bebe")
