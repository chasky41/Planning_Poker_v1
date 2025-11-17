# Planning Poker

Une application web pour jouer au Planning Poker en équipe.

## Installation

1. **Cloner ou télécharger le projet**

2. **Créer un environnement virtuel Python:**

```bash
python -m venv venv
```

3. **Activer l'environnement virtuel:**

Sur Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Sur Windows (CMD):

```cmd
venv\Scripts\activate.bat
```

Sur macOS/Linux:

```bash
source venv/bin/activate
```

4. **Installer les dépendances:**

```bash
pip install -r requirements.txt
```

## Lancer l'application

1. **Assurez-vous que l'environnement virtuel est activé**

2. **Lancez l'application:**

```bash
python app.py
```

3. **Ouvrez votre navigateur et allez à:**

```
http://localhost:5000
```

## Utilisation

### Créer une partie

1. Cliquez sur "Créer une partie"
2. Entrez les pseudos des joueurs
3. Sélectionnez une stratégie de consensus
4. Chargez votre backlog (JSON ou manuel)

### Jouer

1. Chaque joueur sélectionne une carte
2. Les votes sont révélés
3. Si pas de consensus, revotez ou forcez l'estimation
4. Passez à la fonctionnalité suivante

### Pause café

Si tous les joueurs votent "☕ Pause", la partie est sauvegardée automatiquement.

### Fin de partie

Les résultats finaux peuvent être exportés en JSON.

## Structure du projet

```
Planning_Poker v1/
├── app.py                 # Application Flask principale
├── requirements.txt       # Dépendances Python
├── controllers/           # Contrôleurs métier
├── src/
│   ├── models/           # Modèles de données
│   └── ...
├── static/
│   ├── css/              # Styles CSS
│   └── js/               # Scripts JavaScript
├── templates/            # Templates HTML
├── strategies/           # Stratégies de vote
├── utils/                # Utilitaires
└── data/saves/           # Sauvegardes automatiques
```

## Stratégies disponibles

- **Unanimité**: Tous les joueurs doivent voter identique
- **Majorité**: La majorité l'emporte
- **Médiane**: La médiane est utilisée
- **Moyenne**: La moyenne est calculée
