#!/bin/bash
# run_tests.sh

echo "=== Running Cognitive Systems Tests ==="
echo ""

# Ejecutar tests unitarios
echo "1. Running unit tests..."
python -m pytest tests/test_cognitive_systems.py -v

#echo ""
#echo "2. Running integration test..."
#python tests/test_integration.py

#echo ""
#echo "3. Running simulation benchmark..."
#python tests/benchmark_simulation.py --ticks 1000

#echo ""
#echo "=== Tests Complete ==="