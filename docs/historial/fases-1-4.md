# Fases 1-4: hitos, arquitectura y resultados

> **Referencia histórica.** Las fases 1-4 están completadas según `.context/ROADMAP.md`. Los números son instantáneas de cada momento; no redefinen el estado actual (ver `.context/STATE.md`).

## Fase 1 — Base del mundo y agente reactivo

MVP: mundo 2D de 800×600 donde un bebé aprende a satisfacer el hambre. Estructura fundacional `core/` (Config, constantes), `world/` (World con spatial hashing, ciclo día/noche de 24 h, regeneración de comida 0,1 %/tick, colisiones), `agents/` (BaseAgent, BabyAgent), `ui/` (SimulationView con panel lateral) y `main.py` (loop a 30 ticks/s).

Enums `ObjectType` (APPLE, FIRE, BED, WATER, TREE, ROCK), `ActionType` y `AgentState` (NORMAL → HUNGRY → STARVING → TIRED → DEAD). `WorldObjectFactory` define propiedades: manzana (+30 energía, −50 hambre), fuego (−10), cama (×2 descanso), agua (−20 hambre). Decisión probabilística por pesos ajustados al estado, con `CRY` (0,8) como reflejo innato y `EXPLORE` (1,5).

Métricas a 1000 ticks: energía 65,4, hambre 42,1, 3,2 manzanas/1000 ticks, supervivencia 0,85. ≈1200 líneas, 8 archivos.

## Fase 2 — Sustitución de la aleatoriedad por cognición

`BabyAgentV2` delega en tres memorias: episódica (buffer circular de 1000 eventos, recuperación por similitud, consolidación si importancia > 0,7), semántica (`networkx`, conceptos innatos `sucking`, `crying`, `self`, `hunger`, `apple`, `fire`) y de trabajo (7±2, Miller). Percepción visual con FOV de 150 px en 8 sectores e interocepción sigmoide (hambre, fatiga, dolor, comodidad, valencia/arousal; umbrales `starvation_imminent` > 90 % y `energy_critical` < 5 %). Aprendizaje Q-learning tabular ε-greedy con 9 acciones, experience replay y curiosidad intrínseca (`recompensa = extrínseca + β · novedad`). Flujo: percepción → memoria → aprendizaje → decisión → ejecución.

Resultados: success_rate 0,72, Q-table de 184 estados, convergencia 0,85, recompensa media 0,15, 142 episodios, 28 conceptos, reconocimiento de objetos 0,95. Comparativa F1→F2 a 5000 ticks: supervivencia 0,65 → 0,92, eficiencia exploratoria 0,15 → 0,42, consistencia decisoria 0,10 → 0,75. Validación con 5 configuraciones × 5 repeticiones a 10 000 ticks; la estándar (α 0,1, ε 0,3, memoria 1000) fue la mejor. Cobertura de tests 78 %. ≈3800 líneas totales, 16 archivos.

## Fase 3 — Interacción social y desarrollo

Ecosistema de 4 roles (`BabyAgentV3`, `CaregiverAgent`, `PeerAgent`, `StrangerAgent`) gestionado por `PopulationManager`, con encuentros periódicos y `role_profiles`. La imitación bonifica Q (`imitation_value = recompensa_observada × confianza × consistencia`) vía `update_with_social_bonus`; las experiencias vicarias (`is_vicarious=True`) se consolidan en el "sueño". El contagio emocional se modula por susceptibilidad, distancia `1/(1+d)` y empatía: el miedo deprime la exploración y la curiosidad la incrementa.

Criterios planteados: aprendizaje social 50 % más rápido, imitación al cuidador 3× la del extraño, 60 FPS con 10 agentes, sin crashes en 10 000 ticks, sincronía emocional > 0,6 a 1000 ticks, cooperación > 0,7, decaimiento emocional a neutral en 50-100 ticks y 2 estrategias compuestas a los 5000 ticks.

Resultados a 10 000 ticks: coexistencia y supervivencia completas, hambre 13,8, energía 69,0, 5117 navegaciones, ratio cuidador:extraño 47,9×, 2 transiciones (Reflex → Sensorimotor → Preoperacional) y 888 señales. El informe declara 7/10 criterios en el encabezado y 7/8 (87,5 %) en el cuerpo; el contagio emocional quedó limitado en headless por distancia ≥ 200 px. ≈2800 líneas nuevas.

## Fase 4 — Plataforma de investigación (plan y resultado)

Plan original: motor 3D opcional (Panda3D/Godot) + física PyBullet, lenguaje de 50-100 palabras con gramática SVO, ToM (creencias, deseos, conocimiento, falsa creencia tipo Sally-Anne), metacognición (confianza, monitoreo de errores, selección de estrategias, self-model), diseñador de experimentos, estudios Piaget/Bandura, A/B testing, 1000+ agentes, API REST y despliegue cloud/Docker. Hitos esperados: permanencia de objeto 1500 ticks, imitación 2000, cooperación 3000, ToM básico 5000.

Se ejecutaron los Sprints 7-10 (completos), 11 (parcial: API/Dashboard delegada), 12 (diferido: 3D) y 13 (completo). La conclusión fue que **el 2D basta para la investigación** y la 3D quedó como módulo opcional. Quedaron pendientes la REST API y los tutoriales/paper, trasladados a fases posteriores.

## Correcciones acumuladas (vigentes en el código actual)

Tras un log de 8322 ticks con el agente muerto (hambre 100, energía 0, éxito Q 1 %, exploración fija 30 %) se aplicaron seis correcciones: recompensas de supervivencia prioritarias (hambre > 80 → comer +10,0; energía < 20 → descansar +10,0), decaimiento ε-greedy (de 0,3 hacia 0,05, factor 0,9995; **hoy el piso es 0,10**), navegación discretizada en 5 niveles con acciones `navigate_to_*`, evitación de fuego con penas −5,0/−2,0/−0,5, curiosidad por obstáculos (+0,5 a +2,0) y delegación V3→V2 para acciones no sociales. Después se añadieron regeneración de objetos, bonus de imitación 2,5, consolidación semántica, piso de miedo 0,5 y reset de Q-table si el éxito baja de 20 % durante 500+ actualizaciones.

Validaciones posteriores: 5500 ticks con 4/4 agentes vivos y éxito Q 92 %; Sprint 4 (1000 ticks) con transición Reflex→Sensorimotor en tick 64 y a Preoperacional en tick 203; 10 000 ticks con 4 agentes vivos, hambre 13,8, energía 69,0 y 47,9× de ratio de imitación.

## Fuentes originales

- `doc/Sprints_marzo/`: detalle técnico F3, funcionalidades F3-F4, informe de completación F3, documentación técnica F1 y F2, objetivos F3-F4, plan F1.
- `doc/Sprints_abril/`: actualización, análisis de correcciones V2, correcciones de supervivencia, plan F3, roadmap, Sprint 4, progreso de sprints.
- `doc/Sprint_junio/ROADMAP_PHASE4.md` y `PLAN_DE_IMPLEMENTACION_10H_MES.md`: cierre de F4 y planificación mensual.
- `doc/Comunicación y Responsabilidades de los Módulos del Sistema.md` y `doc/Objetivos y Resultados Esperados de la Investigación.md`: contratos conceptuales, hipótesis, métricas objetivo y ética (evitar antropomorfización).
