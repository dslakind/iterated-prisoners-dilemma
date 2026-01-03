"""
Decorator Pattern Implementation for Environmental Noise
Wraps any strategy to introduce probabilistic move flipping.
"""

import random
from typing import List
from strategies import Strategy, Move


class NoisyStrategy(Strategy):
    """
    Decorator that wraps any strategy and introduces noise.
    With a given probability, the strategy's move will be flipped
    (COOPERATE -> DEFECT or DEFECT -> COOPERATE).
    """
    
    def __init__(self, wrapped_strategy: Strategy, noise_level: float = 0.05):
        """
        Initialize the noisy strategy decorator.
        
        Args:
            wrapped_strategy: The base strategy to wrap
            noise_level: Probability (0.0 to 1.0) of flipping a move
        """
        super().__init__()
        self.wrapped_strategy = wrapped_strategy
        self.noise_level = noise_level
        self.name = f"Noisy{wrapped_strategy.name}({int(noise_level*100)}%)"
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        """
        Get move from wrapped strategy, then potentially flip it based on noise.
        
        Args:
            my_history: This strategy's move history
            opponent_history: Opponent's move history
            
        Returns:
            Move (potentially flipped due to noise)
        """
        # Get the base move from the wrapped strategy
        base_move = self.wrapped_strategy.get_move(my_history, opponent_history)
        
        # Apply noise: flip the move with probability = noise_level
        if random.random() < self.noise_level:
            flipped_move = Move.DEFECT if base_move == Move.COOPERATE else Move.COOPERATE
            return flipped_move
        
        return base_move
    
    def reset(self):
        """Reset the wrapped strategy's state."""
        self.wrapped_strategy.reset()
