"""
Stratégie de vote par unanimité (mode strict).
"""

from typing import List, Optional
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from strategies.voting_strategy import VotingStrategy


class UnanimityStrategy(VotingStrategy):
    """
    Stratégie stricte : tous les joueurs doivent voter la même carte.
    """

    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Valide uniquement si tous les votes sont identiques.

        Args:
            votes (list[int]): Liste des votes

        Returns:
            int|None: Vote unanime ou None
        """
        if not votes:
            return None

        if len(set(votes)) == 1:
            return votes[0]

        return None

    def get_name(self) -> str:
        return "unanimity"

    def get_description(self) -> str:
        return "Mode strict : tous les joueurs doivent voter la même valeur"
