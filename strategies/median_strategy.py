"""
Stratégie de vote par médiane.
"""

from typing import List, Optional
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from strategies.voting_strategy import VotingStrategy
import statistics


class MedianStrategy(VotingStrategy):
    """
    Calcule la médiane des votes.
    """

    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Calcule la médiane des votes.

        Args:
            votes (list[int]): Liste des votes

        Returns:
            int|None: Médiane ou None si liste vide
        """
        if not votes:
            return None

        median = statistics.median(votes)
        return round(median)

    def get_name(self) -> str:
        return "median"

    def get_description(self) -> str:
        return "Médiane des votes"
