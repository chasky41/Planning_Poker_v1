"""
Module définissant le modèle Feature pour une fonctionnalité du backlog.
"""

class Feature:
    """
    Représente une fonctionnalité à estimer dans le backlog.
    
    Attributes:
        name (str): Nom de la fonctionnalité
        description (str): Description détaillée
        estimated_difficulty (int|None): Difficulté estimée après validation
        votes_history (list): Historique des votes pour cette fonctionnalité
    """
    
    def __init__(self, name: str, description: str = ""):
        """
        Initialise une nouvelle fonctionnalité.
        
        Args:
            name (str): Nom de la fonctionnalité
            description (str): Description (optionnel)
        """
        if not name or not name.strip():
            raise ValueError("Le nom de la fonctionnalité ne peut pas être vide")
        
        self.name = name.strip()
        self.description = description.strip()
        self.estimated_difficulty = None
        self.votes_history = []
    
    def add_vote_round(self, votes: list[int]) -> None:
        """
        Ajoute un tour de vote à l'historique.
        
        Args:
            votes (list[int]): Liste des votes du tour
        """
        self.votes_history.append(votes.copy())
    
    def set_difficulty(self, difficulty: int) -> None:
        """
        Définit la difficulté estimée finale.
        
        Args:
            difficulty (int): Difficulté validée
        """
        self.estimated_difficulty = difficulty
    
    def is_validated(self) -> bool:
        """
        Vérifie si la fonctionnalité a été validée.
        
        Returns:
            bool: True si une difficulté a été attribuée
        """
        return self.estimated_difficulty is not None
    
    def to_dict(self) -> dict:
        """
        Convertit la fonctionnalité en dictionnaire.
        
        Returns:
            dict: Représentation de la fonctionnalité
        """
        return {
            "name": self.name,
            "description": self.description,
            "estimated_difficulty": self.estimated_difficulty,
            "votes_history": self.votes_history
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Feature':
        """
        Crée une fonctionnalité à partir d'un dictionnaire.
        
        Args:
            data (dict): Données de la fonctionnalité
            
        Returns:
            Feature: Instance de la fonctionnalité
        """
        feature = cls(data["name"], data.get("description", ""))
        feature.estimated_difficulty = data.get("estimated_difficulty")
        feature.votes_history = data.get("votes_history", [])
        return feature
    
    def __str__(self) -> str:
        status = f"validée ({self.estimated_difficulty})" if self.is_validated() else "en cours"
        return f"Feature({self.name}, {status})"