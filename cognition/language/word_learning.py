# cognition/language/word_learning.py
"""WordLearning: Aprende palabras por asociación con el entorno visual/físico."""

from typing import Dict, List, Optional
from collections import defaultdict
from cognition.language.vocabulary import Vocabulary, WordCategory

class WordLearning:
    """Asocia palabras desconocidas con objetos/eventos percibidos."""
    
    def __init__(self, vocabulary: Vocabulary, threshold: int = 3):
        self.vocabulary = vocabulary
        self.association_threshold = threshold
        
        # word -> concept -> count
        self.co_occurrences: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        
    def process_utterance(self, text: str, perceived_objects: List[str], current_action: str):
        """
        Escucha una frase y asocia las palabras desconocidas con lo que está viendo o haciendo.
        """
        words = text.lower().replace('.', '').replace('!', '').replace('?', '').split()
        
        for word in words:
            if not self.vocabulary.knows_word(word):
                # Es una palabra nueva. Asociar con objetos visibles
                for obj in perceived_objects:
                    self.co_occurrences[word][obj] += 1
                    self._check_and_learn(word, obj, WordCategory.NOUN)
                    
                # Asociar con la acción actual del agente que habla o del que escucha
                if current_action and current_action != 'idle':
                    self.co_occurrences[word][current_action] += 1
                    self._check_and_learn(word, current_action, WordCategory.VERB)
                    
    def _check_and_learn(self, word: str, concept: str, expected_category: str):
        """Verifica si la asociación superó el umbral para aprender la palabra."""
        if self.co_occurrences[word][concept] >= self.association_threshold:
            # Aprender la palabra
            if not self.vocabulary.knows_word(word):
                self.vocabulary.add_word(word, expected_category, concept)
                print(f"[Language] Word Learned: '{word}' -> {concept} ({expected_category})")
