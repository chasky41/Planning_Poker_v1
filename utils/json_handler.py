"""
Gestionnaire pour les opérations JSON (sauvegarde/chargement).
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.game import Game
from controllers.game_controller import GameController


class JSONHandler:
    """
    Gère la persistance des parties en JSON.
    """

    SAVE_DIR = "data/saves"
    EXPORT_DIR = "data/exports"

    @staticmethod
    def ensure_directories():
        """Crée les répertoires de sauvegarde s'ils n'existent pas."""
        os.makedirs(JSONHandler.SAVE_DIR, exist_ok=True)
        os.makedirs(JSONHandler.EXPORT_DIR, exist_ok=True)

    @staticmethod
    def save_game(game: Game, filename: Optional[str] = None) -> str:
        """
        Sauvegarde une partie en JSON (pour reprise après pause café).

        Args:
            game (Game): Partie à sauvegarder
            filename (str): Nom du fichier (optionnel)

        Returns:
            str: Chemin du fichier créé
        """
        JSONHandler.ensure_directories()

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"save_{game.game_id}_{timestamp}.json"

        filepath = os.path.join(JSONHandler.SAVE_DIR, filename)

        game_data = game.to_dict()

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(game_data, f, indent=2, ensure_ascii=False)

        return filepath

    @staticmethod
    def load_game(filepath: str) -> Game:
        """
        Charge une partie depuis un fichier JSON.

        Args:
            filepath (str): Chemin du fichier

        Returns:
            Game: Partie restaurée

        Raises:
            FileNotFoundError: Si le fichier n'existe pas
            ValueError: Si le JSON est invalide
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier introuvable: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            game_data = json.load(f)

        # Recréer la partie
        strategy = GameController.get_strategy_by_name(game_data["voting_strategy"])
        if not strategy:
            raise ValueError(f"Stratégie inconnue: {game_data['voting_strategy']}")

        game = Game(game_data["game_id"], strategy)
        game.created_at = game_data["created_at"]
        game.current_round = game_data["current_round"]

        # Restaurer les joueurs
        from src.models.player import Player

        game.players = [Player.from_dict(p) for p in game_data["players"]]

        # Restaurer le backlog
        from src.models.backlog import Backlog

        game.backlog = Backlog.from_dict(game_data["backlog"])

        # Ajouter au stockage
        GameController._games[game.game_id] = game

        return game

    @staticmethod
    def export_final_results(game: Game, filename: Optional[str] = None) -> str:
        """
        Exporte les résultats finaux du backlog.

        Args:
            game (Game): Partie terminée
            filename (str): Nom du fichier (optionnel)

        Returns:
            str: Chemin du fichier créé
        """
        JSONHandler.ensure_directories()

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{game.game_id}_{timestamp}.json"

        filepath = os.path.join(JSONHandler.EXPORT_DIR, filename)

        results = {
            "game_id": game.game_id,
            "created_at": game.created_at,
            "completed_at": datetime.now().isoformat(),
            "strategy": game.voting_strategy.get_name(),
            "players": [p.pseudo for p in game.players],
            "features": [
                {
                    "name": f.name,
                    "description": f.description,
                    "estimated_difficulty": f.estimated_difficulty,
                    "number_of_rounds": len(f.votes_history),
                    "votes_history": f.votes_history,
                }
                for f in game.backlog.features
            ],
            "statistics": {
                "total_features": len(game.backlog.features),
                "total_rounds": sum(
                    len(f.votes_history) for f in game.backlog.features
                ),
                "average_rounds_per_feature": (
                    sum(len(f.votes_history) for f in game.backlog.features)
                    / len(game.backlog.features)
                    if game.backlog.features
                    else 0
                ),
            },
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        return filepath

    @staticmethod
    def load_backlog_from_file(filepath: str) -> Dict:
        """
        Charge un backlog depuis un fichier JSON.

        Args:
            filepath (str): Chemin du fichier

        Returns:
            dict: Données du backlog
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier introuvable: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def list_saves() -> list:
        """
        Liste toutes les sauvegardes disponibles.

        Returns:
            list: Liste des fichiers de sauvegarde
        """
        JSONHandler.ensure_directories()

        saves = []
        for filename in os.listdir(JSONHandler.SAVE_DIR):
            if filename.endswith(".json"):
                filepath = os.path.join(JSONHandler.SAVE_DIR, filename)
                stats = os.stat(filepath)
                saves.append(
                    {
                        "filename": filename,
                        "filepath": filepath,
                        "size": stats.st_size,
                        "modified": datetime.fromtimestamp(stats.st_mtime).isoformat(),
                    }
                )

        return sorted(saves, key=lambda x: x["modified"], reverse=True)
