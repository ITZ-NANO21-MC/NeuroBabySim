# cognition/language/gemini_connector.py

import json
import threading
import requests

class GeminiCaregiverConnector:
    """Conector asincrono para la API de Gemini (Free Tier) para la generacion de lenguaje."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"

    def request_speech_async(self, context_str: str, callback):
        """Hace la petición a Gemini en un hilo separado para no bloquear la simulación."""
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
                
        except Exception as e:
            print(f"[Gemini Error] Falló la petición a la API: {e}")
            # Fallback seguro en caso de error (sin internet, rate limit, etc.)
            callback("Toma, bebe")
