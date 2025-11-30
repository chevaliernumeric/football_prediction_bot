#!/usr/bin/env python3
"""
Script d'entraînement du modèle de prédiction
"""

import pandas as pd
import numpy as np
from ml.model import FootballPredictionModel
from database.db_manager import DatabaseManager
from scraper.data_collector import FootballDataCollector
import logging
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_training_data_from_db(db: DatabaseManager) -> pd.DataFrame:
    """Génère des données d'entraînement depuis la base de données"""
    logger.info("📊 Génération des données d'entraînement depuis la DB...")
    
    # Récupérer tous les matchs terminés
    from database.models import Match
    session = db.session
    
    finished_matches = session.query(Match).filter(
        Match.is_finished == True
    ).all()
    
    if len(finished_matches) < config.MIN_TRAINING_SAMPLES:
        logger.warning(f"⚠️ Pas assez de matchs terminés ({len(finished_matches)})")
        return None
    
    training_data = []
    
    for match in finished_matches:
        # Récupérer les stats des équipes
        home_stats = db.get_team_stats(match.home_team.name)
        away_stats = db.get_team_stats(match.away_team.name)
        
        if not home_stats or not away_stats:
            continue
        
        # Préparer les features
        features = {
            'home_form': _calculate_form_score(home_stats.recent_form),
            'away_form': _calculate_form_score(away_stats.recent_form),
            'home_goals_avg': home_stats.home_goals_scored / max(home_stats.home_matches, 1),
            'away_goals_avg': away_stats.away_goals_scored / max(away_stats.away_matches, 1),
            'home_conceded_avg': home_stats.home_goals_conceded / max(home_stats.home_matches, 1),
            'away_conceded_avg': away_stats.away_goals_conceded / max(away_stats.away_matches, 1),
            'home_win_rate': home_stats.home_wins / max(home_stats.home_matches, 1),
            'away_win_rate': away_stats.away_wins / max(away_stats.away_matches, 1),
            'home_position': home_stats.position or 10,
            'away_position': away_stats.position or 10,
            'home_points': home_stats.points or 0,
            'away_points': away_stats.points or 0,
            'form_diff': _calculate_form_score(home_stats.recent_form) - _calculate_form_score(away_stats.recent_form),
            'position_diff': abs((home_stats.position or 10) - (away_stats.position or 10)),
            'result': match.result
        }
        
        training_data.append(features)
    
    df = pd.DataFrame(training_data)
    logger.info(f"✅ {len(df)} matchs préparés pour l'entraînement")
    return df

def _calculate_form_score(form_string: str) -> float:
    """Calcule un score de forme"""
    if not form_string:
        return 0.5
    
    points_map = {'W': 1.0, 'D': 0.5, 'L': 0.0}
    scores = [points_map.get(char, 0.5) for char in form_string]
    return np.mean(scores) if scores else 0.5

def generate_synthetic_training_data(num_samples: int = 2000) -> pd.DataFrame:
    """
    Génère des données d'entraînement synthétiques
    Utile pour démarrer quand il n'y a pas encore de données réelles
    """
    logger.info(f"🔄 Génération de {num_samples} échantillons synthétiques...")
    
    np.random.seed(42)
    
    data = []
    
    for _ in range(num_samples):
        # Générer des stats aléatoires mais réalistes
        home_form = np.random.uniform(0.3, 0.9)
        away_form = np.random.uniform(0.3, 0.9)
        
        home_goals_avg = np.random.uniform(0.8, 2.5)
        away_goals_avg = np.random.uniform(0.8, 2.5)
        
        home_conceded_avg = np.random.uniform(0.5, 2.0)
        away_conceded_avg = np.random.uniform(0.5, 2.0)
        
        home_position = np.random.randint(1, 21)
        away_position = np.random.randint(1, 21)
        
        home_points = 60 - (home_position * 2) + np.random.randint(-5, 5)
        away_points = 60 - (away_position * 2) + np.random.randint(-5, 5)
        
        # Calculer la probabilité de victoire basée sur les stats
        home_strength = (home_form * 0.3 + 
                        home_goals_avg * 0.2 + 
                        (1 - home_conceded_avg/2) * 0.2 +
                        (21 - home_position) / 20 * 0.3)
        
        away_strength = (away_form * 0.3 + 
                        away_goals_avg * 0.2 + 
                        (1 - away_conceded_avg/2) * 0.2 +
                        (21 - away_position) / 20 * 0.3)
        
        # Avantage du terrain
        home_advantage = 0.1
        
        # Déterminer le résultat
        diff = (home_strength + home_advantage) - away_strength
        
        if diff > 0.15:
            result = 'H' if np.random.random() > 0.2 else ('D' if np.random.random() > 0.5 else 'A')
        elif diff < -0.15:
            result = 'A' if np.random.random() > 0.2 else ('D' if np.random.random() > 0.5 else 'H')
        else:
            rand = np.random.random()
            if rand < 0.4:
                result = 'D'
            elif rand < 0.7:
                result = 'H'
            else:
                result = 'A'
        
        sample = {
            'home_form': home_form,
            'away_form': away_form,
            'home_goals_avg': home_goals_avg,
            'away_goals_avg': away_goals_avg,
            'home_conceded_avg': home_conceded_avg,
            'away_conceded_avg': away_conceded_avg,
            'home_win_rate': np.random.uniform(0.2, 0.8),
            'away_win_rate': np.random.uniform(0.2, 0.8),
            'home_position': home_position,
            'away_position': away_position,
            'home_points': home_points,
            'away_points': away_points,
            'form_diff': home_form - away_form,
            'position_diff': abs(home_position - away_position),
            'result': result
        }
        
        data.append(sample)
    
    df = pd.DataFrame(data)
    logger.info(f"✅ {len(df)} échantillons synthétiques générés")
    return df

def train_model():
    """Entraîne le modèle"""
    logger.info("🚀 Démarrage de l'entraînement du modèle...")
    
    # Initialiser le modèle
    model = FootballPredictionModel()
    
    # Tenter de récupérer les données de la DB
    db = DatabaseManager()
    training_data = generate_training_data_from_db(db)
    
    # Si pas assez de données réelles, utiliser des données synthétiques
    if training_data is None or len(training_data) < config.MIN_TRAINING_SAMPLES:
        logger.warning("⚠️ Pas assez de données réelles, utilisation de données synthétiques")
        training_data = generate_synthetic_training_data(2000)
    
    # Entraîner le modèle
    success = model.train(training_data)
    
    if success:
        # Sauvegarder le modèle
        model.save_model()
        logger.info("✅ Modèle entraîné et sauvegardé avec succès!")
        
        # Test rapide
        logger.info("\n🧪 Test du modèle:")
        test_home_stats = {
            'recent_form': 'WWDWW',
            'home_matches': 10,
            'home_wins': 7,
            'home_goals_scored': 22,
            'home_goals_conceded': 8,
            'position': 2,
            'points': 45
        }
        
        test_away_stats = {
            'recent_form': 'LDLWD',
            'away_matches': 10,
            'away_wins': 3,
            'away_goals_scored': 12,
            'away_goals_conceded': 15,
            'position': 12,
            'points': 25
        }
        
        prediction = model.predict(test_home_stats, test_away_stats)
        logger.info(f"Résultat prédit: {prediction['predicted_result']}")
        logger.info(f"Confiance: {prediction['confidence']:.2%}")
        logger.info(f"Score prédit: {prediction['predicted_home_score']}-{prediction['predicted_away_score']}")
    else:
        logger.error("❌ Échec de l'entraînement du modèle")
    
    db.close()

if __name__ == '__main__':
    train_model()
