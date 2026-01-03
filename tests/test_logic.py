"""
Comprehensive Unit Testing Suite
Tests for payoff matrix, strategy logic, noise, and evolution mechanics.
"""

import unittest
import random
from unittest.mock import patch
from strategies import (
    Move, Strategy, TitForTat, AlwaysDefect, AlwaysCooperate,
    GrimTrigger, TitForTwoTats, Joss, GenerousTitForTat, GoByMajority
)
from decorators import NoisyStrategy
from engine import PayoffMatrix, Game, Tournament, EvolutionEngine


class TestPayoffMatrix(unittest.TestCase):
    """Test the payoff matrix calculations."""
    
    def setUp(self):
        """Set up a standard payoff matrix."""
        self.payoff = PayoffMatrix()
    
    def test_mutual_cooperation(self):
        """Test (C, C) yields R=3 points."""
        score = self.payoff.get_payoff(Move.COOPERATE, Move.COOPERATE)
        self.assertEqual(score, 3)
    
    def test_sucker_payoff(self):
        """Test (C, D) yields S=0 points."""
        score = self.payoff.get_payoff(Move.COOPERATE, Move.DEFECT)
        self.assertEqual(score, 0)
    
    def test_temptation_payoff(self):
        """Test (D, C) yields T=5 points."""
        score = self.payoff.get_payoff(Move.DEFECT, Move.COOPERATE)
        self.assertEqual(score, 5)
    
    def test_mutual_defection(self):
        """Test (D, D) yields P=1 point."""
        score = self.payoff.get_payoff(Move.DEFECT, Move.DEFECT)
        self.assertEqual(score, 1)
    
    def test_2r_greater_than_t_plus_s(self):
        """Test that 2R > T + S for evolutionary stability."""
        two_r = 2 * self.payoff.R
        t_plus_s = self.payoff.T + self.payoff.S
        self.assertGreater(two_r, t_plus_s,
                          f"2R ({two_r}) should be > T+S ({t_plus_s})")


class TestStrategyLogic(unittest.TestCase):
    """Test the logic of individual strategies."""
    
    def test_tit_for_tat_first_move(self):
        """Test TFT starts with cooperation."""
        tft = TitForTat()
        move = tft.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)
    
    def test_tit_for_tat_mimics_cooperation(self):
        """Test TFT cooperates after opponent cooperates."""
        tft = TitForTat()
        move = tft.get_move([Move.COOPERATE], [Move.COOPERATE])
        self.assertEqual(move, Move.COOPERATE)
    
    def test_tit_for_tat_mimics_defection(self):
        """Test TFT defects immediately after opponent defects."""
        tft = TitForTat()
        move = tft.get_move([Move.COOPERATE], [Move.DEFECT])
        self.assertEqual(move, Move.DEFECT)
    
    def test_always_defect(self):
        """Test AlwaysDefect always returns DEFECT."""
        ad = AlwaysDefect()
        self.assertEqual(ad.get_move([], []), Move.DEFECT)
        self.assertEqual(ad.get_move([Move.COOPERATE], [Move.COOPERATE]), Move.DEFECT)
        self.assertEqual(ad.get_move([Move.DEFECT], [Move.DEFECT]), Move.DEFECT)
    
    def test_always_cooperate(self):
        """Test AlwaysCooperate always returns COOPERATE."""
        ac = AlwaysCooperate()
        self.assertEqual(ac.get_move([], []), Move.COOPERATE)
        self.assertEqual(ac.get_move([Move.COOPERATE], [Move.COOPERATE]), Move.COOPERATE)
        self.assertEqual(ac.get_move([Move.DEFECT], [Move.DEFECT]), Move.COOPERATE)
    
    def test_grim_trigger_cooperates_initially(self):
        """Test GrimTrigger starts with cooperation."""
        grim = GrimTrigger()
        move = grim.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)
    
    def test_grim_trigger_never_forgives(self):
        """Test GrimTrigger never returns to cooperation after first defection."""
        grim = GrimTrigger()
        # First defection triggers
        grim.get_move([Move.COOPERATE], [Move.DEFECT])
        
        # Should defect forever after
        for _ in range(10):
            move = grim.get_move([Move.DEFECT], [Move.COOPERATE])
            self.assertEqual(move, Move.DEFECT)
    
    def test_tit_for_two_tats_forgives_single_defection(self):
        """Test TF2T only defects after two consecutive defections."""
        tf2t = TitForTwoTats()
        
        # First defection - should still cooperate
        move = tf2t.get_move([Move.COOPERATE], [Move.DEFECT])
        self.assertEqual(move, Move.COOPERATE)
        
        # Second consecutive defection - now defect
        move = tf2t.get_move([Move.COOPERATE, Move.COOPERATE], 
                            [Move.DEFECT, Move.DEFECT])
        self.assertEqual(move, Move.DEFECT)
    
    def test_go_by_majority_threshold(self):
        """Test GoByMajority uses 50% cooperation threshold."""
        gbm = GoByMajority()
        
        # Exactly 50% cooperation -> should cooperate
        history = [Move.COOPERATE, Move.DEFECT]
        move = gbm.get_move([], history)
        self.assertEqual(move, Move.COOPERATE)
        
        # Less than 50% cooperation -> should defect
        history = [Move.COOPERATE, Move.DEFECT, Move.DEFECT]
        move = gbm.get_move([], history)
        self.assertEqual(move, Move.DEFECT)


