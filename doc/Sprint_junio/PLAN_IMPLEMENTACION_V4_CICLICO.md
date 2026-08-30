# Plan de Implementación: Arquitectura Dual y Cerebro Cíclico (V4)

Este plan está diseñado para adaptarse a un ritmo de trabajo de **10 horas mensuales**. Las tareas están divididas en bloques pequeños de 1 a 3 horas, garantizando que cada sesión de programación termine con un entregable funcional y testeable.

## 🎯 Objetivo General
Implementar el modelo cognitivo basado en el ciclo `0+1 = 1-1` (Cerebro V4) en paralelo al cerebro actual (V3), integrando procesamiento de lenguaje natural ligero (Embeddings) para crear NPCs autónomos, y establecer un entorno de pruebas A/B.

---

## 🗓️ Mes 1: Fundamentos del Cerebro Cíclico (V4)
**Meta:** Tener la estructura matemática del nuevo cerebro funcionando sin romper el sistema actual.

*   **[ ] Tarea 1.1: Estructura Base (2 horas)**
    *   Crear el archivo `agents/cyclic_baby_agent.py`.
    *   Crear la clase `BabyAgentV4_Cyclic` heredando las funciones básicas de movimiento y visión, pero vaciando la lógica de decisión actual.
    *   *Entregable:* El agente V4 puede spawnear en el mundo, pero se queda quieto.
*   **[ ] Tarea 1.2: El Motor Cíclico `0` y `1` (3 horas)**
    *   Crear `cognition/learning/cyclic_engine.py`.
    *   Programar la estructura del Potencial (`0`: Q-Table + Semántica) y la Energía (`1`: Hambre, Fatiga, Curiosidad).
    *   *Entregable:* El agente puede leer su estado interno (Energía) y su conocimiento previo (Potencial).
*   **[ ] Tarea 1.3: Ecuación de Activación `0+1` (3 horas)**
    *   Implementar la fórmula matemática donde la decisión se toma multiplicando el Potencial por la Energía.
    *   *Entregable:* El agente V4 toma decisiones (ej. decide moverse hacia la comida cuando la Energía de hambre interactúa con el Potencial de saber dónde está la comida).
*   **[ ] Tarea 1.4: Disipación y Aprendizaje `1-1` (2 horas)**
    *   Implementar la actualización post-acción. Reducir la energía tras comer/dormir y actualizar el potencial (aprender).
    *   *Entregable:* El agente V4 sobrevive de forma básica en el entorno.

---

## 🗓️ Mes 2: Integración de NLP e Inteligencia de NPC
**Meta:** Darle al V4 la capacidad de entender y procesar texto localmente para comportamiento NPC.

*   **[ ] Tarea 2.1: Setup de NLP Local Ligero (2 horas)**
    *   Instalar `spacy` y descargar el modelo pequeño en español (`es_core_news_sm` ~40MB).
    *   Crear `cognition/language/semantic_embeddings.py`.
    *   *Entregable:* Script de prueba que demuestre que el sistema entiende que "Tengo frío" y "Quiero calor" son matemáticamente similares.
*   **[ ] Tarea 2.2: Conexión Lenguaje-Cerebro (4 horas)**
    *   Conectar el texto recibido por el Cuidador/Usuario al estado interno del Bebé V4.
    *   Si el usuario dice "Ven", aumentar la Energía Social. Si dice "Peligro", aumentar la Energía de Estrés/Alerta.
    *   *Entregable:* El V4 cambia su comportamiento basado en comandos de texto cortos.
*   **[ ] Tarea 2.3: Modificación de la UI y Chat (4 horas)**
    *   Agregar un input de chat en Pygame o en el Dashboard web para escribirle al bebé en tiempo real.
    *   *Entregable:* Interfaz terminada donde juegas como Cuidador interactuando por texto.

---

## 🗓️ Mes 3: El Laboratorio (A/B Testing) y Consolidación
**Meta:** Demostrar científicamente las diferencias entre el cerebro clásico (V3) y el cíclico (V4).

*   **[ ] Tarea 3.1: Selector de Arquitectura (2 horas)**
    *   Modificar `main_v3.py` (o crear `main_v4.py`) para permitir spawnear `BabyAgentV3` y `BabyAgentV4_Cyclic` mediante configuración.
    *   *Entregable:* Simulación dual funcionando.
*   **[ ] Tarea 3.2: Arena de Competición (4 horas)**
    *   Crear un script `test_scripts/run_evolution_benchmark.py`.
    *   Poner a 1 Bebé V3 y 1 Bebé V4 en el mismo mapa con comida limitada.
    *   *Entregable:* Log comparativo de quién sobrevive más tiempo y aprende más rápido.
*   **[ ] Tarea 3.3: Visualización en Dashboard (4 horas)**
    *   Actualizar el servidor Flask para mostrar los gráficos de Potencial y Energía del agente V4 en tiempo real.
    *   *Entregable:* Un panel de control digno de una presentación científica.
