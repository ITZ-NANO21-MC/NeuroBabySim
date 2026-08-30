# 📅 Plan de Implementación Realista (10 Horas / Mes)

Dado que dispones de **10 horas al mes** (aprox. 2.5 horas a la semana), es crucial dividir el trabajo en **bloques pequeños, probables e independientes**. Este plan organiza lo que falta de la Fase 4 y la transición a la Fase 5 en "Sprints Mensuales". Cada mes finaliza con un hito funcional que no rompe el código anterior.

---

## 🏁 Cierre de la Fase 4 (Investigación y Escalabilidad)

### Mes 1: Framework de Experimentos (Fundación)
**Objetivo:** Crear la estructura base para correr pruebas científicas automáticamente.
* **Semana 1-2 (5h):** [x] Implementar `ExperimentDesigner` (Carga de experimentos desde YAML/JSON) y `DataCollector` (recolección automática de métricas como errores, emociones, hambre). **(COMPLETADO)**
* **Semana 3-4 (5h):** [x] Implementar `ABTestRunner` y el Generador de Reportes (PDF/HTML básico). **(COMPLETADO)**
* **Entregable:** [x] Poder ejecutar una simulación vacía desde un archivo de configuración que arroje un reporte estadístico al final. **(COMPLETADO)**

### Mes 2: Validaciones Psicológicas Clásicas
**Objetivo:** Implementar escenarios clásicos para probar la IA usando el framework del Mes 1.
* **Semana 1 (2.5h):** [x] *Prueba de Piaget* (Permanencia del objeto). **(COMPLETADO)**
* **Semana 2 (2.5h):** [x] *Muñeco Bobo de Bandura* (Aprendizaje por observación e imitación). **(COMPLETADO)**
* **Semana 3 (2.5h):** [x] *Test Sally-Anne* (Teoría de la mente y falsas creencias). **(COMPLETADO)**
* **Semana 4 (2.5h):** [x] *Test del Malvavisco* (Gratificación retrasada). **(COMPLETADO)**
* **Entregable:** [x] 4 scripts de pruebas unitarias que corren escenarios psicológicos reales sobre el bebé. **(COMPLETADO)**

### Mes 3: Escalabilidad y Refactorización Espacial (Junio 2026)
**Objetivo:** Optimizar el motor y solucionar atascos físicos.
* **Semana 1-2:** [x] `HeadlessSimulator` y `ParallelSimulationRunner` (Multiprocesamiento para correr 100 simulaciones). **(COMPLETADO)**
* **Semana 3-4:** [x] Implementar **Pathfinding A*** dinámico integrado a los comandos `move_to_`. **(COMPLETADO)**
* **Entregable:** [x] El simulador corre masivamente en segundo plano y el bebé navega esquivando obstáculos de forma inteligente. **(COMPLETADO)**

---

## 🚀 Fase 5: Hacia la Adultez y Lanzamiento (Junio - Agosto 2026)

### Mes 4: Mundo Reactivo y Modo "Mago de Oz" (Fines de Junio 2026)
**Objetivo:** Darle consecuencias físicas al mundo y permitir la intervención humana.
* **Semana 1-2 (5h):** [x] Implementar **Sistema de Inventario** (manos para agarrar/soltar) y **Mundo Cambiante** (árboles que generan manzanas con el tiempo). **(COMPLETADO)**
* **Semana 3-4 (5h):** [x] Implementar **Cuidador Interactivo (Wizard of Oz)** controlado por teclado (Flechas, G=agarrar, D=soltar, V=dar) con panel visual HUD. **(COMPLETADO)**
* **Entregable:** [x] Un entorno de pruebas donde el investigador interactúa físicamente con la IA en tiempo real. **(COMPLETADO)**

### Mes 5: El Cerebro Híbrido y Dashboard Web (Julio 2026)
**Objetivo:** Sentar las bases del lenguaje y visualizar el cerebro.
* **Semana 1-2:** [x] **Dashboard Cognitivo Interactivo:** Servidor local (Flask) y frontend web ligero para ver la tabla Q y el grafo semántico en vivo desde el navegador. **(COMPLETADO)**
* **Semana 3-4:** [x] **Adquisición de Lenguaje Híbrido:** Conectar un SLM (Pequeño Modelo de Lenguaje) al Cuidador para que emita palabras ("Toma la manzana") y el bebé las ancle a sus variables físicas de hambre (Superando el Symbol Grounding Problem). **(COMPLETADO)**
* **Entregable:** [x] Puedes chatear con el Cuidador y ver cómo las palabras afectan la red neuronal del bebé en el navegador. **(COMPLETADO)**

### Mes 6: Documentación Final y Release Candidate (Principios de Agosto 2026)
**Objetivo:** Pulir y empaquetar para la comunidad científica/open source.
* **1 al 3 de Agosto:** [x] Limpieza de código, redacción de `README.md` exhaustivo, `phase4_technical_report.md` y ejecución del *Test Maestro de 10,000 ticks*. **(COMPLETADO)**

* **Sprint Especial de Expansión Final (A implementar antes del 4 de Agosto):**
  - **Consolidación del Cerebro (Opción A - Universos Independientes):** Hacer que el Runner Paralelo le dé un nombre distinto a cada bebé (Baby-Sim0, etc.) generando cerebros independientes cargables en UI.
  - **Evolución del Lenguaje Natural (NLP Real):** Integrar SLM local o embeddings semánticos para asociar conceptos y permitir chat complejo en tiempo real.
  - **El Rol del Cuidador (Andamiaje):** Refuerzo Social (el bebé valora aprobación) y Aprendizaje por Imitación en memoria episódica.
  - **Gestión del Tiempo Proporcional:** Añadir variable `time_scale` (Modo Turbo, Modo Sincronizado 1:1, Modo Slow-Mo).
  - **Percepción y Sentidos Digitales:** Evolucionar a Ray-casting (Vista), Feedback de colisiones (Tacto), Decaimiento de sonido (Oído) y foco en el estado interno (Interocepción).
  - **Consolidación Fase 3:** Refinamiento de Multi-agente, Etapas de Piaget y Contagio Emocional.
  - **Validación Filosófica:** Implementación Experimental del Ciclo 0+1 = 1-1.

* **🎯 4 DE AGOSTO DE 2026:** [x] **Lanzamiento Público en GitHub.** (Búsqueda de colaboradores para la futura expansión 3D en Godot). **(COMPLETADO)**

---

### 💡 Consejos para llegar al 4 de Agosto:
1. **Foco Láser:** Quedan exactamente 2 meses. No te desvíes a mecánicas complejas que no estén en este plan.
2. **Usa Ramas (Branches):** Haz un `git checkout -b feature/wizard-of-oz`.
3. **Pide ayuda a la IA de forma modular:** Al inicio de tu sesión, pega el objetivo de esa semana y concéntrate exclusivamente en ese código.