class TestNoisyStrategy(unittest.TestCase):
    """Test the NoisyStrategy decorator."""
    
    def test_noisy_strategy_wraps_correctly(self):
        """Test that NoisyStrategy wraps a base strategy."""
        base = AlwaysCooperate()
        noisy = NoisyStrategy(base, noise_level=0.0)  # No noise
        
        # With 0 noise, should behave exactly like base
        move = noisy.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)
    
    @patch('random.random')
    def test_noisy_strategy_flips_cooperate_to_defect(self, mock_random):
        """Test noise correctly flips COOPERATE to DEFECT."""
        base = AlwaysCooperate()
        noisy = NoisyStrategy(base, noise_level=0.05)
        
        # Mock random to trigger noise (< 0.05)
        mock_random.return_value = 0.01
        move = noisy.get_move([], [])
        self.assertEqual(move, Move.DEFECT)  # Flipped
    
    @patch('random.random')
    def test_noisy_strategy_flips_defect_to_cooperate(self, mock_random):
        """Test noise correctly flips DEFECT to COOPERATE."""
        base = AlwaysDefect()
        noisy = NoisyStrategy(base, noise_level=0.05)
        
        # Mock random to trigger noise (< 0.05)
        mock_random.return_value = 0.01
        move = noisy.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)  # Flipped
    
    @patch('random.random')
    def test_noisy_strategy_no_flip_when_above_threshold(self, mock_random):
        """Test no flip when random value is above noise threshold."""
        base = AlwaysCooperate()
        noisy = NoisyStrategy(base, noise_level=0.05)
        
        # Mock random to NOT trigger noise (>= 0.05)
        mock_random.return_value = 0.10
        move = noisy.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)  # Not flipped


