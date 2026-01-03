"""
CSV Data Export System
Exports simulation results for external analysis in Excel, R, or Python.
"""

import csv
import os
from typing import List, Dict
from datetime import datetime


class ResultsExporter:
    """
    Handles export of simulation data to CSV format.
    """
    
    def __init__(self, output_dir: str = "."):
        """
        Initialize the exporter.
        
        Args:
            output_dir: Directory to save CSV files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_evolution_history(self, history: List[Dict], 
                                 filename: str = "results.csv") -> str:
        """
        Export evolution history to CSV.
        
        Args:
            history: List of generation statistics from EvolutionEngine
            filename: Output filename
            
        Returns:
            Path to the created CSV file
        """
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', newline='') as csvfile:
            fieldnames = [
                'Generation',
                'StrategyName',
                'PopulationCount',
                'AverageScore',
                'TotalCooperations',
                'TotalDefections'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # Write a row for each strategy in each generation
            for gen_data in history:
                generation = gen_data['generation']
                
                for strategy_name, stats in gen_data['strategies'].items():
                    writer.writerow({
                        'Generation': generation,
                        'StrategyName': strategy_name,
                        'PopulationCount': stats['count'],
                        'AverageScore': f"{stats['average_score']:.2f}",
                        'TotalCooperations': stats['total_cooperations'],
                        'TotalDefections': stats['total_defections']
                    })
        
        return filepath
    
    def export_tournament_results(self, results: Dict[str, dict],
                                  filename: str = "tournament_results.csv") -> str:
        """
        Export single tournament results to CSV.
        
        Args:
            results: Tournament results dictionary
            filename: Output filename
            
        Returns:
            Path to the created CSV file
        """
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', newline='') as csvfile:
            fieldnames = [
                'StrategyName',
                'TotalScore',
                'AverageScore',
                'Matches',
                'TotalCooperations',
                'TotalDefections'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # Sort by average score (descending)
            sorted_results = sorted(
                results.items(),
                key=lambda x: x[1].get('average_score', 0),
                reverse=True
            )
            
            for strategy_name, stats in sorted_results:
                writer.writerow({
                    'StrategyName': strategy_name,
                    'TotalScore': stats['total_score'],
                    'AverageScore': f"{stats.get('average_score', 0):.2f}",
                    'Matches': stats['matches'],
                    'TotalCooperations': stats['cooperations'],
                    'TotalDefections': stats['defections']
                })
        
        return filepath
    
    def export_final_population(self, population: List, 
                               filename: str = "final_population.csv") -> str:
        """
        Export final population composition to CSV.
        
        Args:
            population: List of strategy instances
            filename: Output filename
            
        Returns:
            Path to the created CSV file
        """
        filepath = os.path.join(self.output_dir, filename)
        
        # Count each strategy type
        strategy_counts = {}
        for strategy in population:
            strategy_counts[strategy.name] = strategy_counts.get(strategy.name, 0) + 1
        
        with open(filepath, 'w', newline='') as csvfile:
            fieldnames = ['StrategyName', 'Count', 'Percentage']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            total = len(population)
            
            # Sort by count (descending)
            sorted_counts = sorted(
                strategy_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )
            
            for strategy_name, count in sorted_counts:
                percentage = (count / total * 100) if total > 0 else 0
                writer.writerow({
                    'StrategyName': strategy_name,
                    'Count': count,
                    'Percentage': f"{percentage:.1f}%"
                })
        
        return filepath


def create_timestamped_filename(base_name: str, extension: str = "csv") -> str:
    """
    Create a filename with timestamp.
    
    Args:
        base_name: Base name for the file
        extension: File extension (without dot)
        
    Returns:
        Filename with timestamp
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{base_name}_{timestamp}.{extension}"
