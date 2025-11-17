"""
Module définissant le modèle Backlog pour gérer la liste des fonctionnalités.
"""

from typing import List, Optional
from src.models.feature import Feature

class Backlog:
    """
    Gère la liste des fonctionnalités à estimer.
    
    Attributes:
        features (list[Feature]): Liste des fonctionnalités
        current_index (int): Index de la fonctionnalité en cours
    """
    
    def __init__(self):
        """Initialise un backlog vide."""
        self.features: List[Feature] = []
        self.current_index = 0
    
    def add_feature(self, feature: Feature) -> None:
        """
        Ajoute une fonctionnalité au backlog.
        
        Args:
            feature (Feature): Fonctionnalité à ajouter
        """
        self.features.append(feature)
    
    def get_current_feature(self) -> Optional[Feature]:
        """
        Retourne la fonctionnalité en cours d'estimation.
        
        Returns:
            Feature|None: Fonctionnalité actuelle ou None si terminé
        """
        if 0 <= self.current_index < len(self.features):
            return self.features[self.current_index]
        return None
    
    def next_feature(self) -> Optional[Feature]:
        """
        Passe à la fonctionnalité suivante.
        
        Returns:
            Feature|None: Prochaine fonctionnalité ou None si terminé
        """
        self.current_index += 1
        return self.get_current_feature()
    
    def is_complete(self) -> bool:
        """
        Vérifie si toutes les fonctionnalités ont été validées.
        
        Returns:
            bool: True si le backlog est terminé
        """
        return self.current_index >= len(self.features)
    
    def get_progress(self) -> tuple[int, int]:
        """
        Retourne la progression du backlog.
        
        Returns:
            tuple: (fonctionnalités validées, total fonctionnalités)
        """
        validated = sum(1 for f in self.features if f.is_validated())
        return (validated, len(self.features))
    
    def to_dict(self) -> dict:
        """
        Convertit le backlog en dictionnaire.
        
        Returns:
            dict: Représentation du backlog
        """
        return {
            "features": [f.to_dict() for f in self.features],
            "current_index": self.current_index
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Backlog':
        """
        Crée un backlog à partir d'un dictionnaire.
        
        Args:
            data (dict): Données du backlog
            
        Returns:
            Backlog: Instance du backlog
        """
        backlog = cls()
        backlog.features = [Feature.from_dict(f) for f in data.get("features", [])]
        backlog.current_index = data.get("current_index", 0)
        return backlog
    
    def __len__(self) -> int:
        return len(self.features)
    
    def __str__(self) -> str:
        validated, total = self.get_progress()
        return f"Backlog({validated}/{total} validées)"