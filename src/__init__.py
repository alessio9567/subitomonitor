"""
Subito Monitor Bot - Package initializer
"""
__version__ = "1.0.0"
__author__ = "Your Name"
__description__ = "Telegram bot for monitoring deals on Subito.it collector items"

from src.db import DatabaseManager
from src.scraper import SubitoScraper
from src.evaluator import GrokEvaluator
from src.notifier import AlertFormatter

__all__ = [
    'DatabaseManager',
    'SubitoScraper',
    'GrokEvaluator',
    'AlertFormatter'
]
