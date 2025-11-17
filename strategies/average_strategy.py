"""
Stratégie de vote par moyenne.
"""

from typing import List, Optional
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from strategies.voting_strategy import VotingStrategy


class AverageStrategy(VotingStrategy):
    """
    Calcule la moyenne des votes (arrondie à l'entier le plus proche).
    """

    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Calcule la moyenne des votes.

        Args:
            votes (list[int]): Liste des votes

        Returns:
            int|None: Moyenne arrondie ou None si liste vide
        """
        if not votes:
            return None

        average = sum(votes) / len(votes)
        return round(average)

    def get_name(self) -> str:
        return "average"

    def get_description(self) -> str:
        return "Moyenne des votes (arrondie)"
