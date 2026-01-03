"""
Main Entry Point - IPD Simulation Controller
Provides CLI interface, orchestrates simulations, and generates visualizations.
"""

import argparse
import time
import logging
from typing import List
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from strategies import (
    ALL_STRATEGIES, TitForTat, AlwaysDefect, AlwaysCooperate,
    GrimTrigger, TitForTwoTats, Joss, GenerousTitForTat, GoByMajority
)
from decorators import NoisyStrategy
from engine import PayoffMatrix, Tournament, EvolutionEngine
from utils import setup_logger, log_simulation_summary, ResultsExporter


class IPDSimulation:
    """
    Controller class for IPD simulations.
    Manages setup, execution, and visualization.
    """
    
    def __init__(self, log_level: int = logging.INFO):
        """
        Initialize the simulation controller.
        
        Args:
            log_level: Logging level for console output
        """
        self.logger = setup_logger(console_level=log_level)
        self.exporter = ResultsExporter()
        self.payoff_matrix = PayoffMatrix()
    
    def create_initial_population(self, pop_size: int = 100,
                                 add_noise: bool = False,
                                 noise_level: float = 0.05) -> List:
        """
        Create an initial population with equal distribution of strategies.
        
        Args:
            pop_size: Total population size
            add_noise: Whether to wrap some strategies with noise
            noise_level: Noise level for noisy strategies
            
        Returns:
            List of strategy instances
        """
        population = []
        strategies_per_type = pop_size // len(ALL_STRATEGIES)
        
        for strategy_class in ALL_STRATEGIES:
            for _ in range(strategies_per_type):
                strategy = strategy_class()
                
                # Optionally wrap with noise
                if add_noise and len(population) % 2 == 0:  # 50% get noise
                    strategy = NoisyStrategy(strategy, noise_level)
                
                population.append(strategy)
        
        # Fill remaining slots if pop_size not evenly divisible
        while len(population) < pop_size:
            strategy = TitForTat()
            population.append(strategy)
        
        self.logger.info(f"Created initial population of {len(population)} strategies")
        return population
    
    def run_single_tournament(self, pop_size: int = 50, rounds: int = 100):
        """
        Run a single tournament without evolution.
        
        Args:
            pop_size: Number of strategies in tournament
            rounds: Rounds per match
        """
        self.logger.info("=== SINGLE TOURNAMENT MODE ===")
        
        # Create one of each strategy
        population = [strategy_class() for strategy_class in ALL_STRATEGIES]
        
        # Run tournament
        tournament = Tournament(population, rounds, self.payoff_matrix)
        results = tournament.run()
        
        # Display results
        self._display_tournament_results(results)
        
        # Export to CSV
        csv_path = self.exporter.export_tournament_results(results)
        self.logger.info(f"Results exported to: {csv_path}")
    
    def run_evolution(self, generations: int = 50, pop_size: int = 100,
                     rounds_per_match: int = 100, add_noise: bool = False,
                     visualize: bool = True):
        """
        Run evolutionary simulation.
        
        Args:
            generations: Number of generations to simulate
            pop_size: Population size
            rounds_per_match: Rounds per match in tournaments
            add_noise: Whether to add environmental noise
            visualize: Whether to show matplotlib visualizations
        """
        self.logger.info("=== EVOLUTIONARY SIMULATION MODE ===")
        start_time = time.time()
        
        # Create initial population
        initial_pop = self.create_initial_population(pop_size, add_noise)
        
        # Create evolution engine
        engine = EvolutionEngine(
            initial_pop,
            rounds_per_match=rounds_per_match,
            payoff_matrix=self.payoff_matrix
        )
        
        # Run evolution
        history = engine.run_evolution(generations)
        
        # Calculate runtime
        runtime = time.time() - start_time
        
        # Log summary
        log_simulation_summary(
            generations,
            len(initial_pop),
            len(engine.population),
            runtime
        )
        
        # Export results
        csv_path = self.exporter.export_evolution_history(history)
        self.logger.info(f"Evolution history exported to: {csv_path}")
        
        pop_path = self.exporter.export_final_population(engine.population)
        self.logger.info(f"Final population exported to: {pop_path}")
        
        # Visualize results
        if visualize:
            self._visualize_evolution(history)
            self._visualize_final_distribution(engine.population)
    
    def _display_tournament_results(self, results: dict):
        """
        Display tournament results in console.
        
        Args:
            results: Tournament results dictionary
        """
        self.logger.info("\n" + "="*70)
        self.logger.info("TOURNAMENT RESULTS")
        self.logger.info("="*70)
        
        # Sort by average score
        sorted_results = sorted(
            results.items(),
            key=lambda x: x[1]['average_score'],
            reverse=True
        )
        
        self.logger.info(f"{'Rank':<6} {'Strategy':<20} {'Avg Score':<12} {'Total':<12} {'C/D Ratio'}")
        self.logger.info("-"*70)
        
        for rank, (name, stats) in enumerate(sorted_results, 1):
            avg_score = stats['average_score']
            total_score = stats['total_score']
            cooperations = stats['cooperations']
            defections = stats['defections']
            cd_ratio = f"{cooperations}/{defections}"
            
            self.logger.info(
                f"{rank:<6} {name:<20} {avg_score:<12.2f} {total_score:<12} {cd_ratio}"
            )
        
        self.logger.info("="*70)
    
    def _visualize_evolution(self, history: List[dict]):
        """
        Create line plot showing strategy populations over generations.
        
        Args:
            history: Evolution history from EvolutionEngine
        """
        plt.figure(figsize=(12, 6))
        
        # Collect all strategy names
        all_strategies = set()
        for gen_data in history:
            all_strategies.update(gen_data['strategies'].keys())
        
        # Plot each strategy's population over time
        for strategy_name in all_strategies:
            generations = []
            populations = []
            
            for gen_data in history:
                generations.append(gen_data['generation'])
                count = gen_data['strategies'].get(strategy_name, {}).get('count', 0)
                populations.append(count)
            
            plt.plot(generations, populations, marker='o', label=strategy_name)
        
        plt.xlabel('Generation', fontsize=12)
        plt.ylabel('Population Count', fontsize=12)
        plt.title('Strategy Evolution Over Generations', fontsize=14, fontweight='bold')
        plt.legend(loc='best', fontsize=9)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save figure
        plt.savefig('evolution_plot.png', dpi=300)
        self.logger.info("Evolution plot saved as: evolution_plot.png")
        
        plt.show()
    
    def _visualize_final_distribution(self, population: List):
        """
        Create pie chart showing final population distribution.
        
        Args:
            population: List of strategy instances
        """
        # Count each strategy type
        strategy_counts = {}
        for strategy in population:
            strategy_counts[strategy.name] = strategy_counts.get(strategy.name, 0) + 1
        
        # Filter out strategies with 0 count
        strategy_counts = {k: v for k, v in strategy_counts.items() if v > 0}
        
        if not strategy_counts:
            self.logger.warning("No strategies to visualize")
            return
        
        # Create pie chart
        plt.figure(figsize=(10, 8))
        
        labels = list(strategy_counts.keys())
        sizes = list(strategy_counts.values())
        colors = plt.cm.Set3(range(len(labels)))
        
        plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                startangle=90, textprops={'fontsize': 10})
        plt.title('Final Population Distribution', fontsize=14, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()
        
        # Save figure
        plt.savefig('final_distribution.png', dpi=300)
        self.logger.info("Final distribution chart saved as: final_distribution.png")
        
        plt.show()


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description='Iterated Prisoner\'s Dilemma Simulation (2026)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run single tournament
  python main.py --mode tournament
  
  # Run evolution for 100 generations
  python main.py --mode evolution --generations 100 --population 200
  
  # Run with environmental noise
  python main.py --mode evolution --noise --noise-level 0.1
  
  # Disable visualization
  python main.py --mode evolution --no-viz
        """
    )
    
    parser.add_argument('--mode', type=str, choices=['tournament', 'evolution'],
                       default='evolution',
                       help='Simulation mode: tournament or evolution')
    
    parser.add_argument('--generations', type=int, default=50,
                       help='Number of generations for evolution mode')
    
    parser.add_argument('--population', type=int, default=100,
                       help='Population size')
    
    parser.add_argument('--rounds', type=int, default=100,
                       help='Number of rounds per match')
    
    parser.add_argument('--noise', action='store_true',
                       help='Add environmental noise to strategies')
    
    parser.add_argument('--noise-level', type=float, default=0.05,
                       help='Noise level (0.0 to 1.0)')
    
    parser.add_argument('--no-viz', action='store_true',
                       help='Disable visualization')
    
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose logging (DEBUG level)')
    
    parser.add_argument('--quiet', action='store_true',
                       help='Suppress console output (logs still saved to file)')
    
    args = parser.parse_args()
    
    # Set log level
    if args.quiet:
        log_level = logging.WARNING  # Only warnings/errors to console
    elif args.verbose:
        log_level = logging.DEBUG
    else:
        log_level = logging.INFO
    
    # Create simulation controller
    sim = IPDSimulation(log_level=log_level)
    
    # Run appropriate mode
    if args.mode == 'tournament':
        sim.run_single_tournament(args.population, args.rounds)
    else:  # evolution
        sim.run_evolution(
            generations=args.generations,
            pop_size=args.population,
            rounds_per_match=args.rounds,
            add_noise=args.noise,
            visualize=not args.no_viz
        )


if __name__ == '__main__':
    main()
