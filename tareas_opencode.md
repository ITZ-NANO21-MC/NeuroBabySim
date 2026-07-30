# 🤖 Tareas Asignadas a OpenCode CLI

**Contexto del Proyecto:** `NeuroBabySim` (Python/Pygame). Un simulador cognitivo donde un agente bebé aprende mediante Q-learning, grafos semánticos e interacción con un Cuidador impulsado por un SLM/Gemini API.
**Reglas Obligatorias:**
- NO elimines archivos existentes.
- Mantén el formato Markdown estándar.
- Usa codificación UTF-8.
- **IMPORTANTE:** Cuando termines cada subtarea, debes editar este mismo archivo y cambiar la casilla de `[ ]` a `[x]`.

---

## 🎯 Sprint Anterior: Fase 1 - Robustez y Refactorización (Semana 1) ✅
- [x] **Tarea 1: Tests para el módulo DataManager**
- [x] **Tarea 2: Tests para HeadlessSimulator**
- [x] **Tarea 3: Tests de Integración de Persistencia**
- [x] **Tarea 4: Automatización de Tests**

---

## 🎯 Sprint Actual: Fase 1 - Semana 2: Experimentación Base + Logging Mínimo
**Meta:** Obtener datos de referencia de V3 y asegurar que los logs permitan entender qué pasa internamente.

### 📝 Tareas Pendientes:

- [x] **Tarea 1: Logging Estructurado**
  - **Instrucción:** Reemplazar los `print()` más importantes por `logging.info()` y `logging.error()` en `agents/baby_agent_v3.py` y `main_v3.py`. Ver detalles en `instrucciones_gemini.md`.
  - **Entregable:** Logs con niveles (INFO, ERROR, WARNING) en la salida estándar con timestamps.
  - **Criterio de éxito:** Al ejecutar una simulación, se ven logs estructurados (timestamp, nivel, mensaje).

- [x] **Tarea 2: Experimento de Referencia V3**
  - **Instrucción:** Crear un script `test_scripts/run_baseline_v3.py` que ejecute un experimento: agente V3 en un mundo con comida y fuego, 1000 ticks, 10 repeticiones. Ver detalles en `instrucciones_gemini.md`.
  - **Entregable:** Datos guardados en `logs/experiments/` (archivo JSON).
  - **Criterio de éxito:** Los datos se generan sin errores y contienen métricas básicas (hambre, energía, acciones).

- [x] **Tarea 3: Análisis Rápido de Resultados**
  - **Instrucción:** Crear un script `test_scripts/analyze_baseline.py` que cargue el JSON generado y calcule un resumen de las acciones y estadísticas, guardándolo en `logs/experiments/baseline_summary.csv`.
  - **Entregable:** Script de análisis y archivo `.csv` con la tabla resumen.
  - **Criterio de éxito:** El archivo CSV existe y contiene los promedios correctos de la línea base.

- [x] **Tarea 4: Limpieza y Preparación para V4**
  - **Instrucción:** Crear el documento `doc/linea_base_v3.md` con los resultados, asegurar el `requirements.txt`, y dejar los comentarios `# V4` en `main_v3.py` y `agents/baby_agent_v3.py`.
  - **Entregable:** Repositorio limpio y listo para el siguiente paso (V4).
  - **Criterio de éxito:** La documentación es clara y los puntos de entrada para la nueva arquitectura (motor cíclico) están marcados.

---
*Fin de las instrucciones. OpenCode, por favor procede.*
