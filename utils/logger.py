"""
Logging System Configuration
Sets up comprehensive logging for verification and troubleshooting.
"""

import logging
import os
from datetime import datetime


def setup_logger(log_dir: str = "logs", log_filename: str = "log.txt",
                 console_level: int = logging.INFO,
                 file_level: int = logging.DEBUG) -> logging.Logger:
    """
    Configure the logging system for IPD simulation.
    
    Args:
        log_dir: Directory to store log files
        log_filename: Name of the log file
        console_level: Logging level for console output
        file_level: Logging level for file output
        
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    os.makedirs(log_dir, exist_ok=True)
    
    # Full path to log file
    log_path = os.path.join(log_dir, log_filename)
    
    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)  # Capture everything, filter at handler level
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # File handler - detailed logs for debugging
    file_handler = logging.FileHandler(log_path, mode='w')  # 'w' to overwrite each run
    file_handler.setLevel(file_level)
    file_formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler - summary information
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_formatter = logging.Formatter(
        '[%(levelname)s] %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Log the start of a new session
    logger.info("=" * 70)
    logger.info(f"IPD Simulation Started - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 70)
    
    return logger


def log_simulation_summary(total_generations: int, initial_pop: int, 
                          final_pop: int, runtime: float):
    """
    Log a summary of the completed simulation.
    
    Args:
        total_generations: Number of generations simulated
        initial_pop: Initial population size
        final_pop: Final population size
        runtime: Total runtime in seconds
    """
    logger = logging.getLogger()
    logger.info("=" * 70)
    logger.info("SIMULATION SUMMARY")
    logger.info("=" * 70)
    logger.info(f"Total Generations: {total_generations}")
    logger.info(f"Initial Population: {initial_pop}")
    logger.info(f"Final Population: {final_pop}")
    logger.info(f"Runtime: {runtime:.2f} seconds")
    logger.info("=" * 70)
