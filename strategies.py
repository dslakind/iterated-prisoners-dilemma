"""
Iterated Prisoner's Dilemma - Strategy Library
Implements the Strategy Pattern with an Abstract Base Class and all historic strategies.
"""

from abc import ABC, abstractmethod
from enum import Enum
import random
from typing import List


class Move(Enum):
    """Represents a player's move in the Prisoner's Dilemma."""
    COOPERATE = 'C'
    DEFECT = 'D'
    
    def __str__(self):
        return self.value


class Strategy(ABC):
    """
    Abstract Base Class for all IPD strategies.
    Every strategy must implement get_move() to determine its next action.
    """
    
    def __init__(self):
        self.name = self.__class__.__name__
    
    @abstractmethod
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        """
        Determine the next move based on game history.
        
        Args:
            my_history: List of this strategy's previous moves
            opponent_history: List of opponent's previous moves
            
        Returns:
            Move.COOPERATE or Move.DEFECT
        """
        pass
    
    def reset(self):
        """Reset any internal state. Override if strategy maintains state."""
        pass


class TitForTat(Strategy):
    """
    Starts with COOPERATE, then mimics the opponent's last move.
    The classic "nice, retaliatory, forgiving" strategy.
    """
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if not opponent_history:
            return Move.COOPERATE
        return opponent_history[-1]


class AlwaysDefect(Strategy):
    """Always returns DEFECT. The purely selfish strategy."""
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        return Move.DEFECT


class AlwaysCooperate(Strategy):
    """Always returns COOPERATE. The purely altruistic strategy."""
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        return Move.COOPERATE


class GrimTrigger(Strategy):
    """
    Cooperates until the opponent defects once, then defects forever.
    Unforgiving strategy that holds grudges.
    """
    
    def __init__(self):
        super().__init__()
        self.triggered = False
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if self.triggered:
            return Move.DEFECT
        
        if Move.DEFECT in opponent_history:
            self.triggered = True
            return Move.DEFECT
        
        return Move.COOPERATE
    
    def reset(self):
        self.triggered = False


class TitForTwoTats(Strategy):
    """
    Only defects if the opponent's last two moves were DEFECT.
    More forgiving than Tit-for-Tat.
    """
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if len(opponent_history) < 2:
            return Move.COOPERATE
        
        if opponent_history[-1] == Move.DEFECT and opponent_history[-2] == Move.DEFECT:
            return Move.DEFECT
        
        return Move.COOPERATE


class Joss(Strategy):
    """
    Tit-for-Tat logic, but with a 10% chance of a "sneaky" defection
    after an opponent cooperates.
    """
    
    def __init__(self, sneaky_probability: float = 0.1):
        super().__init__()
        self.sneaky_probability = sneaky_probability
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if not opponent_history:
            return Move.COOPERATE
        
        # Follow Tit-for-Tat logic
        base_move = opponent_history[-1]
        
        # If opponent cooperated, 10% chance to defect anyway
        if base_move == Move.COOPERATE and random.random() < self.sneaky_probability:
            return Move.DEFECT
        
        return base_move


class GenerousTitForTat(Strategy):
    """
    Tit-for-Tat logic, but with a 10% chance of cooperating even if
    the opponent just defected (to break "death spirals").
    """
    
    def __init__(self, forgiveness_probability: float = 0.1):
        super().__init__()
        self.forgiveness_probability = forgiveness_probability
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if not opponent_history:
            return Move.COOPERATE
        
        # Follow Tit-for-Tat logic
        base_move = opponent_history[-1]
        
        # If opponent defected, 10% chance to forgive and cooperate
        if base_move == Move.DEFECT and random.random() < self.forgiveness_probability:
            return Move.COOPERATE
        
        return base_move


class GoByMajority(Strategy):
    """
    Cooperates if the opponent has cooperated more than or equal to
    50% of the time in the past.
    """
    
    def get_move(self, my_history: List[Move], opponent_history: List[Move]) -> Move:
        if not opponent_history:
            return Move.COOPERATE
        
        cooperations = opponent_history.count(Move.COOPERATE)
        cooperation_rate = cooperations / len(opponent_history)
        
        if cooperation_rate >= 0.5:
            return Move.COOPERATE
        return Move.DEFECT


# Registry of all available strategies for easy access
ALL_STRATEGIES = [
    TitForTat,
    AlwaysDefect,
    AlwaysCooperate,
    GrimTrigger,
    TitForTwoTats,
    Joss,
    GenerousTitForTat,
    GoByMajority
]
