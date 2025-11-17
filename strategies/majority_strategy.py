"""
Stratégies de vote par majorité (absolue et relative).
"""

from typing import List, Optional
from collections import Counter
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from strategies.voting_strategy import VotingStrategy


class AbsoluteMajorityStrategy(VotingStrategy):
    """
    Majorité absolue : une valeur doit avoir > 50% des votes.
    """

    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Valide si une valeur a la majorité absolue.

        Args:
            votes (list[int]): Liste des votes

        Returns:
            int|None: Valeur majoritaire ou None
        """
        if not votes:
            return None

        counter = Counter(votes)
        most_common = counter.most_common(1)[0]
        value, count = most_common

        if count > len(votes) / 2:
            return value

        return None

    def get_name(self) -> str:
        return "absolute_majority"

    def get_description(self) -> str:
        return "Majorité absolue : une valeur doit avoir plus de 50% des votes"


class RelativeMajorityStrategy(VotingStrategy):
    """
    Majorité relative : la valeur avec le plus de votes l'emporte.
    """

    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Retourne la valeur la plus votée.

        Args:
            votes (list[int]): Liste des votes

        Returns:
            int|None: Valeur la plus votée ou None
        """
        if not votes:
            return None

        counter = Counter(votes)
        most_common = counter.most_common(1)[0]
        return most_common[0]

    def get_name(self) -> str:
        return "relative_majority"

    def get_description(self) -> str:
        return "Majorité relative : la valeur avec le plus de votes l'emporte"
