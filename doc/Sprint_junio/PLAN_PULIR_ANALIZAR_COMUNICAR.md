Semana 1: Tests Críticos + Refactorización del Agente

    Meta: Asegurar que el código actual no se rompa al modificarlo, y facilitar la lectura del agente principal.

Sesión 1: Tests del DataManager (2.5h)

    Tarea: Crear tests para guardar/cargar JSON, Pickle y SQLite. Incluir un test de corrupción de archivos (que maneje EOFError correctamente).

    Entregable: tests/test_data_manager.py con al menos 4 tests que pasen.

    Criterio de éxito: pytest test_data_manager.py corre sin errores.

Sesión 2: Test Headless Básico (2.5h)

    Tarea: Crear un test que ejecute una simulación headless de 100 ticks y verifique que no hay excepciones y que el agente sobrevive.

    Entregable: tests/test_headless_basic.py que corre y retorna éxito.

    Criterio de éxito: El test pasa y el agente no muere en 100 ticks.

Sesión 3: Refactorización de choose_action() (2.5h)

    Tarea: Dividir choose_action() en métodos más pequeños: _apply_strategy(), _select_action(), _handle_imitation(), etc. Sin cambiar la lógica.

    Entregable: Código refactorizado, con los mismos resultados en una simulación de prueba.

    Criterio de éxito: El agente se comporta igual que antes en 1000 ticks (puedes comparar con una ejecución previa o usar sentido común).

Sesión 4: Unificación del Diccionario de Estado (2.5h)

    Tarea: Crear un único diccionario self.state = {'hunger': ..., 'energy': ..., 'age': ...} y estandarizar el acceso en todo el agente. Eliminar variables sueltas (self.hunger, self.energy).

    Entregable: Agente que usa self.state para todo.

    Criterio de éxito: La simulación corre sin errores y las métricas se mantienen.

Semana 2: Experimentación Base + Logging Mínimo

    Meta: Obtener datos de referencia de V3 y asegurar que los logs te permitan entender qué pasa.

Sesión 1: Logging Básico (2.5h)

    Tarea: Reemplazar los print() más importantes por logging.info() y logging.error() en baby_agent_v3.py y main_v3.py.

    Entregable: Logs con niveles en la salida estándar.

    Criterio de éxito: Al ejecutar una simulación, ves logs estructurados (con timestamp, nivel, mensaje).

Sesión 2: Experimento de Referencia (2.5h)

    Tarea: Usar el ExperimentRunner para ejecutar un experimento simple: agente V3 en un mundo con comida y fuego, durante 1000 ticks, 10 repeticiones.

    Entregable: Datos guardados en logs/experiments/ (archivo JSON).

    Criterio de éxito: Los datos se generan sin errores y contienen métricas básicas (hambre, energía, acciones).

Sesión 3: Análisis Rápido de Resultados (2.5h)

    Tarea: Cargar los datos del experimento en un script o notebook y calcular:

        Tasa de supervivencia a 1000 ticks.

        Promedio de hambre y energía final.

        Número de acciones de comer y descansar.

    Entregable: Tabla resumen en un archivo .txt o .csv.

    Criterio de éxito: Tienes una línea base numérica de V3 para comparar con V4.

Sesión 4: Limpieza y Preparación para V4 (2.5h)

    Tarea:

        Crear un archivo docs/linea_base_v3.md con los resultados del experimento.

        Asegurar que el repositorio tiene un requirements.txt actualizado.

        Dejar comentado en el código dónde empezará la V4 (ej. # V4: nuevo motor cíclico).

    Entregable: Repositorio limpio, documentación mínima y preparado para el siguiente paso.

    Criterio de éxito: Puedes abrir el proyecto y saber exactamente dónde empezar a implementar la V4.
