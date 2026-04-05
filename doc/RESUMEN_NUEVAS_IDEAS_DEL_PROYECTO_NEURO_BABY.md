# 🧠 Resumen General: Proyecto Neuro Baby Simulator

## 📝 1. Descripción del Proyecto
El **Neuro Baby Simulator** es una plataforma de investigación de IA de vanguardia que busca replicar el **desarrollo cognitivo humano** en un entorno digital. A diferencia de las IA tradicionales basadas en grandes volúmenes de datos estáticos, este proyecto se enfoca en el **aprendizaje por desarrollo (Developmental AI)**, donde un agente comienza con capacidades mínimas y evoluciona mediante la experiencia, la curiosidad y la interacción social.

---

## 🏗️ 2. Arquitectura Cognitiva Actual (Fase 1 y 2)
El sistema ya cuenta con un núcleo funcional basado en principios de neurociencia y psicología:
* **Homeostasis**: Sistema de necesidades (Hambre, Energía, Salud) que motiva la acción.
* **Memoria Jerárquica**: 
    * *Trabajo*: Procesamiento inmediato.
    * *Episódica*: Almacén de experiencias secuenciales.
    * *Semántica*: Grafo de conceptos (NetworkX) para entender el "qué es qué".
* **Aprendizaje**: Q-Learning combinado con **Curiosidad Intrínseca** para fomentar la exploración sin recompensas externas constantes.
* **Consolidación**: Un proceso de "Sueño" que procesa y limpia la memoria al final de cada ciclo.



---

## 🌟 3. Innovaciones Clave Incorporadas (Conversación Reciente)

### A. Persistencia de la Experiencia
Para evitar la pérdida de progreso al cerrar la simulación, se ha definido una estructura de datos persistente:
* **Cerebro (Pickle)**: Guarda las tablas de conocimiento (Q-tables) y redes.
* **Memoria Masiva (SQLite)**: Una base de datos robusta para manejar más de **100,000 registros** de experiencias pasadas sin saturar la memoria RAM.
* **Estado (JSON/Config)**: Guarda la edad, etapa de desarrollo y parámetros físicos.

### B. El Rol del Cuidador (Andamiaje)
Se introduce un agente experto que no solo coexiste, sino que guía:
* **Refuerzo Social**: El bebé aprende a valorar la aprobación del cuidador.
* **Aprendizaje por Imitación**: Un módulo donde el bebé observa secuencias del cuidador y las integra en su memoria episódica para replicarlas.

### C. Gestión del Tiempo Proporcional
El tiempo es ahora una variable ajustable (`time_scale`):
* **Modo Turbo**: Entrenamiento acelerado (días de vida en minutos reales).
* **Modo Sincronizado**: Tiempo 1:1 con el mundo real para interacción humana.
* **Modo Slow-Mo**: Para analizar la toma de decisiones en milisegundos.

### D. Percepción y Sentidos Digitales
Evolución de cómo el agente "siente" su mundo:
* **Vista**: Ray-casting para profundidad.
* **Tacto**: Feedback de colisiones físicas (dolor/resistencia).
* **Oído**: Detección de tokens de sonido con decaimiento por distancia.
* **Interocepción**: El sentido del estado interno como prioridad de atención.

---

## 📈 4. Hoja de Ruta Actualizada (Fase 3 y 4)

### Fase 3: Ecosistema Social y Desarrollo (8-10 Semanas)
1.  **Multi-agente**: Implementación de población (Bebés, Cuidadores, Pares).
2.  **Etapas de Piaget**: Bloqueo/Desbloqueo de funciones cognitivas basado en la madurez y no solo en el tiempo.
3.  **Contagio Emocional**: Transferencia de estados de ánimo entre agentes.

### Fase 4: Realismo y Lenguaje (12-16 Semanas)
1.  **Salto al 3D**: Migración a **Panda3D** y **PyBullet** para física realista.
2.  **Teoría de la Mente**: Capacidad de entender intenciones ajenas.
3.  **Lenguaje Emergente**: Uso de etiquetas simbólicas para la comunicación funcional.



[Image of stages of cognitive development by Jean Piaget]


---

## 🎯 5. Expectativas y Resultados de Investigación
El proyecto busca validar si una IA puede alcanzar niveles de resolución de problemas similares a los humanos mediante:
* **Generalización**: Aplicar lo aprendido en un contexto a otro totalmente nuevo.
* **Eficiencia**: Aprender con pocos datos de calidad (interacción social) en lugar de millones de datos aleatorios.
* **Emergencia**: Observar comportamientos no programados, como la cooperación o el uso creativo de herramientas.

---

## 🛠️ 6. Resumen Técnico de Archivos
| Archivo | Contenido Principal |
| :--- | :--- |
| `brain.pkl` | Q-tables, redes neuronales y pesos de aprendizaje. |
| `memory.db` | Base de datos SQLite para >100k episodios. |
| `config.py` | Variables de entorno y `time_scale`. |
| `data_manager.py` | Lógica de persistencia (Save/Load). |

---
**Estado Actual**: Finalizando transición de Fase 2 a Fase 3.
**Próximo Hito**: Implementación del sistema de persistencia y el primer prototipo de Cuidador.
