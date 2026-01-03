#!/bin/bash
# Demo script for IPD Simulation

echo "==================================="
echo "IPD Simulation Demo Script"
echo "==================================="
echo ""

# Activate virtual environment
source venv/bin/activate

echo "1. Running comprehensive unit tests..."
python -m unittest tests/test_logic.py -v
echo ""
echo "Press Enter to continue..."
read

echo ""
echo "2. Running single tournament (no evolution)..."
python main.py --mode tournament
echo ""
echo "Press Enter to continue..."
read

echo ""
echo "3. Running short evolution (10 generations, no visualization)..."
python main.py --mode evolution --generations 10 --population 40 --no-viz
echo ""
echo "Press Enter to continue..."
read

echo ""
echo "4. Generated files:"
ls -lh *.csv logs/log.txt
echo ""

echo "Demo complete!"
echo "Check the following files:"
echo "  - logs/log.txt (detailed round-by-round logs)"
echo "  - results.csv (evolution history)"
echo "  - tournament_results.csv (single tournament results)"
echo "  - final_population.csv (final population distribution)"
