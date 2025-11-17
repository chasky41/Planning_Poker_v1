"""
Interface abstraite pour les stratégies de vote.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

class VotingStrategy(ABC):
    """
    Classe abstraite définissant l'interface pour les stratégies de vote.
    """
    
    @abstractmethod
    def calculate_result(self, votes: List[int]) -> Optional[int]:
        """
        Calcule le résultat selon la stratégie de vote.
        
        Args:
            votes (list[int]): Liste des votes
            
        Returns:
            int|None: Résultat du vote ou None si pas de consensus
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Retourne le nom de la stratégie.
        
        Returns:
            str: Nom de la stratégie
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """
        Retourne la description de la stratégie.
        
        Returns:
            str: Description de la règle
        """
        pass