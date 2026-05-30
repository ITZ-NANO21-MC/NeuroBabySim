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

### Mes 3: Escalabilidad y API REST
**Objetivo:** Preparar el sistema para interactuar con sistemas externos y correr masivamente.
* **Semana 1-2 (5h):** Implementar servidor FastAPI/Flask. Rutas: `/start`, `/stop`, `/status`, `/metrics`.
* **Semana 3-4 (5h):** `ParallelSimulationRunner` (Multiprocesamiento para correr 100 simulaciones headless a la vez). Optimización básica del grid 2D.
* **Entregable:** La simulación se puede iniciar y pausar enviando peticiones HTTP desde el navegador o Postman.

### Mes 4: Documentación y Lanzamiento (Cierre Fase 4)
**Objetivo:** Pulir y documentar para que el proyecto sea presentable a la comunidad científica/open source.
* **Semana 1-2 (5h):** Escribir `phase4_technical_report.md` y tutoriales de uso.
* **Semana 3-4 (5h):** Limpieza de código, refactorización menor y ejecución del *Test Maestro de 10,000 ticks*.
* **Entregable:** Repositorio limpio, documentado y listo para ser publicado en GitHub/Papers.

---

## 🚀 Fase 5 y Más Allá (Embodied Cognition y Visión)

### Mes 5: Refactorización Espacial (Motor Functions)
**Objetivo:** Solucionar los atascos físicos del bebé.
* **Semana 1-2 (5h):** Implementar **Pathfinding A*** dinámico integrado a los comandos `move_to_`.
* **Semana 3-4 (5h):** Sistema de colisiones blandas (evasión de obstáculos en movimiento y otros agentes).
* **Entregable:** El bebé puede navegar un laberinto para llegar a la comida sin estancarse en paredes.

### Mes 6: Dashboard Cognitivo Interactivo
**Objetivo:** Ver "dentro" del cerebro en tiempo real sin saturar Pygame.
* **Semana 1-2 (5h):** Backend (Conectar la memoria semántica y episódica a WebSockets).
* **Semana 3-4 (5h):** Frontend ligero (React o HTML puro con D3.js) para graficar las redes neuronales y emociones en vivo.
* **Entregable:** Una página web local que muestra los pensamientos del bebé mientras Pygame corre en otra ventana.

### Mes 7: Integración de Lenguaje Avanzado (SLM)
**Objetivo:** Dejar atrás la gramática SVO manual.
* **Semana 1-4 (10h):** Conectar la API de un modelo local pequeño (ej. Llama-3-8B cuantizado o una API externa de bajo costo) al `CommunicationSystem`. Que el modelo de lenguaje traduzca los "deseos" del bebé en texto, y el texto del usuario en "objetivos" para el bebé.
* **Entregable:** Puedes chatear libremente con el cuidador y el bebé desde la terminal o UI.

### Mes 8 y 9: El Gran Salto al 3D (Godot Engine)
**Objetivo:** Entorno realista (Embodied Cognition).
* **Mes 8 (10h):** Setup de Godot. Crear habitación 3D básica. Configurar la comunicación por Sockets entre Python (Cerebro) y Godot (Cuerpo).
* **Mes 9 (10h):** Mapeo de percepción (Raycasts 3D enviados a Python) y acciones (Caminar/Girar enviados a Godot).
* **Entregable:** El NeuroBaby cobra vida en 3D.

---

### 💡 Consejos para trabajar a este ritmo:
1. **No mezcles Sprints:** Con 10h al mes, el mayor enemigo es la "distracción por nuevas ideas" (Feature Creep). Si estás en el Mes 1, no toques el 3D.
2. **Usa Ramas (Branches):** Haz un `git checkout -b mes-1-framework`.
3. **Pide ayuda a la IA de forma modular:** Al inicio de tu sesión semanal (2.5h), pega el objetivo de esa semana y concéntrate exclusivamente en ese código.
