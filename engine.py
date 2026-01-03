"""
Game Engine - Core IPD Logic, Tournament Management, and Evolution
Implements Game, Tournament, and Evolution classes with proper payoff matrix.
"""

import logging
import random
from typing import List, Dict, Tuple
from strategies import Strategy, Move
from copy import deepcopy


class PayoffMatrix:
    """
    Prisoner's Dilemma payoff matrix.
    Ensures 2R > T + S for evolutionary stability.
    """
    
    def __init__(self, R: int = 3, S: int = 0, T: int = 5, P: int = 1):
        """
        Initialize payoff matrix.
        
        Args:
            R: Reward for mutual cooperation
            S: Sucker's payoff (cooperate while opponent defects)
            T: Temptation to defect
            P: Punishment for mutual defection
        """
        self.R = R  # Both cooperate
        self.S = S  # I cooperate, opponent defects
        self.T = T  # I defect, opponent cooperates
        self.P = P  # Both defect
        
        # Verify the condition for IPD
        if not (2 * R > T + S):
            logging.warning(f"Payoff matrix doesn't satisfy 2R > T + S: 2*{R} = {2*R}, T+S = {T+S}")
    
    def get_payoff(self, my_move: Move, opponent_move: Move) -> int:
        """
        Calculate payoff for this round.
        
        Args:
            my_move: This player's move
            opponent_move: Opponent's move
            
        Returns:
            Payoff score for this player
        """
        if my_move == Move.COOPERATE and opponent_move == Move.COOPERATE:
            return self.R
        elif my_move == Move.COOPERATE and opponent_move == Move.DEFECT:
            return self.S
        elif my_move == Move.DEFECT and opponent_move == Move.COOPERATE:
            return self.T
        else:  # Both defect
            return self.P


class Game:
    """
    Manages a single match between two strategies over multiple rounds.
    """
    
    def __init__(self, strategy1: Strategy, strategy2: Strategy, 
                 rounds: int = 100, payoff_matrix: PayoffMatrix = None):
        """
        Initialize a game between two strategies.
        
        Args:
            strategy1: First player's strategy
            strategy2: Second player's strategy
            rounds: Number of rounds to play
            payoff_matrix: Optional custom payoff matrix
        """
        self.strategy1 = strategy1
        self.strategy2 = strategy2
        self.rounds = rounds
        self.payoff_matrix = payoff_matrix or PayoffMatrix()
        
        # History tracking
        self.history1: List[Move] = []
        self.history2: List[Move] = []
        self.score1 = 0
        self.score2 = 0
        
        # Statistics
        self.cooperations1 = 0
        self.cooperations2 = 0
        self.defections1 = 0
        self.defections2 = 0
    
    def play(self) -> Tuple[int, int]:
        """
        Play the full game and return final scores.
        
        Returns:
            Tuple of (strategy1_score, strategy2_score)
        """
        logger = logging.getLogger(__name__)
        
        # Reset strategies before starting
        self.strategy1.reset()
        self.strategy2.reset()
        
        for round_num in range(1, self.rounds + 1):
            # Get moves from both strategies
            move1 = self.strategy1.get_move(self.history1, self.history2)
            move2 = self.strategy2.get_move(self.history2, self.history1)
            
            # Calculate payoffs
            payoff1 = self.payoff_matrix.get_payoff(move1, move2)
            payoff2 = self.payoff_matrix.get_payoff(move2, move1)
            
            # Update scores
            self.score1 += payoff1
            self.score2 += payoff2
            
            # Track statistics
            if move1 == Move.COOPERATE:
                self.cooperations1 += 1
            else:
                self.defections1 += 1
            
            if move2 == Move.COOPERATE:
                self.cooperations2 += 1
            else:
                self.defections2 += 1
            
            # Update histories
            self.history1.append(move1)
            self.history2.append(move2)
            
            # Log the round
            logger.debug(
                f"[Match: {self.strategy1.name} vs {self.strategy2.name}] "
                f"Round {round_num}: {move1}, {move2} | "
                f"Scores: {self.score1}, {self.score2}"
            )
        
        logger.info(
            f"Match Complete: {self.strategy1.name} vs {self.strategy2.name} | "
            f"Final Scores: {self.score1}, {self.score2}"
        )
        
        return self.score1, self.score2


class Tournament:
    """
    Manages round-robin tournaments between multiple strategies.
    """
    
    def __init__(self, strategies: List[Strategy], rounds_per_match: int = 100,
                 payoff_matrix: PayoffMatrix = None):
        """
        Initialize a tournament.
        
        Args:
            strategies: List of strategies to compete
            rounds_per_match: Number of rounds per match
            payoff_matrix: Optional custom payoff matrix
        """
        self.strategies = strategies
        self.rounds_per_match = rounds_per_match
        self.payoff_matrix = payoff_matrix or PayoffMatrix()
        self.results: Dict[str, dict] = {}
    
    def run(self) -> Dict[str, dict]:
        """
        Run a full round-robin tournament.
        
        Returns:
            Dictionary mapping strategy names to their results
        """
        logger = logging.getLogger(__name__)
        logger.info(f"Starting tournament with {len(self.strategies)} strategies")
        
        # Initialize results dictionary
        for strategy in self.strategies:
            self.results[strategy.name] = {
                'total_score': 0,
                'matches': 0,
                'cooperations': 0,
                'defections': 0
            }
        
        # Round-robin: each strategy plays every other strategy
        for i, strategy1 in enumerate(self.strategies):
            for j, strategy2 in enumerate(self.strategies):
                if i != j:  # Don't play against yourself
                    game = Game(strategy1, strategy2, self.rounds_per_match, self.payoff_matrix)
                    score1, score2 = game.play()
                    
                    # Update results
                    self.results[strategy1.name]['total_score'] += score1
                    self.results[strategy1.name]['matches'] += 1
                    self.results[strategy1.name]['cooperations'] += game.cooperations1
                    self.results[strategy1.name]['defections'] += game.defections1
        
        # Calculate average scores
        for strategy_name in self.results:
            matches = self.results[strategy_name]['matches']
            if matches > 0:
                self.results[strategy_name]['average_score'] = (
                    self.results[strategy_name]['total_score'] / matches
                )
            else:
                self.results[strategy_name]['average_score'] = 0
        
        logger.info("Tournament complete")
        return self.results


