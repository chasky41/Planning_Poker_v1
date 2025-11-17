"""
Application Flask principale pour le Planning Poker.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from controllers.game_controller import GameController
from controllers.backlog_controller import BacklogController
from utils.json_handler import JSONHandler
from utils.validators import Validators

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

# Configuration
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max file size


@app.route("/")
def index():
    """Page d'accueil."""
    return render_template("index.html")


@app.route("/create-game", methods=["POST"])
def create_game():
    """
    Crée une nouvelle partie.

    Expected JSON:
    {
        "strategy": "unanimity",
        "players": ["Alice", "Bob", "Charlie"]
    }
    """
    try:
        data = request.get_json()

        # Validation
        strategy_name = data.get("strategy", "unanimity")
        players_list = data.get("players", [])

        if not players_list:
            return jsonify({"error": "Aucun joueur fourni"}), 400

        is_valid, error = Validators.validate_number_of_players(len(players_list))
        if not is_valid:
            return jsonify({"error": error}), 400

        # Créer la partie
        game = GameController.create_game(strategy_name)

        # Ajouter les joueurs
        for pseudo in players_list:
            is_valid, error = Validators.validate_pseudo(pseudo)
            if not is_valid:
                return jsonify({"error": f'Pseudo invalide "{pseudo}": {error}'}), 400

            try:
                GameController.add_player_to_game(game.game_id, pseudo)
            except ValueError as e:
                return jsonify({"error": str(e)}), 400

        # Stocker l'ID de partie dans la session
        session["game_id"] = game.game_id
        session["player_pseudo"] = players_list[0]  # Premier joueur par défaut

        return jsonify(
            {
                "success": True,
                "game_id": game.game_id,
                "message": "Partie créée avec succès",
            }
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/join-game", methods=["POST"])
def join_game():
    """
    Rejoint une partie existante (mode distant).

    Expected JSON:
    {
        "game_id": "uuid",
        "pseudo": "Alice"
    }
    """
    try:
        data = request.get_json()
        game_id = data.get("game_id")
        pseudo = data.get("pseudo")

        # Validation
        is_valid, error = Validators.validate_pseudo(pseudo)
        if not is_valid:
            return jsonify({"error": error}), 400

        # Ajouter le joueur
        GameController.add_player_to_game(game_id, pseudo)

        # Stocker dans la session
        session["game_id"] = game_id
        session["player_pseudo"] = pseudo

        return jsonify(
            {
                "success": True,
                "game_id": game_id,
                "message": f"{pseudo} a rejoint la partie",
            }
        )

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/load-backlog", methods=["POST"])
def load_backlog():
    """
    Charge un backlog dans la partie.

    Expected JSON:
    {
        "game_id": "uuid",
        "features": [
            {"name": "Login", "description": "Page de connexion"},
            {"name": "Dashboard", "description": "Tableau de bord"}
        ]
    }

    OU

    {
        "game_id": "uuid",
        "backlog": {
            "features": [...],
            "current_index": 0
        }
    }
    """
    try:
        data = request.get_json()
        game_id = data.get("game_id") or session.get("game_id")

        if not game_id:
            return jsonify({"error": "ID de partie manquant"}), 400

        # Deux formats possibles
        if "features" in data:
            # Format simple : liste de fonctionnalités
            is_valid, error = Validators.validate_backlog_json(
                {"features": data["features"]}
            )
            if not is_valid:
                return jsonify({"error": error}), 400

            BacklogController.load_backlog_from_features_list(game_id, data["features"])

        elif "backlog" in data:
            # Format complet : backlog avec état
            BacklogController.load_backlog_from_dict(game_id, data["backlog"])

        else:
            return jsonify({"error": "Format de backlog invalide"}), 400

        summary = BacklogController.get_backlog_summary(game_id)

        return jsonify(
            {
                "success": True,
                "message": f'{summary["total_features"]} fonctionnalités chargées',
                "summary": summary,
            }
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/upload-backlog", methods=["POST"])
def upload_backlog():
    """Upload un fichier JSON contenant le backlog."""
    try:
        if "file" not in request.files:
            return jsonify({"error": "Aucun fichier fourni"}), 400

        file = request.files["file"]
        game_id = request.form.get("game_id") or session.get("game_id")

        if not game_id:
            return jsonify({"error": "ID de partie manquant"}), 400

        if file.filename == "":
            return jsonify({"error": "Nom de fichier vide"}), 400

        if not file.filename.endswith(".json"):
            return jsonify({"error": "Le fichier doit être au format JSON"}), 400

        # Charger et parser le JSON
        import json

        backlog_data = json.load(file)

        # Valider et charger
        if "features" in backlog_data:
            is_valid, error = Validators.validate_backlog_json(
                {"features": backlog_data["features"]}
            )
            if not is_valid:
                return jsonify({"error": error}), 400

            BacklogController.load_backlog_from_features_list(
                game_id, backlog_data["features"]
            )
        else:
            return jsonify({"error": 'Le JSON doit contenir une clé "features"'}), 400

        summary = BacklogController.get_backlog_summary(game_id)

        return jsonify(
            {
                "success": True,
                "message": f'{summary["total_features"]} fonctionnalités chargées depuis {file.filename}',
                "summary": summary,
            }
        )

    except json.JSONDecodeError:
        return jsonify({"error": "JSON invalide"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/game/<game_id>")
def game_page(game_id):
    """Page de jeu principale."""
    try:
        game = GameController.get_game(game_id)
        if not game:
            return redirect(url_for("index"))

        # Récupérer le pseudo du joueur depuis la session
        player_pseudo = session.get("player_pseudo")

        return render_template(
            "game.html", game_id=game_id, player_pseudo=player_pseudo
        )
    except Exception as e:
        return str(e), 500


@app.route("/api/game/<game_id>/state")
def get_game_state(game_id):
    """Récupère l'état actuel de la partie."""
    try:
        state = GameController.get_game_state(game_id)
        return jsonify(state)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/game/<game_id>/vote", methods=["POST"])
def vote(game_id):
    """
    Enregistre le vote d'un joueur.

    Expected JSON:
    {
        "pseudo": "Alice",
        "card_value": 5
    }
    """
    try:
        data = request.get_json()
        pseudo = data.get("pseudo") or session.get("player_pseudo")
        card_value = data.get("card_value")

        if not pseudo:
            return jsonify({"error": "Pseudo manquant"}), 400

        if card_value is None:
            return jsonify({"error": "Valeur de carte manquante"}), 400

        # Validation
        is_valid, error = Validators.validate_card_value(card_value)
        if not is_valid:
            return jsonify({"error": error}), 400

        # Enregistrer le vote
        GameController.player_vote(game_id, pseudo, card_value)

        return jsonify({"success": True, "message": f"{pseudo} a voté {card_value}"})

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/game/<game_id>/process-round", methods=["POST"])
def process_round(game_id):
    """Traite le tour de vote actuel."""
    try:
        result = GameController.process_round(game_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/game/<game_id>/save", methods=["POST"])
def save_game(game_id):
    """Sauvegarde la partie (pause café)."""
    try:
        game = GameController.get_game(game_id)
        if not game:
            return jsonify({"error": "Partie introuvable"}), 404

        filepath = JSONHandler.save_game(game)

        return jsonify(
            {"success": True, "message": "Partie sauvegardée", "filepath": filepath}
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/game/<game_id>/export", methods=["POST"])
def export_results(game_id):
    """Exporte les résultats finaux."""
    try:
        game = GameController.get_game(game_id)
        if not game:
            return jsonify({"error": "Partie introuvable"}), 404

        if not game.is_game_over():
            return jsonify({"error": "La partie n'est pas terminée"}), 400

        filepath = JSONHandler.export_final_results(game)

        return jsonify(
            {"success": True, "message": "Résultats exportés", "filepath": filepath}
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/saves")
def list_saves():
    """Liste toutes les sauvegardes disponibles."""
    try:
        saves = JSONHandler.list_saves()
        return jsonify({"saves": saves})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/load-save", methods=["POST"])
def load_save():
    """
    Charge une partie sauvegardée.

    Expected JSON:
    {
        "filepath": "data/saves/save_xxx.json"
    }
    """
    try:
        data = request.get_json()
        filepath = data.get("filepath")

        if not filepath:
            return jsonify({"error": "Chemin de fichier manquant"}), 400

        game = JSONHandler.load_game(filepath)

        # Mettre à jour la session
        session["game_id"] = game.game_id

        return jsonify(
            {
                "success": True,
                "game_id": game.game_id,
                "message": "Partie chargée avec succès",
            }
        )

    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/strategies")
def get_strategies():
    """Liste toutes les stratégies de vote disponibles."""
    strategies = GameController.get_available_strategies()
    return jsonify(
        {
            "strategies": [
                {"name": name, "description": strategy.get_description()}
                for name, strategy in strategies.items()
            ]
        }
    )


@app.route("/results/<game_id>")
def results_page(game_id):
    """Page des résultats finaux."""
    try:
        game = GameController.get_game(game_id)
        if not game:
            return redirect(url_for("index"))

        if not game.is_game_over():
            return redirect(url_for("game_page", game_id=game_id))

        results = BacklogController.export_final_backlog(game_id)

        return render_template("results.html", game_id=game_id, results=results)
    except Exception as e:
        return str(e), 500


@app.errorhandler(404)
def not_found(e):
    """Gestion des erreurs 404."""
    return jsonify({"error": "Ressource introuvable"}), 404


@app.errorhandler(500)
def internal_error(e):
    """Gestion des erreurs 500."""
    return jsonify({"error": "Erreur interne du serveur"}), 500


if __name__ == "__main__":
    # Créer les répertoires nécessaires
    JSONHandler.ensure_directories()

    # Lancer le serveur
    app.run(debug=True, host="0.0.0.0", port=5000)
