"""
Validateurs pour les entrées utilisateur.
"""

import re
from typing import List

class Validators:
    """
    Classe utilitaire pour valider les entrées.
    """
    
    # Valeurs de cartes valides en Planning Poker
    VALID_CARDS = [0, 1, 2, 3, 5, 8, 13, 20, 40, 100, -1]
    
    @staticmethod
    def validate_pseudo(pseudo: str) -> tuple[bool, str]:
        """
        Valide un pseudo de joueur.
        
        Args:
            pseudo (str): Pseudo à valider
            
        Returns:
            tuple: (est_valide, message_erreur)
        """
        if not pseudo or not pseudo.strip():
            return False, "Le pseudo ne peut pas être vide"
        
        if len(pseudo) < 2:
            return False, "Le pseudo doit contenir au moins 2 caractères"
        
        if len(pseudo) > 20:
            return False, "Le pseudo ne peut pas dépasser 20 caractères"
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', pseudo):
            return False, "Le pseudo ne peut contenir que des lettres, chiffres, tirets et underscores"
        
        return True, ""
    
    @staticmethod
    def validate_card_value(value: int) -> tuple[bool, str]:
        """
        Valide une valeur de carte.
        
        Args:
            value (int): Valeur à valider
            
        Returns:
            tuple: (est_valide, message_erreur)
        """
        if value not in Validators.VALID_CARDS:
            return False, f"Valeur de carte invalide. Valeurs autorisées: {Validators.VALID_CARDS}"
        
        return True, ""
    
    @staticmethod
    def validate_feature_name(name: str) -> tuple[bool, str]:
        """
        Valide le nom d'une fonctionnalité.
        
        Args:
            name (str): Nom à valider
            
        Returns:
            tuple: (est_valide, message_erreur)
        """
        if not name or not name.strip():
            return False, "Le nom de la fonctionnalité ne peut pas être vide"
        
        if len(name) > 100:
            return False, "Le nom ne peut pas dépasser 100 caractères"
        
        return True, ""
    
    @staticmethod
    def validate_number_of_players(num: int) -> tuple[bool, str]:
        """
        Valide le nombre de joueurs.
        
        Args:
            num (int): Nombre de joueurs
            
        Returns:
            tuple: (est_valide, message_erreur)
        """
        if num < 2:
            return False, "Il faut au moins 2 joueurs"
        
        if num > 10:
            return False, "Maximum 10 joueurs"
        
        return True, ""
    
    @staticmethod
    def validate_backlog_json(data: dict) -> tuple[bool, str]:
        """
        Valide la structure d'un JSON de backlog.
        
        Args:
            data (dict): Données JSON à valider
            
        Returns:
            tuple: (est_valide, message_erreur)
        """
        if not isinstance(data, dict):
            return False, "Le JSON doit être un objet"
        
        if 'features' not in data:
            return False, "Le JSON doit contenir une clé 'features'"
        
        if not isinstance(data['features'], list):
            return False, "La clé 'features' doit être une liste"
        
        for i, feature in enumerate(data['features']):
            if not isinstance(feature, dict):
                return False, f"La fonctionnalité {i} doit être un objet"
            
            if 'name' not in feature:
                return False, f"La fonctionnalité {i} doit avoir un nom"
            
            is_valid, error = Validators.validate_feature_name(feature['name'])
            if not is_valid:
                return False, f"Fonctionnalité {i}: {error}"
        
        return True, ""