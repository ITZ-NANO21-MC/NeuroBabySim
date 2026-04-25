# cognition/language/production.py
"""ProductionSystem: Genera descripciones y peticiones en lenguaje natural."""

from cognition.language.grammar import GrammarEngine
from cognition.language.vocabulary import WordCategory

class ProductionSystem:
    """Generador de frases a partir del estado interno del agente."""
    
    def __init__(self, grammar: GrammarEngine):
        self.grammar = grammar
        
    def express_need(self, need_type: str) -> str:
        """Expresa una necesidad básica."""
        vocab = self.grammar.vocabulary
        
        # Necesitamos saber si conocemos las palabras 'i', 'want', etc.
        i_word = "i" if vocab.knows_word("i") else ""
        want_word = "want" if vocab.knows_word("want") else ""
        
        target = ""
        if need_type == "hunger":
            if vocab.knows_word("food"): target = "food"
            elif vocab.knows_word("apple"): target = "apple"
            elif vocab.knows_word("eat"): 
                target = "eat"
                # Si target es un verbo, "I want eat" funciona
                
        elif need_type == "thirst":
            if vocab.knows_word("water"): target = "water"
            elif vocab.knows_word("drink"): target = "drink"
            
        elif need_type == "energy":
            if vocab.knows_word("bed"): target = "bed"
            elif vocab.knows_word("sleep"): target = "sleep"
            elif vocab.knows_word("rest"): target = "rest"
            
        if target:
            if want_word:
                return self.grammar.generate(subject=i_word, verb=want_word, obj=target).strip()
            else:
                # Bebé muy pequeño solo dice la palabra objetivo: "Food."
                return self.grammar.generate(obj=target).strip()
                
        return ""
        
    def express_state(self, state: str) -> str:
        """Expresa el estado actual (ej. 'I good', 'I bad')."""
        vocab = self.grammar.vocabulary
        i_word = "i" if vocab.knows_word("i") else ""
        
        adjective = ""
        if state == "happy" and vocab.knows_word("good"): adjective = "good"
        elif state == "sad" and vocab.knows_word("bad"): adjective = "bad"
        elif state == "scared" and vocab.knows_word("bad"): adjective = "bad"
        
        if adjective:
            return self.grammar.generate(subject=i_word, modifier=adjective).strip()
            
        return ""
