# cognition/language/vocabulary.py
"""Vocabulary: Diccionario de palabras conocidas por el agente."""

from typing import Dict, List, Set, Optional

class WordCategory:
    NOUN = "noun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    PRONOUN = "pronoun"

class Vocabulary:
    """Gestiona las palabras conocidas por el agente."""

    def __init__(self):
        # Base vocabulary. Para el baby empezará vacío o casi vacío, 
        # pero el cuidador lo tiene completo.
        self.words: Dict[str, str] = {} # word -> category
        
        # Opcional: asociaciones semánticas
        self.word_meanings: Dict[str, str] = {} # word -> concept/object
        
    def add_word(self, word: str, category: str, meaning: Optional[str] = None):
        """Añade una palabra al vocabulario."""
        self.words[word] = category
        if meaning:
            self.word_meanings[word] = meaning
            
    def knows_word(self, word: str) -> bool:
        """Verifica si el agente conoce una palabra."""
        return word in self.words
        
    def get_category(self, word: str) -> Optional[str]:
        """Obtiene la categoría gramatical de una palabra."""
        return self.words.get(word)

    def get_meaning(self, word: str) -> Optional[str]:
        """Obtiene el concepto asociado a una palabra."""
        return self.word_meanings.get(word)
        
    def get_words_by_category(self, category: str) -> List[str]:
        """Devuelve todas las palabras de una categoría específica."""
        return [w for w, c in self.words.items() if c == category]
        
    @staticmethod
    def create_full_vocabulary() -> 'Vocabulary':
        """Crea un vocabulario completo (para el Caregiver)."""
        v = Vocabulary()
        
        # Nouns
        nouns = {
            'apple': 'apple', 'food': 'apple', 
            'water': 'water', 'drink': 'water',
            'bed': 'bed', 'sleep': 'bed',
            'fire': 'fire', 'danger': 'fire',
            'tree': 'tree', 'rock': 'rock',
            'baby': 'baby', 'caregiver': 'caregiver'
        }
        for w, m in nouns.items():
            v.add_word(w, WordCategory.NOUN, m)
            
        # Verbs
        verbs = ['eat', 'drink', 'rest', 'go', 'see', 'want', 'come', 'stop']
        for w in verbs:
            v.add_word(w, WordCategory.VERB, w)
            
        # Adjectives
        adjectives = ['good', 'bad', 'hot', 'cold', 'near', 'far', 'hungry', 'tired']
        for w in adjectives:
            v.add_word(w, WordCategory.ADJECTIVE, w)
            
        # Pronouns
        pronouns = ['i', 'you', 'it', 'here', 'there']
        for w in pronouns:
            v.add_word(w, WordCategory.PRONOUN, w)
            
        return v
