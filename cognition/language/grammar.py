# cognition/language/grammar.py
"""GrammarEngine: Analiza y construye frases simples (SVO)."""

from typing import Dict, List, Optional, Any
from cognition.language.vocabulary import Vocabulary, WordCategory

class Sentence:
    """Representación estructural de una frase analizada."""
    def __init__(self, raw_text: str, subject: Optional[str] = None, 
                 verb: Optional[str] = None, obj: Optional[str] = None,
                 modifier: Optional[str] = None):
        self.raw_text = raw_text
        self.subject = subject
        self.verb = verb
        self.object = obj
        self.modifier = modifier  # Adjetivo u otra modificación

    def is_valid(self) -> bool:
        """Una frase mínima válida requiere un verbo."""
        return self.verb is not None
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            'text': self.raw_text,
            'subject': self.subject,
            'verb': self.verb,
            'object': self.object,
            'modifier': self.modifier
        }


class GrammarEngine:
    """Motor gramatical SVO básico."""
    
    def __init__(self, vocabulary: Vocabulary):
        self.vocabulary = vocabulary
        
    def parse(self, text: str) -> Sentence:
        """Analiza un texto simple y extrae su estructura SVO."""
        # Limpiar texto
        clean_text = text.lower().strip()
        words = clean_text.replace('.', '').replace('!', '').replace('?', '').split()
        
        subject = None
        verb = None
        obj = None
        modifier = None
        
        # Análisis rudimentario (escaneo lineal buscando la primera ocurrencia de cada tipo)
        for word in words:
            if not self.vocabulary.knows_word(word):
                continue
                
            cat = self.vocabulary.get_category(word)
            
            if cat == WordCategory.PRONOUN and subject is None and verb is None:
                subject = word
            elif cat == WordCategory.NOUN:
                if verb is None and subject is None:
                    subject = word
                elif obj is None:
                    obj = word
            elif cat == WordCategory.VERB and verb is None:
                verb = word
            elif cat == WordCategory.ADJECTIVE and modifier is None:
                modifier = word
                
        return Sentence(clean_text, subject, verb, obj, modifier)

    def generate(self, subject: Optional[str] = None, verb: Optional[str] = None, 
                 obj: Optional[str] = None, modifier: Optional[str] = None) -> str:
        """Construye una frase SVO básica."""
        parts = []
        if subject: parts.append(subject)
        if verb: parts.append(verb)
        if obj: parts.append(obj)
        if modifier: parts.append(modifier)
        
        if not parts:
            return ""
            
        sentence = " ".join(parts)
        return sentence.capitalize() + "."
