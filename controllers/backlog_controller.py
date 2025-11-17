"""
Contrôleur pour la gestion du backlog.
"""

from typing import List, Dict
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.backlog import Backlog
from src.models.feature import Feature
from controllers.game_controller import GameController


class BacklogController:
    """
    Gère les opérations sur le backlog d'une partie.
    """

    @staticmethod
    def load_backlog_from_dict(game_id: str, backlog_data: Dict) -> bool:
        """
        Charge un backlog depuis un dictionnaire.

        Args:
            game_id (str): ID de la partie
            backlog_data (dict): Données du backlog au format JSON

        Returns:
            bool: True si chargé avec succès

        Raises:
            ValueError: Si la partie n'existe pas
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        backlog = Backlog.from_dict(backlog_data)
        game.backlog = backlog

        return True

    @staticmethod
    def load_backlog_from_features_list(
        game_id: str, features_data: List[Dict]
    ) -> bool:
        """
        Charge un backlog depuis une liste de fonctionnalités.

        Args:
            game_id (str): ID de la partie
            features_data (list): Liste de dictionnaires {name, description}

        Returns:
            bool: True si chargé avec succès

        Example:
            features_data = [
                {"name": "Login", "description": "Page de connexion"},
                {"name": "Dashboard", "description": "Tableau de bord"}
            ]
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        for feature_data in features_data:
            feature = Feature(
                name=feature_data.get("name", ""),
                description=feature_data.get("description", ""),
            )
            game.backlog.add_feature(feature)

        return True

    @staticmethod
    def add_feature(game_id: str, name: str, description: str = "") -> Feature:
        """
        Ajoute une fonctionnalité au backlog.

        Args:
            game_id (str): ID de la partie
            name (str): Nom de la fonctionnalité
            description (str): Description

        Returns:
            Feature: Fonctionnalité créée
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        feature = Feature(name, description)
        game.backlog.add_feature(feature)

        return feature

    @staticmethod
    def get_current_feature(game_id: str) -> Dict:
        """
        Récupère la fonctionnalité en cours.

        Args:
            game_id (str): ID de la partie

        Returns:
            dict: Données de la fonctionnalité ou None
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        feature = game.backlog.get_current_feature()
        return feature.to_dict() if feature else None

    @staticmethod
    def get_backlog_summary(game_id: str) -> Dict:
        """
        Récupère un résumé du backlog.

        Args:
            game_id (str): ID de la partie

        Returns:
            dict: Résumé du backlog
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        validated, total = game.backlog.get_progress()

        return {
            "total_features": total,
            "validated_features": validated,
            "remaining_features": total - validated,
            "percentage": (validated / total * 100) if total > 0 else 0,
            "features": [f.to_dict() for f in game.backlog.features],
        }

    @staticmethod
    def export_final_backlog(game_id: str) -> Dict:
        """
        Exporte le backlog final avec toutes les estimations.

        Args:
            game_id (str): ID de la partie

        Returns:
            dict: Backlog complet pour export JSON
        """
        game = GameController.get_game(game_id)
        if not game:
            raise ValueError(f"Partie introuvable: {game_id}")

        return {
            "game_id": game.game_id,
            "strategy": game.voting_strategy.get_name(),
            "created_at": game.created_at,
            "players": [p.pseudo for p in game.players],
            "features": [
                {
                    "name": f.name,
                    "description": f.description,
                    "estimated_difficulty": f.estimated_difficulty,
                    "votes_history": f.votes_history,
                }
                for f in game.backlog.features
            ],
        }
