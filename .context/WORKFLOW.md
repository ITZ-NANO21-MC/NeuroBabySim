# WORKFLOW — NeuroBabySim

Este documento describe el flujo de trabajo específico para este proyecto, incluyendo los pasos, comandos y herramientas a utilizar en cada fase, bajo la metodología Spec-Driven Development (SDD).

---

## 🧠 AGENTES DE IA Y SUS ROLES

| Agente | Rol | Responsabilidad |
| :--- | :--- | :--- |
| **OpenCode** | Orquestador / Escribano / Auditor | Planificar proyecto, ejecutar comandos, escribir archivos, auditar seguridad, gestionar repositorio, generar planes de pruebas y auditoría, integrar módulos. |
| **DeepSeek Chat** | Generador de Código | Generar código limpio y funcional para modelos, rutas, servicios, componentes, lógica de negocio. |
| **Qwen Chat** | Generador de Código de Pruebas | Generar código de pruebas unitarias y de integración siguiendo planes definidos por OpenCode. |
| **Gemini Chat** | Refactorizador / Optimizador | Aplicar SOLID, separación de capas, mejorar legibilidad y estructura, aplicar patrones de diseño. |
| **Antigravity CLI** | Generador de Parches de Seguridad | Generar código parcheado para vulnerabilidades críticas y altas siguiendo planes de auditoría de OpenCode. |

Los prompts de cada rol están en `.prompts/`:
- `role_orquestador.md` (P-OPENCODE-1)
- `role_codigo_deepseek.md` (P-DEEPSEEK-1)
- `role_pruebas_qwen.md` (P-QWEN-1)
- `role_refactor_gemini.md` (P-GEMINI-1)
- `role_seguridad_antigravity.md` (P-ANTIGRAVITY-2)

---

## 🚀 FASE 0: INICIALIZACIÓN

El proyecto **NeuroBabySim** ya está inicializado y adoptado bajo SDD (`/adopt`). Estructura de contexto ya creada en `.context/`.

1. **Verificar contexto**:
   - `CONTEXT.md`: Stack, estructura y reglas.
   - `.context/ROADMAP.md`: Fases y módulos (**única fuente de la ruta**).
   - `STATE.md`: Estado actual y siguiente acción.

2. **Repositorio Git**: rama `master`. Antes de cada commit usar Conventional Commits:
   ```
   <tipo>(<alcance>): <descripción>
   ```
   Tipos: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `style`, `perf`.

---

## 📋 FASE 1: PLANIFICACIÓN

1. **Ver fases disponibles**:
   ```bash
   /plan-phase --list
   ```

2. **Seleccionar la fase activa (5 — Cerebro Cíclico V4)**:
   ```bash
   /plan-phase --phase 5
   ```

3. **Revisar el plan de la fase**: `docs/historial/diseno-v4.md`

---

## 💻 FASE 2: GENERACIÓN DE CÓDIGO E INTEGRACIÓN (Por módulo)

### 2.1 Generar el código
- **Herramienta**: DeepSeek Chat
- **Prompt**: Usar P-DEEPSEEK-1 (`.prompts/role_codigo_deepseek.md`).
- **Contexto**: Asegurarse de incluir `.context/CONTEXT.md` y `.context/PATTERNS.md`.
- **Convenciones obligatorias**: código en inglés, comentarios/docstrings en español, imports absolutos desde la raíz, type hints en código nuevo.

### 2.2 Escribir el archivo
- **Herramienta**: OpenCode
- **Comando**:
  ```
  Crea el archivo {ruta} con el siguiente contenido exacto:
  [PEGA EL CÓDIGO]
  ```

### 2.3 Integrar el módulo
- **Herramienta**: OpenCode
- **Comando**: `/integrate --code "$(cat {ruta})" --name {nombre} --path {ruta}`
- **Nota**: Obligatorio para asegurar la correcta integración (imports, registros, etc.) con el resto del proyecto.

### 2.4 Refactorización (opcional)
- **Herramienta**: Gemini Chat
- **Prompt**: Usar P-GEMINI-1 (`.prompts/role_refactor_gemini.md`) si el código necesita mejoras estructurales.

### 2.5 Generar pruebas
- **Herramienta**: OpenCode
- **Comando**: `/test-plan {ruta} --deep`
- **Luego**: Qwen genera el código de pruebas (P-QWEN-1) y OpenCode lo escribe. Framework **unittest**.
- **Ejecutar**: `python3 -m unittest tests/test_xxx.py -v` / `./run_tests.sh`

### 2.6 Auditar seguridad
- **Herramienta**: OpenCode
- **Comando**: `/audit-plan {ruta} --owasp --deps`
- **Luego**: Antigravity genera parches (P-ANTIGRAVITY-2) y OpenCode los aplica.

### 2.7 Guardar progreso
- **Herramienta**: OpenCode
- **Comando**:
  ```bash
  /commit "feat({módulo}): descripción de los cambios"
  ```

---

## 📄 FASE 3: DOCUMENTACIÓN Y OBSERVABILIDAD

1. **Documentación del proyecto**:
   - `AGENTS.md`, `README.md`, `docs/historial/` (resúmenes de sprints y planes).
   - Actualizar `.context/ROADMAP.md` y `.context/STATE.md` tras cada hito.

2. **Observabilidad / Experimentos**:
   - `experiments/` (ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator).
   - Resultados en `logs/experiments/` (JSON + CSV) — ignorados en git.

---

## 🧪 PRUEBAS DEL PROYECTO

```bash
# Usar python3, nunca python
python3 -m unittest tests/test_cognitive_systems.py -v
./run_tests.sh
```

- Framework `unittest` (stdlib), sin pytest como dependencia de tests.
- Testpaths: `./tests`, patrón `test_*.py`.

## 📝 NOTAS ESPECÍFICAS DEL PROYECTO

- **No modificar** `legacys/` ni `agents/legacy/`.
- `logs/` y `saves/` están en `.gitignore` (artefactos de ejecución).
- El scaffolding V4 está en `agents/cyclic_baby_agent.py` y el Motor Cíclico en desarrollo (`cognition/learning/cyclic_engine.py`).
- Las dependencias (numpy, pygame, etc.) pueden no estar instaladas en el entorno; los scripts headless requieren instalarlas.

## 🧠 REFERENCIA RÁPIDA DE COMANDOS

| Comando | Propósito |
| :--- | :--- |
| `/init-project` | Inicializar proyecto y contexto. |
| `/adopt` | Adoptar proyecto legado a SDD. |
| `/plan-phase` | Planificar fases. |
| `/integrate` | Integrar módulo. |
| `/test-plan` | Generar plan de pruebas. |
| `/audit-plan` | Generar plan de auditoría. |
| `/commit` | Crear commit semántico. |
| `/repo-status` | Ver estado del repositorio. |
| `/docs` | Generar documentación. |
