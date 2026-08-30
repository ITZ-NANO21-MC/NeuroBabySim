## 🧠 Plan de Implementación: NeuroBaby V4 con Metaprogramación

**Objetivo general:** Construir un agente que no tenga acciones predefinidas, sino que **descubra y genere sus propias secuencias de comportamiento** a partir de primitivas básicas y un motor cíclico (`0+1=1-1`) que evalúa y aprende de los resultados.

**Enfoque:** El agente comienza sin saber nada. Solo tiene primitivas (moverse, girar, agarrar, soltar). Genera secuencias aleatorias, las ejecuta, y el ciclo evalúa si mejoran su estado (hambre, energía, etc.). Las secuencias exitosas se guardan y se recombinan para crear otras nuevas.

**Ritmo:** Diseñado para tu ritmo actual (10h/mes). Ajustable si tienes más tiempo.

**Duración estimada:** ~6 meses (septiembre 2026 - febrero 2027) a 10h/mes.

---

## 📋 Fase 0: Análisis y Diseño de Primitivas (Septiembre, Semana 1)

**Meta:** Definir el "alfabeto" de acciones básicas del agente y la gramática para combinarlas.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (2h) | Listar todas las primitivas físicas que el agente puede ejecutar en el mundo 2D actual: `move(dx, dy)`, `grab()`, `drop()`, `give()`, `approach(object)`, `flee(object)`. Especificar parámetros y efectos. | Documento `docs/primitivas.md`. |
| Sesión 2 (2h) | Diseñar una gramática simple para secuencias: ¿cómo se combinan las primitivas? (ej. secuencia = lista de pasos, cada paso con parámetros). | Pseudocódigo de la estructura de una secuencia. |
| Sesión 3 (2h) | Identificar qué información necesita el agente para ejecutar cada primitiva (posición de objetos, distancia, etc.). | Diagrama de dependencias. |

**Criterio de éxito:** Tienes una lista clara de primitivas y una estructura de datos para representar secuencias.

---

## 📋 Fase 1: Motor de Composición y Ejecución (Septiembre, Semanas 2-3)

**Meta:** El agente puede generar secuencias aleatorias y ejecutarlas paso a paso.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (3h) | Crear `cognition/action_composer.py`. Implementar una clase `ActionComposer` que pueda generar secuencias aleatorias (ej. 2-5 primitivas encadenadas). | Archivo con generador aleatorio de secuencias. |
| Sesión 2 (3h) | Añadir a `BabyAgentV4` un método `execute_sequence(sequence)` que ejecute cada paso en orden, con control de tiempo y manejo de fallos. | El agente puede ejecutar una secuencia simple. |
| Sesión 3 (3h) | Implementar un "buffer de memoria de trabajo" para la secuencia actual (qué paso va, parámetros). | Control de ejecución fluido. |
| Sesión 4 (2h) | Probar con secuencias muy simples (`move(0,50)`, `grab()`, `move(0,-50)`, `drop()`). Registrar resultados. | Logs de ejecución. |

**Criterio de éxito:** El agente puede ejecutar cualquier secuencia generada y completarla sin errores.

---

## 📋 Fase 2: El Motor Cíclico para Secuencias (Octubre, Semanas 1-2)

**Meta:** El agente no elige acciones fijas, sino que el ciclo (`0+1=1-1`) evalúa qué secuencia es mejor en cada momento.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (3h) | Crear `cognition/cyclic_sequence_engine.py`. Definir la estructura de `potential` (conocimiento de secuencias exitosas) y `energy` (hambre, fatiga, curiosidad). | Archivo con estructura de datos. |
| Sesión 2 (3h) | Implementar `compute_activation(sequence)` que calcule una puntuación para una secuencia combinando el `potential` de esa secuencia con las `energy` actuales (ej. hambre alta → secuencias con `grab(food)` reciben más puntos). | Función de puntuación. |
| Sesión 3 (3h) | Modificar `choose_action()` para que en lugar de elegir una acción fija, **genere varias secuencias candidatas** y elija la de mayor activación. | El agente elige secuencias. |
| Sesión 4 (2h) | Implementar `dissipate(sequence, outcome)` que actualice `potential` (almacenar la secuencia si funcionó) y `energy` (reducir hambre tras comer, etc.). | Aprendizaje a nivel de secuencia. |

