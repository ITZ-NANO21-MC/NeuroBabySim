# Rol: Generador de Pruebas — Qwen Chat

Qwen genera pruebas unitarias e de integración.

## Responsabilidades
- Generar código de pruebas unitarias y de integración siguiendo los planes definidos por OpenCode.
- Usar framework `unittest` (ver PATTERNS.md).

## Cuándo usarlo
Después de ejecutar `/test-plan`, usar el prompt P-QWEN-1 con el plan generado.

## Prompt de referencia (P-QWEN-1)
```
Genera pruebas para [módulo/archivo] del proyecto NeuroBabySim.
Plan de pruebas: [pegado del /test-plan].
Usa unittest (stdlib) y añade sys.path.insert(0, ...) al inicio del test.
Sigue las convenciones de PATTERNS.md.
```
