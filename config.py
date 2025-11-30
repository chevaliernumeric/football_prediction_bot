import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration Telegram
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '8264124903:AAFOg4ICWHPz5G9x1QrLrjIKGqZpeSMwERE')

# Configuration Base de données
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///football_bot.db')

# Configuration Scraping
SCRAPING_DELAY = 2  # Délai entre les requêtes (secondes)
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

# Sources de données football (sans API)
DATA_SOURCES = {
    'flashscore': 'https://www.flashscore.com',
    'sofascore': 'https://www.sofascore.com',
    'livescore': 'https://www.livescore.com',
    'footystats': 'https://footystats.org'
}

# Configuration ML
MODEL_PATH = 'ml/models/football_predictor.h5'
TRAINING_DATA_PATH = 'data/training_data.csv'
MIN_TRAINING_SAMPLES = 1000

# Features pour le modèle ML
FEATURES = [
    'home_team_form',           # Forme récente équipe domicile
    'away_team_form',           # Forme récente équipe extérieur
    'home_goals_avg',           # Moyenne buts marqués à domicile
    'away_goals_avg',           # Moyenne buts marqués à l'extérieur
    'home_conceded_avg',        # Moyenne buts encaissés à domicile
    'away_conceded_avg',        # Moyenne buts encaissés à l'extérieur
    'head_to_head_home_wins',   # Victoires domicile H2H
    'head_to_head_draws',       # Nuls H2H
    'head_to_head_away_wins',   # Victoires extérieur H2H
    'home_win_streak',          # Série de victoires domicile
    'away_win_streak',          # Série de victoires extérieur
    'home_position',            # Position au classement domicile
    'away_position',            # Position au classement extérieur
    'home_points',              # Points au classement domicile
    'away_points',              # Points au classement extérieur
    'days_since_last_match_home', # Repos équipe domicile
    'days_since_last_match_away', # Repos équipe extérieur
]

# Paramètres du modèle
ML_PARAMS = {
    'epochs': 100,
    'batch_size': 32,
    'validation_split': 0.2,
    'learning_rate': 0.001,
    'dropout_rate': 0.3
}

# Configuration notifications
NOTIFICATION_TIME = '10:00'  # Heure d'envoi des pronostics quotidiens
CONFIDENCE_THRESHOLD = 0.65  # Seuil de confiance minimum pour notifier

# Ligues supportées
SUPPORTED_LEAGUES = {
    'Premier League': 'england/premier-league',
    'La Liga': 'spain/la-liga',
    'Serie A': 'italy/serie-a',
    'Bundesliga': 'germany/bundesliga',
    'Ligue 1': 'france/ligue-1',
    'Champions League': 'europe/champions-league',
}

# Messages du bot
BOT_MESSAGES = {
    'welcome': """
🤖 Bienvenue sur le Bot de Pronostics Football IA !

Je peux vous aider à obtenir des prédictions basées sur l'intelligence artificielle.

Commandes disponibles :
/predict - Obtenir un pronostic pour un match
/upcoming - Voir les matchs à venir
/stats - Statistiques détaillées
/history - Historique de mes prédictions
/performance - Performance du modèle
/help - Aide

Commençons ! 🎯⚽
    """,
    'help': """
📖 Guide d'utilisation :

/predict - Choisissez un match et obtenez une prédiction
/upcoming - Liste des matchs des prochains jours
/stats - Statistiques des équipes
/history - Historique de mes prédictions
/performance - Taux de réussite du modèle

💡 Astuces :
- Les prédictions sont basées sur l'analyse de données historiques
- La confiance indique la fiabilité de la prédiction
- Consultez régulièrement pour les nouveaux matchs
    """
}

# Logging
import logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