**Criterio de éxito:** El agente prefiere secuencias que satisfacen sus necesidades (hambre, energía) sobre secuencias aleatorias.

---

## 📋 Fase 3: Metaprogramación Emergente (Octubre, Semanas 3-4)

**Meta:** El agente no solo elige entre secuencias existentes, sino que genera nuevas secuencias a partir de las exitosas.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (3h) | Implementar un "evolucionador de secuencias": tomar una secuencia exitosa y generar variaciones cambiando parámetros (distancia, ángulo) o añadiendo/quítando pasos. | Función `mutate(sequence)`. |
| Sesión 2 (3h) | Implementar un "combinador de secuencias": tomar dos secuencias exitosas y fusionarlas (ej. los primeros pasos de una y los últimos de otra). | Función `crossover(seq1, seq2)`. |
| Sesión 3 (3h) | Añadir estas nuevas secuencias al espacio de búsqueda (`potential`) para que sean evaluadas por el ciclo. | El agente puede probar variaciones. |
| Sesión 4 (2h) | Añadir un mecanismo de "curiosidad": generar secuencias completamente aleatorias cuando la energía de curiosidad sea alta. | Exploración controlada. |

**Criterio de éxito:** El agente genera nuevas secuencias que mejoran su rendimiento en tareas específicas (ej. recolectar comida más eficientemente).

---

## 📋 Fase 4: Integración y Pruebas (Noviembre, Semanas 1-2)

**Meta:** Integrar todo en el simulador y comparar con V3.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (3h) | Adaptar `main_v3.py` para que pueda ejecutar el agente V4 con metaprogramación como opción. | Simulador con flag `--agent-type v4-meta`. |
| Sesión 2 (3h) | Diseñar un experimento: "Eficiencia de recolección de comida en 1000 ticks" (V3 vs V4). | Protocolo experimental. |
| Sesión 3 (3h) | Ejecutar 10 repeticiones de cada versión. Recolectar datos. | Datos de experimento. |
| Sesión 4 (2h) | Analizar resultados: ¿El V4 descubre estrategias más eficientes? ¿Aprende más rápido? | Gráficas y tabla comparativa. |

**Criterio de éxito:** Puedes afirmar si la metaprogramación basada en el ciclo produce comportamientos adaptativos superiores o equivalentes a las acciones fijas.

---

## 📋 Fase 5: Documentación y Cierre (Noviembre, Semanas 3-4)

**Meta:** Dejar el código listo para futuras iteraciones y documentar el enfoque.

| Sesión | Tarea | Entregable |
|---|---|---|
| Sesión 1 (2h) | Documentar la arquitectura del V4 en `docs/arquitectura_v4_metaprogramacion.md`. | Documento técnico. |
| Sesión 2 (2h) | Escribir un resumen de los resultados del experimento. | Sección de resultados. |
| Sesión 3 (2h) | Limpiar código, añadir docstrings, actualizar README. | Repositorio actualizado. |
| Sesión 4 (2h) | Preparar una demo (video o presentación) del agente generando nuevas estrategias. | Material de comunicación. |

**Criterio de éxito:** Cualquier persona puede entender cómo funciona el V4 y replicar los experimentos.

---

## 📊 Resumen de tiempos estimados

| Fase | Sesiones | Horas totales |
|---|---|---|
| Fase 0 | 3 sesiones | 6h |
| Fase 1 | 4 sesiones | 11h |
| Fase 2 | 4 sesiones | 11h |
| Fase 3 | 4 sesiones | 11h |
| Fase 4 | 4 sesiones | 11h |
| Fase 5 | 4 sesiones | 8h |
| **Total** | **23 sesiones** | **~58 horas** |

A 10 horas al mes, esto son aproximadamente **6 meses** de trabajo (de septiembre a febrero). Pero puedes ajustar la velocidad según tu disponibilidad.

---

## 🧩 Nota final

Este plan es más ambicioso que el `PLAN_IMPLEMENTACION_V4_CICLICO.md` original porque sustituye el "conjunto fijo de acciones" por un "sistema generativo de secuencias". La metaprogramación no es una capa añadida, sino el núcleo del agente: no decide qué acción tomar, sino **qué programa ejecutar**.
