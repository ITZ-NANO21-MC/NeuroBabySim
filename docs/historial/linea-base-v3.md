# Línea base del sistema reactivo (V3)

> **Referencia histórica.** Fecha original: 30 de julio de 2026. Es el punto de comparación para el Motor Cíclico V4, citado por `.context/STATE.md`, `test_scripts/test_cycle_headless.py` y los planes/specs de `docs/superpowers/`.

## Resultados

| Métrica | Valor |
| :--- | :--- |
| Repeticiones | 10 |
| Supervivencia (1000 ticks) | 100 % |
| Hambre promedio final | 14,1 |
| Energía promedio final | 87,5 |
| Etapa más frecuente | PREOPERATIONAL (8/10) |
| Tamaño Q-Table promedio | 65 estados |
| Acciones más frecuentes | `eat`, `rest`, `navigate_to_food` |

## Resumen

El agente V3 sobrevive el 100 % de las simulaciones de 1000 ticks. La mayoría de las repeticiones alcanza la etapa PREOPERATIONAL: los hitos de desarrollo (comer, imitar) se cumplen de forma consistente. La Q-Table promedia 65 estados únicos, reflejo de un aprendizaje progresivo. La prioridad de supervivencia está correctamente calibrada.

Esta línea base sirve para medir el impacto del Motor Cíclico V4. En escala [0,1]: hambre ≈ 0,141, energía ≈ 0,875. Esa conversión se usa en el headless cíclico para comparar contra el agente `CyclicBabyAgent`.

**Fuente original:** `doc/linea_base_v3.md`.
