# cognition/language/__init__.py
"""Módulo de Lenguaje Natural Básico.

Permite a los agentes comunicarse, comprender instrucciones y aprender palabras.
"""

from cognition.language.vocabulary import Vocabulary, WordCategory
from cognition.language.grammar import GrammarEngine, Sentence
from cognition.language.instructions import InstructionComprehension
from cognition.language.word_learning import WordLearning
from cognition.language.production import ProductionSystem
