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

### Fase 3: Ecosistema Social y Desarrollo (8-10 Semanas) — ✅ IMPLEMENTADO
1.  **Multi-agente**: [x] Implementación de población (Bebés, Cuidadores, Pares).
2.  **Etapas de Piaget**: [x] Bloqueo/Desbloqueo de funciones cognitivas basado en la madurez y no solo en el tiempo.
3.  **Contagio Emocional**: [x] Transferencia de estados de ánimo entre agentes.

### Fase 4: Realismo y Lenguaje (12-16 Semanas) — 🔄 PARCIALMENTE IMPLEMENTADO
1.  **Salto al 3D**: [ ] Migración a **Panda3D** y **PyBullet** para física realista (futura expansión).
2.  **Teoría de la Mente**: [x] Capacidad de entender intenciones ajenas (falsas creencias, atribución de estados).
3.  **Lenguaje Emergente / Híbrido**: [x] Uso de etiquetas simbólicas y conexión con Gemini para lenguaje/habla funcional.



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

**Estado Actual**: Fase 4 y 5 completadas. Release Candidate v1.0 disponible.
**Próximo Hito**: Sprint Especial de Expansión Final (Evolución de Lenguaje NLP Real, time scale proporcional robusto, sensores digitales y validación del ciclo filosófico 0+1=1-1).

---

## 🚀 7. Correcciones y Mejoras Post-Fase 4 (Hacia la Inteligencia General)

Una vez completada y estabilizada la Fase 4, el proyecto tiene un enorme potencial de expansión. Las siguientes áreas son críticas para transformar la simulación en una plataforma de investigación más robusta:

### A. [x] COMPLETADO: Mejoras en el Sistema Espacial y de Navegación (Motor Functions)
* **El Problema**: El agente demuestra una alta inteligencia para decidir qué hacer (ej. "tengo hambre, debo comer la manzana"), pero su movimiento físico es básico y propenso a quedarse atascado en obstáculos o al interactuar en grupos cerrados.
* **La Solución**: Implementar algoritmos de *pathfinding* fluidos (como A* dinámico o Campos de Potencial Artificial) para que la torpeza física no limite el aprendizaje cognitivo. *(Implementado: Algoritmo A* conectado al método `move_to_target` del agente).*

### B. Evolución del Lenguaje Natural (NLP Real) — 🔄 EN PROGRESO (Sprint Especial)
* **El Problema**: El lenguaje actual depende de un motor gramatical estructurado (SVO) con un diccionario fijo.
* **La Solución**: Integrar un Pequeño Modelo de Lenguaje (SLM) local o *embeddings* semánticos. Esto permitiría al agente asociar conceptos de forma abstracta, posibilitando una comunicación abierta (chat) donde el investigador pueda darle instrucciones complejas en tiempo real.

### C. [x] COMPLETADO: Escalabilidad Visual y Dashboard Cognitivo
* **El Problema**: Pygame es excelente para la lógica en 2D, pero no permite inspeccionar la complejidad interna del "cerebro" del bebé sin pausar la simulación.
* **La Solución**: Construir un **Dashboard Web interactivo** independiente (ej. con Flask/React) que se conecte a la simulación para visualizar en tiempo real cómo crecen los grafos de la Memoria Semántica, los mapas de calor de la Q-Table y los gradientes emocionales. *(Implementado: Servidor web en ui/dashboard/ usando Flask y visualizaciones dinámicas).*

### E. Transición a Entorno 3D Dinámico (Embodied Cognition)
* **El Problema**: El entorno 2D es una abstracción limitada. El aprendizaje de "objetos" y "espacio" es mucho más rico cuando se enfrenta a oclusiones, perspectivas y físicas continuas.
* **La Solución**: Migrar la simulación a un motor 3D (Godot, Unity o Panda3D) actuando como un entorno de *Embodied Cognition*. Esto obligaría al agente a procesar percepción visual realista (RayCasting o píxeles), lidiar con la inercia y aprender navegación en un espacio continuo, lo cual es el paso previo a una Inteligencia Artificial General (AGI) aplicada a la robótica.

---

## 🧠 8. Apéndice: Estrategias de Consolidación del Cerebro (Q-Table & Semantic Memory)
Durante la ejecución masiva en paralelo (Headless Mode), la base de datos `memory.db` consolida exitosamente todas las experiencias episódicas. Sin embargo, para la consolidación de la "inteligencia" matemática del agente (`.pkl`), existen tres estrategias planteadas para el futuro:

