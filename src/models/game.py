"""
Module définissant le modèle Game pour gérer une partie de Planning Poker.
"""

from typing import List, Optional
from datetime import datetime
from src.models.player import Player
from src.models.backlog import Backlog
from strategies.voting_strategy import VotingStrategy


class Game:
    """
    Représente une partie de Planning Poker.

    Attributes:
        game_id (str): Identifiant unique de la partie
        players (list[Player]): Liste des joueurs
        backlog (Backlog): Backlog à estimer
        voting_strategy (VotingStrategy): Stratégie de vote utilisée
        current_round (int): Numéro du tour actuel pour la fonctionnalité
        created_at (str): Date de création
    """

    def __init__(self, game_id: str, voting_strategy: VotingStrategy):
        """
        Initialise une nouvelle partie.

        Args:
            game_id (str): Identifiant unique
            voting_strategy (VotingStrategy): Stratégie de vote
        """
        self.game_id = game_id
        self.players: List[Player] = []
        self.backlog = Backlog()
        self.voting_strategy = voting_strategy
        self.current_round = 1
        self.created_at = datetime.now().isoformat()

    def add_player(self, player: Player) -> None:
        """
        Ajoute un joueur à la partie.

        Args:
            player (Player): Joueur à ajouter

        Raises:
            ValueError: Si le pseudo existe déjà
        """
        if any(p.pseudo == player.pseudo for p in self.players):
            raise ValueError(f"Le pseudo '{player.pseudo}' est déjà pris")
        self.players.append(player)

    def all_players_ready(self) -> bool:
        """
        Vérifie si tous les joueurs ont voté.

        Returns:
            bool: True si tous les joueurs sont prêts
        """
        return len(self.players) > 0 and all(p.is_ready for p in self.players)

    def get_votes(self) -> List[int]:
        """
        Récupère tous les votes actuels (hors cartes café).

        Returns:
            list[int]: Liste des votes
        """
        return [
            p.current_vote
            for p in self.players
            if p.current_vote is not None and p.current_vote != -1
        ]

    def has_coffee_break(self) -> bool:
        """
        Vérifie si tous les joueurs ont voté café.

        Returns:
            bool: True si pause café demandée
        """
        return len(self.players) > 0 and all(
            p.current_vote == -1 for p in self.players if p.is_ready
        )

    def process_votes(self) -> Optional[int]:
        """
        Traite les votes selon la stratégie et le tour actuel.

        Returns:
            int|None: Difficulté validée ou None si pas de consensus
        """
        votes = self.get_votes()

        if not votes:
            return None

        # Premier tour : toujours unanimité
        if self.current_round == 1:
            if len(set(votes)) == 1:
                return votes[0]
            return None

        # Tours suivants : utiliser la stratégie choisie
        return self.voting_strategy.calculate_result(votes)

    def validate_current_feature(self, difficulty: int) -> None:
        """
        Valide la fonctionnalité actuelle avec la difficulté estimée.

        Args:
            difficulty (int): Difficulté validée
        """
        current_feature = self.backlog.get_current_feature()
        if current_feature:
            current_feature.add_vote_round(self.get_votes())
            current_feature.set_difficulty(difficulty)
            self.backlog.next_feature()
            self.current_round = 1
            self.reset_players_votes()

    def next_round(self) -> None:
        """Passe au tour suivant pour la même fonctionnalité."""
        current_feature = self.backlog.get_current_feature()
        if current_feature:
            current_feature.add_vote_round(self.get_votes())
        self.current_round += 1
        self.reset_players_votes()

    def reset_players_votes(self) -> None:
        """Réinitialise les votes de tous les joueurs."""
        for player in self.players:
            player.reset_vote()

    def is_game_over(self) -> bool:
        """
        Vérifie si la partie est terminée.

        Returns:
            bool: True si le backlog est complet
        """
        return self.backlog.is_complete()

    def to_dict(self) -> dict:
        """
        Convertit la partie en dictionnaire pour sauvegarde.

        Returns:
            dict: Représentation complète de la partie
        """
        return {
            "game_id": self.game_id,
            "players": [p.to_dict() for p in self.players],
            "backlog": self.backlog.to_dict(),
            "voting_strategy": self.voting_strategy.get_name(),
            "current_round": self.current_round,
            "created_at": self.created_at,
        }

    def __str__(self) -> str:
        return f"Game({self.game_id}, {len(self.players)} joueurs, {self.backlog})"
