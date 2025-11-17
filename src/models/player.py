"""
Module définissant le modèle Player pour un joueur de Planning Poker.
"""

class Player:
    """
    Représente un joueur dans une partie de Planning Poker.
    
    Attributes:
        pseudo (str): Nom unique du joueur
        current_vote (int|None): Vote actuel du joueur (None si pas encore voté)
        is_ready (bool): Indique si le joueur a voté
    """
    
    def __init__(self, pseudo: str):
        """
        Initialise un nouveau joueur.
        
        Args:
            pseudo (str): Nom unique du joueur
            
        Raises:
            ValueError: Si le pseudo est vide
        """
        if not pseudo or not pseudo.strip():
            raise ValueError("Le pseudo ne peut pas être vide")
        
        self.pseudo = pseudo.strip()
        self.current_vote = None
        self.is_ready = False
    
    def vote(self, card_value: int) -> None:
        """
        Enregistre le vote du joueur.
        
        Args:
            card_value (int): Valeur de la carte choisie (0, 1, 2, 3, 5, 8, 13, 20, 40, 100, -1 pour café)
            
        Raises:
            ValueError: Si la valeur de la carte n'est pas valide
        """
        valid_cards = [0, 1, 2, 3, 5, 8, 13, 20, 40, 100, -1]
        if card_value not in valid_cards:
            raise ValueError(f"Carte invalide: {card_value}")
        
        self.current_vote = card_value
        self.is_ready = True
    
    def reset_vote(self) -> None:
        """Réinitialise le vote du joueur pour un nouveau tour."""
        self.current_vote = None
        self.is_ready = False
    
    def to_dict(self) -> dict:
        """
        Convertit le joueur en dictionnaire pour sérialisation JSON.
        
        Returns:
            dict: Représentation du joueur
        """
        return {
            "pseudo": self.pseudo,
            "current_vote": self.current_vote,
            "is_ready": self.is_ready
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Player':
        """
        Crée un joueur à partir d'un dictionnaire.
        
        Args:
            data (dict): Données du joueur
            
        Returns:
            Player: Instance du joueur
        """
        player = cls(data["pseudo"])
        player.current_vote = data.get("current_vote")
        player.is_ready = data.get("is_ready", False)
        return player
    
    def __str__(self) -> str:
        return f"Player({self.pseudo}, vote={self.current_vote})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Player):
            return False
        return self.pseudo == other.pseudo