1. **Opción A (Universos Independientes):** Hacer que el Runner Paralelo le dé un nombre distinto a cada bebé (Baby-Sim0, Baby-Sim1, etc.). Así, al final se generan diferentes cerebros independientes y se puede elegir cuál cargar en la simulación gráfica para ver cómo se comporta.
2. **Opción B (Aprendizaje Federado / Fusión de Cerebros):** Crear un script matemático que, al terminar las simulaciones en paralelo, abra los cerebros `.pkl` generados, promedie los valores de las Q-Tables de todos ellos y fusione los grafos semánticos para crear un "Súper Cerebro" consolidado.
3. **Opción C (Entrenamiento Lineal):** Para entrenar a un solo bebé masivamente sin conflictos de concurrencia, prescindir del modo paralelo y usar el modo Headless corriendo 1 sola simulación larga (ej. 10,000 ticks) para que el agente acumule el conocimiento de forma secuencial.

---

## 🌍 9. Apéndice: Un Mundo Reactivo y Manipulación de Objetos (Interacción Humana)
Para que la simulación se acerque a la experiencia real de un ser humano, el entorno 2D plano debe evolucionar hacia un sistema reactivo donde el bebé entienda la permanencia de los objetos, la física y el uso de herramientas. 

* **Manipulación de Objetos y Herramientas (Inventario):** En lugar de que el contacto elimine los objetos (comer automáticamente), los agentes deben tener "manos" (inventario). Acciones como `agarrar`, `soltar` y `combinar` permiten el uso de herramientas (ej. usar un palo para bajar una manzana de un árbol).
* **Mundo Cambiante (Físicas Naturales):** El entorno debe tener ciclos de vida. Los árboles no deben ser solo obstáculos de madera, sino entidades que "generan" (spawn) manzanas con el tiempo. El fuego podría propagarse o brindar calor (restaurar energía en la noche).
* **Economía Social (Dar y Recibir):** La cooperación debe ser física. El Cuidador no debe "hacer aparecer" comida, sino recolectarla físicamente, caminar hacia el bebé y ejecutar la acción "Dar Objeto". Esto sentará las bases para el intercambio comercial y el altruismo.

---

## 🧬 10. Apéndice: De NeuroBaby a NeuroLifeSim (Crecimiento hasta la Adultez)
El objetivo a largo plazo es expandir el simulador para que el agente crezca desde un bebé hasta un adulto, basándose en la psicología del desarrollo avanzado.

### Teorías de Desarrollo a Integrar:
* **Jean Piaget (Desarrollo Cognitivo):** Ampliar las 4 etapas. Pasar de lo *Sensoriomotor* (moverse/tocar) y *Preoperacional* (símbolos/imitación), a las *Operaciones Concretas* (lógica física) y finalmente a las *Operaciones Formales* (pensamiento abstracto y filosofía).
* **Lawrence Kohlberg (Desarrollo Moral):** Emular la evolución ética. *Moral Preconvencional* (no robar por miedo al castigo del cuidador), *Moral Convencional* (no robar porque "es la regla" de la sociedad de agentes), y *Moral Postconvencional* (romper reglas si atentan contra la vida).
* **Erik Erikson (Desarrollo Psicosocial):** Añadir el desarrollo de la "Personalidad" basado en crisis. Si el Cuidador atiende al bebé, desarrolla "Confianza Básica" (se vuelve un agente amigable). Si lo ignora, desarrolla "Desconfianza" (se vuelve paranoico o agresivo).

### Caminos Arquitectónicos para Lograr la Adultez:
1. **Economía y Dinámicas Sociales:** Implementar escasez de comida. Forzar a los agentes a tomar decisiones éticas: ¿comparto mi comida (altruismo) o la acaparo (supervivencia)? El castigo o recompensa social dictará su nivel moral de Kohlberg.
2. **Integrar un SLM (Pequeño Modelo de Lenguaje) como "Voz Interior":** Para simular el pensamiento abstracto adulto (Operaciones Formales), el Q-Learning puro es insuficiente. Se debe conectar el cerebro del agente a un LLM local (ej. Llama-3). El agente procesaría un "monólogo interno" evaluando éticamente sus acciones en texto antes de actuar físicamente en el entorno 2D/3D.
