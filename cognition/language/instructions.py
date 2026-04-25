# cognition/language/instructions.py
"""InstructionComprehension: Traduce frases analizadas a objetivos ejecutables."""

from typing import Optional, Dict, Any
from cognition.language.grammar import Sentence, GrammarEngine

class InstructionComprehension:
    """Interpreta oraciones y extrae intenciones u objetivos."""
    
    def __init__(self, grammar: GrammarEngine):
        self.grammar = grammar
        
    def comprehend(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Analiza el texto y retorna un diccionario con la intención si se entiende.
        Ejemplo: "go to bed" -> {'intent': 'navigate', 'target': 'bed'}
        """
        sentence = self.grammar.parse(text)
        
        if not sentence.is_valid():
            return None
            
        verb = sentence.verb
        obj = sentence.object
        
        # Mapeo básico de intenciones
        if verb == 'go' or verb == 'come':
            if obj:
                meaning = self.grammar.vocabulary.get_meaning(obj)
                return {'intent': 'navigate', 'target': meaning}
            elif sentence.modifier in ['here', 'near']:
                return {'intent': 'approach_speaker'}
                
        elif verb == 'eat' or verb == 'drink' or verb == 'sleep' or verb == 'rest':
            # Verbos que son acciones directas
            return {'intent': 'action', 'action': verb}
            
        elif verb == 'stop':
            return {'intent': 'stop'}
            
        elif verb == 'see':
            if obj:
                meaning = self.grammar.vocabulary.get_meaning(obj)
                return {'intent': 'look_at', 'target': meaning}
                
        return None
