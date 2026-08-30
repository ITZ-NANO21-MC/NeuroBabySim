#!/bin/bash

echo "=========================================="
echo "🧠 Iniciando Suite de Pruebas NeuroBabySim"
echo "=========================================="

# Instalar pytest silenciosamente si no existe
echo "[1/3] Verificando dependencias de prueba (pytest)..."
pip install -q pytest pytest-cov

echo ""
echo "[2/3] Ejecutando pruebas unitarias y de integración..."
# Usamos python3 -m pytest para evitar colisiones de namespace con el entorno virtual
python3 -m pytest tests/ -v --cov=core --cov=agents --cov=runners --cov-report=term-missing

TEST_RESULT=$?

echo ""
echo "[3/3] Resultados Finales"
if [ $TEST_RESULT -eq 0 ]; then
    echo "✅ ÉXITO: Todas las pruebas pasaron correctamente."
    echo "=========================================="
    exit 0
else
    echo "❌ ERROR: Algunas pruebas fallaron. Revisa el log de arriba."
    echo "=========================================="
    exit 1
fi