class EvolutionEngine:
    """
    Manages evolutionary cycles: reproduction, mutation, and culling.
    """
    
    def __init__(self, initial_population: List[Strategy],
                 rounds_per_match: int = 100,
                 cull_rate: float = 0.1,
                 reproduce_rate: float = 0.1,
                 mutation_rate: float = 0.01,
                 payoff_matrix: PayoffMatrix = None):
        """
        Initialize the evolution engine.
        
        Args:
            initial_population: Starting list of strategy instances
            rounds_per_match: Rounds per match in tournaments
            cull_rate: Fraction of bottom performers to remove
            reproduce_rate: Fraction of top performers to clone
            mutation_rate: Probability of mutation during reproduction
            payoff_matrix: Optional custom payoff matrix
        """
        self.population = initial_population
        self.rounds_per_match = rounds_per_match
        self.cull_rate = cull_rate
        self.reproduce_rate = reproduce_rate
        self.mutation_rate = mutation_rate
        self.payoff_matrix = payoff_matrix or PayoffMatrix()
        self.generation = 0
        self.history: List[Dict] = []
    
    def run_generation(self) -> Dict[str, dict]:
        """
        Run one generation: tournament, cull, reproduce.
        
        Returns:
            Tournament results for this generation
        """
        logger = logging.getLogger(__name__)
        self.generation += 1
        logger.info(f"\n=== Generation {self.generation} ===")
        logger.info(f"Population size: {len(self.population)}")
        
        # Run tournament
        tournament = Tournament(self.population, self.rounds_per_match, self.payoff_matrix)
        results = tournament.run()
        
        # Sort strategies by total score
        sorted_strategies = sorted(
            self.population,
            key=lambda s: results[s.name]['total_score'],
            reverse=True
        )
        
        # Calculate cull and reproduce counts
        pop_size = len(self.population)
        cull_count = max(1, int(pop_size * self.cull_rate))
        reproduce_count = max(1, int(pop_size * self.reproduce_rate))
        
        # Cull bottom performers
        survivors = sorted_strategies[:-cull_count]
        culled = sorted_strategies[-cull_count:]
        logger.info(f"Culled {cull_count} strategies: {[s.name for s in culled]}")
        
        # Reproduce top performers
        top_performers = sorted_strategies[:reproduce_count]
        offspring = []
        
        for _ in range(cull_count):
            parent = random.choice(top_performers)
            
            # Mutation: small chance to become a different strategy
            if random.random() < self.mutation_rate:
                # Import here to avoid circular dependency
                from strategies import ALL_STRATEGIES
                new_strategy_class = random.choice(ALL_STRATEGIES)
                child = new_strategy_class()
                logger.info(f"Mutation! {parent.name} -> {child.name}")
            else:
                # Clone the parent
                child = deepcopy(parent)
            
            offspring.append(child)
        
        logger.info(f"Reproduced {len(offspring)} offspring from top {reproduce_count}")
        
        # Update population
        self.population = survivors + offspring
        
        # Record generation statistics
        generation_stats = self._calculate_population_stats(results)
        self.history.append(generation_stats)
        
        return results
    
    def _calculate_population_stats(self, results: Dict[str, dict]) -> Dict:
        """
        Calculate population statistics for this generation.
        
        Args:
            results: Tournament results
            
        Returns:
            Dictionary with population statistics
        """
        stats = {
            'generation': self.generation,
            'population_size': len(self.population),
            'strategies': {}
        }
        
        # Count each strategy type
        strategy_counts = {}
        for strategy in self.population:
            strategy_counts[strategy.name] = strategy_counts.get(strategy.name, 0) + 1
        
        # Record stats for each strategy type
        for strategy_name, count in strategy_counts.items():
            if strategy_name in results:
                stats['strategies'][strategy_name] = {
                    'count': count,
                    'average_score': results[strategy_name].get('average_score', 0),
                    'total_cooperations': results[strategy_name].get('cooperations', 0),
                    'total_defections': results[strategy_name].get('defections', 0)
                }
        
        return stats
    
    def run_evolution(self, generations: int) -> List[Dict]:
        """
        Run multiple generations of evolution.
        
        Args:
            generations: Number of generations to simulate
            
        Returns:
            History of all generation statistics
        """
        logger = logging.getLogger(__name__)
        logger.info(f"Starting evolution for {generations} generations")
        
        for _ in range(generations):
            self.run_generation()
        
        logger.info(f"Evolution complete after {generations} generations")
        return self.history
