# 🧠 NeuroBabySim

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/cognitive--simulation-biologically--inspired-purple.svg)]()
[![Graphics](https://img.shields.io/badge/graphics-pygame-orange.svg)](https://www.pygame.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

**NeuroBabySim** es una plataforma de simulación cognitiva de vanguardia basada en agentes biológicamente inspirados. La simulación modela los sistemas cognitivos, metacognitivos y de desarrollo de un agente bebé virtual en interacción con cuidadores y su entorno, utilizando un motor gráfico ligero implementado en **Python y Pygame**.

---

## 🗺️ Mapa de Arquitectura

```mermaid
graph TD
    A[main_v3.py] --> B[core / Config & Constants]
    A --> C[world / Spatial Hashing & Day/Night]
    A --> D[agents / BaseAgent & BabyAgentV3]
    D --> E[cognition / Core Brain]
    
    subgraph Cognición
        E --> E1[memory / Episodic, Semantic, Working]
        E --> E2[perception / Vision & Interoception]
        E --> E3[learning / Q-Learning, Curiosity, Imitation]
        E --> E4[drives / Hunger, Energy, Social]
        E --> E5[theory_of_mind / Empathy & Social Models]
    end
    
    A --> F[ui / Pygame View & MemoryViewer]
    
    subgraph Framework Científico
        G[test_scripts/run_experiment.py] --> H[experiments / ExperimentDesigner & DataCollector]
        I[test_scripts/run_ab_test.py] --> J[experiments / ABTestRunner]
        K[test_scripts/run_report.py] --> L[experiments / ReportGenerator]
    end
```

---

## 🚀 Características Principales

### 1. Arquitectura Cognitiva del Bebé (`BabyAgentV3`)
*   **Percepción e Interocepción:** Sistema de visión con rango de FOV y sensor social junto con monitores biológicos de hambre, energía y cansancio.
*   **Memoria Multimodal:** 
    *   *Working Memory:* Registro temporal inmediato de percepciones.
    *   *Episodic Memory:* Almacén asociativo de vivencias con consolidación periódica.
    *   *Semantic Memory:* Extracción y abstracción de conceptos estables a partir de experiencias.
*   **Aprendizaje y Motivación:** Algoritmo **Q-learning** adaptativo impulsado por curiosidad intrínseca (curiosity drives) y homeostasis biológica.
*   **Teoría de la Mente e Imitación:** Modelado empático del cuidador, aprendizaje social y de imitación (`ImitationLearner`).
*   **Desarrollo por Etapas:** Transiciones evolutivas dinámicas (Ej. de `REFLEX` a `SENSORIMOTOR`) basadas en hitos biológicos y cognitivos.

### 2. Entorno Dinámico (`world`)
*   Sistema de física bidimensional simple con **Spatial Hashing** para consultas de colisión ultrarrápidas.
*   Ciclos de **Día y Noche** que afectan dinámicamente las necesidades físicas y el comportamiento social del agente.
*   Fábrica de objetos interactivos: Manzanas (comida), Fuego (peligro), Cama (descanso), Agua (hidratación), etc.

### 3. Framework de Experimentos Científicos (`experiments`)
*   **Diseño de Escenarios:** Configuración declarativa de mundos, poblaciones y eventos programados mediante **JSON y YAML**.
*   **DataCollector:** Recolección en tiempo real de 11 variables e indicadores biológicos, metacognitivos y de aprendizaje del bebé.
*   **Pruebas A/B Controladas:** Ejecución de pruebas científicas *side-by-side* utilizando **la misma semilla aleatoria** para medir con precisión deltas en los cambios de comportamiento del bebé.
*   **Generador de Reportes:** Genera automáticamente reportes de nivel científico en formatos **HTML interactivos** y **Markdown**.

---

## 🛠️ Instalación y Configuración

### Requisitos Previos
*   Python 3.10 o superior.

### Configuración del Entorno
1.  Clona el repositorio:
    ```bash
    git clone https://github.com/tu_usuario/NeuroBabySim.git
    cd NeuroBabySim
    ```
2.  Instala las dependencias necesarias:
    ```bash
    pip install -r requirements.txt
    ```

---

## 🕹️ Guía de Uso y Comandos

### 1. Ejecutar la Simulación Interactiva (Con Interfaz Gráfica)
Inicia la simulación estándar para interactuar visualmente con el bebé y su cuidador:
```bash
python main_v3.py
```
*   **Controles en Simulación:**
    *   `ESPACIO`: Pausar / Reanudar la simulación.
    *   `R`: Reiniciar simulación.
    *   `M`: Alternar la visualización del panel cognitivo avanzado.
    *   `C`, `F`, `B`, `W`, `T`, `K`: Colocar objetos dinámicamente (Manzana, Fuego, Cama, Agua, Árbol, Roca).
    *   `ESC`: Salir de la aplicación.

### 2. Ejecutar un Experimento Individual (Headless)
Ejecuta simulaciones científicas rápidas sin renderizar gráficos:
```bash
python test_scripts/run_experiment.py [ruta_a_config.json/yaml]
```
*(Si no se proporciona archivo, autogenera una plantilla estructurada en YAML `experiments/prebuilt/test_exp.yaml` y la ejecuta).*

### 3. Ejecutar una Comparación Científica A/B
Compara dos variantes de agente de forma simultánea bajo idénticas condiciones iniciales:
```bash
python test_scripts/run_ab_test.py [config_a.yaml] [config_b.yaml]
```
*(Si no se proveen parámetros, ejecuta el **modo demo** comparando un bebé con Exploración Alta $\epsilon=0.7$ vs. Exploración Baja $\epsilon=0.1$ bajo la misma semilla).*

### 4. Generar Reportes Estadísticos
Compila los JSON de resultados de experimentos en reportes visuales:
```bash
python test_scripts/run_report.py logs/experiments/tu_resultado.json [html|md]
```

---

## 📂 Estructura del Proyecto

```
NeuroBabySim/
│
├── core/             # Configuración global, constantes y enumeraciones base.
├── world/            # Física del mundo, mapa, ciclo día/noche y espacial hashing.
├── agents/           # Definiciones de agentes (Bebé V2/V3, Cuidador, Extraño, Pares).
│
├── cognition/        # Módulos cognitivos (Sistemas de memoria, aprendizaje, etc.)
│   ├── memory/       # Memoria episódica, semántica y de trabajo.
│   ├── learning/     # Algoritmo Q-Learning, curiosidad e imitación social.
│   ├── perception/   # Sistemas de visión adaptativa e interocepción.
│   └── theory_of_mind/# Modelado social y empatía.
│
├── ui/               # Renderizado de Pygame y visor interactivo de memorias.
├── experiments/      # Código del framework científico de experimentos.
├── test_scripts/     # Scripts de prueba, depuración y utilidades de ejecución.
├── tests/            # Suite de pruebas unitarias automatizadas (unittest/pytest).
└── doc/              # Documentación técnica, planes y roadmaps de desarrollo.
```

---

## 🔬 Pautas de Desarrollo y Estilo de Código

Para mantener la consistencia y rigor científico del proyecto, todo desarrollador debe adherirse a las siguientes normas descritas en la guía técnica:
*   **Idiomas:** Todo comentario de código, documentación técnica e interfaces debe ser escrito en **Español**.
*   **Importaciones:** 
    1. Librería estándar de Python.
    2. Librerías de terceros (Pygame, Numpy, Yaml).
    3. Importaciones absolutas internas (ej. `from core.config import Config`).
*   **Tipado:** El código nuevo debe incluir anotaciones de tipo (`typing`) en las firmas de los métodos.
*   **Manejo de Errores:** Evitar excepciones customizadas innecesarias; preferir cláusulas de guardia que retornen `None` o `False` y usar `ValueError` para validaciones críticas.
