# Iterated Prisoner's Dilemma Simulation (2026)

A comprehensive, professional-grade Python 3 application for simulating the Iterated Prisoner's Dilemma (IPD) with evolutionary dynamics, historical strategies, and rigorous verification.

## Features

### Core Components
- **8 Historic Strategies**: TitForTat, AlwaysDefect, AlwaysCooperate, GrimTrigger, TitForTwoTats, Joss, GenerousTitForTat, GoByMajority
- **Strategy Pattern Architecture**: Clean ABC-based design for extensibility
- **Decorator Pattern for Noise**: Environmental noise simulation via NoisyStrategy wrapper
- **Evolutionary Engine**: Population dynamics with culling, reproduction, and mutation

### Verification & Analysis
- **Comprehensive Logging**: Round-by-round move tracking in `logs/log.txt`
- **CSV Export**: Generation-by-generation data export for Excel/R/Python analysis
- **Unit Test Suite**: 25+ tests covering payoffs, strategy logic, noise, and evolution
- **Visualization**: Matplotlib charts showing population dynamics and final distribution

### Payoff Matrix
Standard IPD payoffs satisfying `2R > T + S`:
- **R = 3**: Reward for mutual cooperation
- **S = 0**: Sucker's payoff
- **T = 5**: Temptation to defect
- **P = 1**: Punishment for mutual defection

## Installation

```bash
# Clone or navigate to the project directory
cd IPD2

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Quick Start - Evolution Mode
```bash
python main.py --mode evolution --generations 50 --population 100
```

### Single Tournament (No Evolution)
```bash
python main.py --mode tournament
```

### With Environmental Noise
```bash
python main.py --mode evolution --noise --noise-level 0.1
```

### Verbose Logging
```bash
python main.py --mode evolution --verbose
```

### Quiet Mode (Suppress Console Output)
```bash
python main.py --mode evolution --quiet
```

### Disable Visualization
```bash
python main.py --mode evolution --no-viz
```

### Full Options
```bash
python main.py --help
```

## Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--mode` | str | evolution | Simulation mode: `tournament` or `evolution` |
| `--generations` | int | 50 | Number of generations (evolution mode) |
| `--population` | int | 100 | Population size |
| `--rounds` | int | 100 | Rounds per match |
| `--noise` | flag | False | Enable environmental noise |
| `--noise-level` | float | 0.05 | Noise probability (0.0-1.0) |
| `--no-viz` | flag | False | Disable matplotlib visualization |
| `--verbose` | flag | False | Enable DEBUG-level logging |
| `--quiet` | flag | False | Suppress console output (logs still saved to file) |

## Project Structure

```
IPD2/
├── main.py                 # Entry point & CLI controller
├── engine.py               # Game, Tournament, Evolution classes
├── strategies.py           # Strategy ABC + 8 implementations
├── decorators.py           # NoisyStrategy decorator
├── utils/
│   ├── __init__.py
│   ├── logger.py           # Logging configuration
│   └── exporter.py         # CSV export functionality
├── tests/
│   └── test_logic.py       # Comprehensive unit tests
├── logs/
│   └── log.txt             # Generated during simulation
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Running Tests

```bash
# Run all unit tests
python -m unittest tests/test_logic.py -v

# Or with pytest (if installed)
pytest tests/ -v
```

### Test Coverage
- ✅ Payoff matrix calculations (C/C, C/D, D/C, D/D)
- ✅ Strategy logic verification (all 8 strategies)
- ✅ Noise decorator with mocked randomness
- ✅ Game scoring and history tracking
- ✅ Tournament round-robin mechanics
- ✅ Evolution population stability
- ✅ Strategy state reset

## Output Files

### logs/log.txt
Detailed round-by-round logs:
```
[2026-01-02 10:30:45] [INFO] Starting tournament with 8 strategies
[2026-01-02 10:30:45] [DEBUG] [Match: TitForTat vs GrimTrigger] Round 1: C, C | Scores: 3, 3
[2026-01-02 10:30:45] [DEBUG] [Match: TitForTat vs GrimTrigger] Round 2: C, C | Scores: 6, 6
...
```

### results.csv
Generation-level statistics:
```csv
Generation,StrategyName,PopulationCount,AverageScore,TotalCooperations,TotalDefections
1,TitForTat,12,285.50,950,50
1,AlwaysDefect,13,310.20,0,1300
...
```

### Visualizations
- `evolution_plot.png`: Line chart of population dynamics over generations
- `final_distribution.png`: Pie chart of final strategy distribution

## Strategy Descriptions

| Strategy | Behavior |
|----------|----------|
| **TitForTat** | Cooperates first, then mimics opponent's last move |
| **AlwaysDefect** | Always defects (purely selfish) |
| **AlwaysCooperate** | Always cooperates (purely altruistic) |
| **GrimTrigger** | Cooperates until opponent defects once, then defects forever |
| **TitForTwoTats** | Only defects after opponent's two consecutive defections |
| **Joss** | TitForTat with 10% chance of sneaky defection |
| **GenerousTitForTat** | TitForTat with 10% forgiveness to break death spirals |
| **GoByMajority** | Cooperates if opponent cooperated ≥50% of the time |

## Evolutionary Dynamics

1. **Tournament**: All strategies play each other in round-robin
2. **Scoring**: Cumulative points across all matches
3. **Culling**: Bottom 10% of performers are removed
4. **Reproduction**: Top 10% are cloned to fill vacancies
5. **Mutation**: Small probability (1%) of offspring becoming a random strategy

## Design Patterns

- **Strategy Pattern**: `Strategy` ABC with polymorphic `get_move()`
- **Decorator Pattern**: `NoisyStrategy` wraps any base strategy
- **Controller Pattern**: `IPDSimulation` orchestrates execution flow

## Requirements

- Python 3.8+
- matplotlib
- Standard library only (csv, logging, unittest, argparse, etc.)

## Future Enhancements

- Additional strategies (Pavlov, Random, etc.)
- GUI interface (Tkinter/PyQt)
- Real-time animation of evolution
- Multi-threaded tournament execution
- Configurable payoff matrices
- Strategy-specific parameters in CLI

## Citations and Credits

- Axelrod, R. (1984). *The Evolution of Cooperation* — canonical IPD tournament framing and TitForTat baseline.
- Rapoport, A. (1967). *Prisoner's Dilemma: A Study in Conflict and Cooperation* — foundational strategy behaviors and payoff framing.
- Maynard Smith, J. (1982). *Evolution and the Theory of Games* — evolutionary dynamics and ESS context for reproduction/culling logic.
- Veritasium (Derek Muller). "This game theory problem will change the way you see the world" — accessible overview of IPD dynamics and cooperation/defection intuition. https://youtu.be/mScpHTIi-kM?si=Ek70h1_I-09no6PW
- Project design, implementation, and experimental configuration by dslakind (repository owner).
- Documentation refinement and verification assistance by GitHub Copilot (GPT-5.1-Codex-Max).

## License

Open source - feel free to extend and modify.

## Author

Created following 2026 professional software engineering standards with emphasis on:
- Clean architecture and design patterns
- Comprehensive testing and verification
- Detailed logging and data export
- Historical accuracy of IPD strategies
