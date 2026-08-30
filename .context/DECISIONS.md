# DECISIONS.md — NeuroBabySim

Registro de Decisiones de Arquitectura (ADR). Cada decisión significativa se documenta aquí con su contexto, alternativas, motivación y estado.

## Formato ADR

```
## ADR-XXX: <Título de la Decisión>
- **Fecha:** YYYY-MM-DD
- **Estado:** Propuesta | Aceptada | Deprecada | Sustituida por ADR-YYY
- **Decisión:** <¿Qué se decidió?>
- **Alternativas:** <Opciones consideradas>
- **Motivación:** <Por qué se eligió>
```

---

## Decisión Archivada: Adopción de metodología SDD
- **Fecha:** 2026-08-30
- **Estado:** Aceptada
- **Decisión:** Adoptar el proyecto legado NeuroBabySim en la metodología Spec-Driven Development (SDD) mediante `/adopt`. Se crea la estructura `.context/` (CONTEXT.md, ROADMAP.md, STATE.md, DECISIONS.md, PATTERNS.md) y `.prompts/` con los roles estándar.
- **Alternativas:** No adoptar (mantener flujo actual con AGENTS.md), o solo generar archivos sin roles.
- **Motivación:** Formalizar el contexto del proyecto con artefactos reutilizables para la planificación por fases (`/plan-phase`).

---

## ADR-001: Versionar AGENTS.md en el repositorio
- **Fecha:** 2026-08-30
- **Estado:** Aceptada
- **Decisión:** Re-incluir `AGENTS.md` en el control de versiones (quitado del `.gitignore`) para compartir las convenciones del proyecto con cualquier colaborador que clone el repo.
- **Alternativas:** Dejarlo ignorado (solo local).
- **Motivación:** `AGENTS.md` contiene convenciones de estilo, comandos de prueba y estructura de arquitectura; es valioso que forme parte del repositorio compartido.

## ADR-002: Universos independientes para cerebros en runners paralelos
- **Fecha:** 2026-08-30
- **Estado:** Aceptada
- **Decisión:** En `HeadlessSimulator`, cada bebé recibe un nombre único basado en `sim_id` (p. ej. `Baby-Sim0`, `Baby-Sim1`), de modo que sus archivos de cerebro (`.pkl`/`.json`) no colisionen entre procesos paralelos.
- **Alternativas:** Compartir un único nombre de cerebro entre todos los procesos.
- **Motivación:** Evitar que ejecuciones paralelas sobrescriban el estado del cerebro; además permite reportar y cargar el "mejor cerebro" individualmente.

## ADR-003: Migrar GeminiConnector a gemini-flash-latest con rate-limit
- **Fecha:** 2026-08-30
- **Estado:** Aceptada
- **Decisión:** Sustituir el modelo deprecado `gemini-1.5-flash` por `gemini-flash-latest` y añadir rate-limit para evitar errores 429 (límite de cuota).
- **Alternativas:** Mantener el modelo antiguo (deprecado/falla), o sin rate-limit.
- **Motivación:** Robustez en la producción de lenguaje del CaregiverAgent vía API de Gemini.

## ADR-004: Ignorar artefactos de ejecución (saves/, .coverage, logs/)
- **Fecha:** 2026-08-30
- **Estado:** Aceptada
- **Decisión:** Añadir `saves/` y `.coverage` al `.gitignore` (además de `logs/` ya presente) para no versionar artefactos regenerados en cada ejecución. Desversionar binarios `.pyc`.
- **Alternativas:** Versionar todo.
- **Motivación:** Mantener el repositorio limpio de artefactos derivados; la persistencia y logs son datos locales de ejecución.
