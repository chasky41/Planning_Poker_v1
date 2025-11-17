"""
Contrôleur principal pour la gestion des parties de Planning Poker.
"""

from typing import Optional, Dict
import uuid
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.game import Game
from src.models.player import Player
from strategies.voting_strategy import VotingStrategy
from strategies.unanimity_strategy import UnanimityStrategy
from strategies.average_strategy import AverageStrategy
from strategies.median_strategy import MedianStrategy
from strategies.majority_strategy import (
    AbsoluteMajorityStrategy,
    RelativeMajorityStrategy,
)


class GameController:
    """
    Gère la création, le stockage et les opérations sur les parties.
    """

    # Stockage en mémoire des parties actives (clé: game_id, valeur: Game)
    _games: Dict[str, Game] = {}

    @staticmethod
    def get_available_strategies() -> Dict[str, VotingStrategy]:
        """
        Retourne toutes les stratégies de vote disponibles.

        Returns:
            dict: Dictionnaire {nom: instance de stratégie}
        """
        return {
            "unanimity": UnanimityStrategy(),
            "average": AverageStrategy(),
            "median": MedianStrategy(),
            "absolute_majority": AbsoluteMajorityStrategy(),
            "relative_majority": RelativeMajorityStrategy(),
        }

    @staticmethod
    def get_strategy_by_name(name: str) -> Optional[VotingStrategy]:
        """
        Récupère une stratégie par son nom.

        Args:
            name (str): Nom de la stratégie

        Returns:
            VotingStrategy|None: Instance de la stratégie ou None
        """
        strategies = GameController.get_available_strategies()
        return strategies.get(name)

    @staticmethod
    def create_game(strategy_name: str = "unanimity") -> Game:
        """
        Crée une nouvelle partie.

        Args:
            strategy_name (str): Nom de la stratégie de vote

        Returns:
            Game: Nouvelle instance de partie

        Raises:
            ValueError: Si la stratégie n'existe pas
        """
        strategy = GameController.get_strategy_by_name(strategy_name)
        if not strategy:
            raise ValueError(f"Stratégie inconnue: {strategy_name}")

        game_id = str(uuid.uuid4())
        game = Game(game_id, strategy)
        GameController._games[game_id] = game

        return game

    @staticmethod
    def get_game(game_id: str) -> Optional[Game]:
        """
        Récupère une partie par son ID.

        Args:
            game_id (str): Identifiant de la partie

        Returns:
            Game|None: Partie trouvée ou None
        """
        return GameController._games.get(game_id)

    @staticmethod
    def add_player_to_game(game_id: str, pseudo: str) -> Player:
        """
        Ajoute un joueur à une partie.

        Args:
            game_id (str): ID de la partie
            pseudo (str): Pseudo du joueur

        Returns:
            Player: Joueur créé

        Raises:
            ValueError: Si la partie n'existe pas ou pseudo déjà pris
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        player = Player(pseudo)
        game.add_player(player)

        return player

    @staticmethod
    def player_vote(game_id: str, pseudo: str, card_value: int) -> bool:
        """
        Enregistre le vote d'un joueur.

        Args:
            game_id (str): ID de la partie
            pseudo (str): Pseudo du joueur
            card_value (int): Valeur de la carte votée

        Returns:
            bool: True si le vote a été enregistré

        Raises:
            ValueError: Si partie ou joueur introuvable
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        player = next((p for p in game.players if p.pseudo == pseudo), None)
        if not player:
            raise ValueError(f"Joueur introuvable: {pseudo}")

        player.vote(card_value)
        return True

    @staticmethod
    def process_round(game_id: str) -> Dict:
        """
        Traite un tour de vote et détermine si la fonctionnalité est validée.

        Args:
            game_id (str): ID de la partie

        Returns:
            dict: Résultat du traitement {
                'validated': bool,
                'difficulty': int|None,
                'coffee_break': bool,
                'round': int,
                'votes': list
            }

        Raises:
            ValueError: Si la partie n'existe pas
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        # Vérifier pause café
        if game.has_coffee_break():
            return {
                "validated": False,
                "difficulty": None,
                "coffee_break": True,
                "round": game.current_round,
                "votes": [],
            }

        # Traiter les votes
        votes = game.get_votes()
        difficulty = game.process_votes()

        if difficulty is not None:
            # Fonctionnalité validée
            game.validate_current_feature(difficulty)
            return {
                "validated": True,
                "difficulty": difficulty,
                "coffee_break": False,
                "round": game.current_round - 1,  # -1 car déjà incrémenté
                "votes": votes,
                "game_over": game.is_game_over(),
            }
        else:
            # Pas de consensus, nouveau tour
            game.next_round()
            return {
                "validated": False,
                "difficulty": None,
                "coffee_break": False,
                "round": game.current_round - 1,
                "votes": votes,
                "game_over": False,
            }

    @staticmethod
    def get_game_state(game_id: str) -> Dict:
        """
        Récupère l'état actuel de la partie.

        Args:
            game_id (str): ID de la partie

        Returns:
            dict: État de la partie
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        current_feature = game.backlog.get_current_feature()
        validated, total = game.backlog.get_progress()

        return {
            "game_id": game.game_id,
            "players": [p.to_dict() for p in game.players],
            "current_feature": current_feature.to_dict() if current_feature else None,
            "current_round": game.current_round,
            "progress": {
                "validated": validated,
                "total": total,
                "percentage": (validated / total * 100) if total > 0 else 0,
            },
            "all_ready": game.all_players_ready(),
            "game_over": game.is_game_over(),
            "strategy": game.voting_strategy.get_name(),
        }

    @staticmethod
    def delete_game(game_id: str) -> bool:
        """
        Supprime une partie.

        Args:
            game_id (str): ID de la partie

        Returns:
            bool: True si supprimée
        """
        if game_id in GameController._games:
            del GameController._games[game_id]
            return True
        return False

    @staticmethod
    def list_active_games() -> list:
        """
        Liste toutes les parties actives.

        Returns:
            list: Liste des IDs de parties actives
        """
        return list(GameController._games.keys())