class TestGame(unittest.TestCase):
    """Test the Game engine."""
    
    def test_game_runs_correct_rounds(self):
        """Test that a game runs the specified number of rounds."""
        game = Game(AlwaysCooperate(), AlwaysDefect(), rounds=10)
        game.play()
        
        self.assertEqual(len(game.history1), 10)
        self.assertEqual(len(game.history2), 10)
    
    def test_game_mutual_cooperation_scores(self):
        """Test scoring for mutual cooperation."""
        game = Game(AlwaysCooperate(), AlwaysCooperate(), rounds=10)
        score1, score2 = game.play()
        
        # Both should get 3 points per round
        self.assertEqual(score1, 30)
        self.assertEqual(score2, 30)
    
    def test_game_defector_vs_cooperator(self):
        """Test scoring when defector plays cooperator."""
        game = Game(AlwaysDefect(), AlwaysCooperate(), rounds=10)
        score1, score2 = game.play()
        
        # Defector gets 5 per round, cooperator gets 0
        self.assertEqual(score1, 50)
        self.assertEqual(score2, 0)
    
    def test_game_tracks_cooperations(self):
        """Test that games correctly track cooperation counts."""
        game = Game(AlwaysCooperate(), AlwaysDefect(), rounds=10)
        game.play()
        
        self.assertEqual(game.cooperations1, 10)
        self.assertEqual(game.cooperations2, 0)
        self.assertEqual(game.defections1, 0)
        self.assertEqual(game.defections2, 10)


class TestTournament(unittest.TestCase):
    """Test the Tournament system."""
    
    def test_tournament_round_robin(self):
        """Test that tournament runs round-robin (everyone plays everyone)."""
        strategies = [TitForTat(), AlwaysDefect(), AlwaysCooperate()]
        tournament = Tournament(strategies, rounds_per_match=10)
        results = tournament.run()
        
        # Each strategy should play 2 matches (against the other 2)
        for strategy_name in results:
            self.assertEqual(results[strategy_name]['matches'], 2)
    
    def test_tournament_calculates_averages(self):
        """Test that tournament calculates average scores."""
        strategies = [AlwaysCooperate(), AlwaysCooperate()]
        tournament = Tournament(strategies, rounds_per_match=10)
        results = tournament.run()
        
        # Both should average 30 points (3 per round * 10 rounds)
        for strategy_name in results:
            self.assertEqual(results[strategy_name]['average_score'], 30.0)


class TestEvolution(unittest.TestCase):
    """Test the Evolution engine."""
    
    def test_evolution_maintains_population_size(self):
        """Test that evolution maintains constant population after cull/reproduce."""
        initial_pop = [TitForTat() for _ in range(10)] + \
                      [AlwaysDefect() for _ in range(10)]
        
        engine = EvolutionEngine(initial_pop, rounds_per_match=10)
        initial_size = len(engine.population)
        
        engine.run_generation()
        
        self.assertEqual(len(engine.population), initial_size)
    
    def test_evolution_increments_generation(self):
        """Test that generation counter increments."""
        initial_pop = [TitForTat() for _ in range(5)]
        engine = EvolutionEngine(initial_pop, rounds_per_match=10)
        
        self.assertEqual(engine.generation, 0)
        engine.run_generation()
        self.assertEqual(engine.generation, 1)
        engine.run_generation()
        self.assertEqual(engine.generation, 2)
    
    def test_evolution_records_history(self):
        """Test that evolution records generation history."""
        initial_pop = [TitForTat() for _ in range(5)]
        engine = EvolutionEngine(initial_pop, rounds_per_match=10)
        
        engine.run_evolution(generations=3)
        
        self.assertEqual(len(engine.history), 3)
        self.assertEqual(engine.history[0]['generation'], 1)
        self.assertEqual(engine.history[2]['generation'], 3)


class TestStrategyReset(unittest.TestCase):
    """Test that strategies reset their state properly."""
    
    def test_grim_trigger_resets(self):
        """Test that GrimTrigger resets its triggered state."""
        grim = GrimTrigger()
        
        # Trigger it
        grim.get_move([Move.COOPERATE], [Move.DEFECT])
        self.assertTrue(grim.triggered)
        
        # Reset
        grim.reset()
        self.assertFalse(grim.triggered)
        
        # Should cooperate again
        move = grim.get_move([], [])
        self.assertEqual(move, Move.COOPERATE)


if __name__ == '__main__':
    # Run all tests with verbose output
    unittest.main(verbosity=2)
