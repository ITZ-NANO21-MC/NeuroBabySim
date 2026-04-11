# cognition/theory_of_mind/__init__.py
"""Theory of Mind — Fase 4 Sprint 8.

El agente modela estados mentales de otros agentes:
- Qué creen (belief attribution)
- Qué desean (desire attribution)
- Qué saben (knowledge tracking)
- Creencias falsas (false belief understanding)
- Perspectiva visual (qué pueden ver)
"""

from cognition.theory_of_mind.belief_attribution import BeliefAttribution
from cognition.theory_of_mind.desire_attribution import DesireAttribution
from cognition.theory_of_mind.knowledge_tracker import KnowledgeTracker
from cognition.theory_of_mind.false_belief import FalseBeliefDetector
from cognition.theory_of_mind.perspective_taking import VisualPerspectiveTaking
