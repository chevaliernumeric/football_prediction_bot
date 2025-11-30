#!/usr/bin/env python3
"""
Script de test du système complet
"""

import sys
import logging
from database.models import create_database
from database.db_manager import DatabaseManager
from ml.model import FootballPredictionModel
from scraper.data_collector import FootballDataCollector
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database():
    """Test de la base de données"""
    logger.info("🧪 Test 1: Base de données")
    
    try:
        # Créer la DB
        create_database()
        logger.info("  ✅ Création DB réussie")
        
        # Tester le manager
        db = DatabaseManager()
        
        # Créer une équipe
        team = db.create_team("Test FC", "France", "Test League")
        logger.info(f"  ✅ Équipe créée: {team.name}")
        
        # Créer un match
        match = db.create_match(
            "Test FC",
            "Opponent FC",
            datetime.now() + timedelta(days=1),
            "Test League"
        )
        logger.info(f"  ✅ Match créé: {match.id}")
        
        # Créer un utilisateur
        user = db.create_or_update_user(
            telegram_id=123456789,
            username="testuser",
            first_name="Test"
        )
        logger.info(f"  ✅ Utilisateur créé: {user.username}")
        
        db.close()
        logger.info("✅ Test DB: PASS\n")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test DB: FAIL - {e}\n")
        return False

def test_ml_model():
    """Test du modèle ML"""
    logger.info("🧪 Test 2: Modèle Machine Learning")
    
    try:
        model = FootballPredictionModel()
        logger.info("  ✅ Modèle initialisé")
        
        # Stats de test
        home_stats = {
            'recent_form': 'WWDWW',
            'home_matches': 10,
            'home_wins': 7,
            'home_goals_scored': 22,
            'home_goals_conceded': 8,
            'position': 2,
            'points': 45
        }
        
        away_stats = {
            'recent_form': 'LDLWD',
            'away_matches': 10,
            'away_wins': 3,
            'away_goals_scored': 12,
            'away_goals_conceded': 15,
            'position': 12,
            'points': 25
        }
        
        h2h_stats = {'home_wins': 5, 'draws': 2, 'away_wins': 3}
        
        # Prédiction
        prediction = model.predict(home_stats, away_stats, h2h_stats)
        
        logger.info(f"  ✅ Prédiction générée: {prediction['predicted_result']}")
        logger.info(f"     Confiance: {prediction['confidence']:.2%}")
        logger.info(f"     Score: {prediction['predicted_home_score']}-{prediction['predicted_away_score']}")
        
        # Vérifier les probabilités
        total_prob = (prediction['home_win_probability'] + 
                     prediction['draw_probability'] + 
                     prediction['away_win_probability'])
        
        assert 0.99 <= total_prob <= 1.01, "Les probabilités doivent sommer à 1"
        logger.info(f"  ✅ Somme des probabilités: {total_prob:.3f}")
        
        logger.info("✅ Test ML: PASS\n")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test ML: FAIL - {e}\n")
        return False

def test_data_collector():
    """Test du collecteur de données"""
    logger.info("🧪 Test 3: Collecteur de données")
    
    try:
        collector = FootballDataCollector()
        logger.info("  ✅ Collecteur initialisé")
        
        # Test récupération matchs
        matches = collector.get_upcoming_matches('Premier League', days=7)
        logger.info(f"  ✅ Matchs récupérés: {len(matches)}")
        
        # Test calcul de forme
        form_score = collector.calculate_form_score('WWDWL')
        logger.info(f"  ✅ Score de forme calculé: {form_score:.2f}")
        
        assert 0 <= form_score <= 1, "Le score de forme doit être entre 0 et 1"
        
        # Test moyenne de buts
        avg = collector.calculate_average_goals(30, 15)
        logger.info(f"  ✅ Moyenne de buts: {avg:.2f}")
        
        logger.info("✅ Test Collecteur: PASS\n")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test Collecteur: FAIL - {e}\n")
        return False

def test_integration():
    """Test d'intégration complet"""
    logger.info("🧪 Test 4: Intégration complète")
    
    try:
        # DB
        db = DatabaseManager()
        
        # Créer des équipes et matchs
        match = db.create_match(
            "Manchester United",
            "Liverpool",
            datetime.now() + timedelta(days=2),
            "Premier League"
        )
        logger.info(f"  ✅ Match créé: {match.home_team.name} vs {match.away_team.name}")
        
        # Stats
        db.update_team_stats("Manchester United", "2024-2025", {
            'matches_played': 15,
            'wins': 10,
            'home_wins': 7,
            'home_matches': 8,
            'home_goals_scored': 22,
            'home_goals_conceded': 8,
            'recent_form': 'WWDWW',
            'position': 2,
            'points': 40
        })
        
        db.update_team_stats("Liverpool", "2024-2025", {
            'matches_played': 15,
            'wins': 8,
            'away_wins': 4,
            'away_matches': 7,
            'away_goals_scored': 18,
            'away_goals_conceded': 12,
            'recent_form': 'WDWLD',
            'position': 5,
            'points': 35
        })
        
        logger.info("  ✅ Stats des équipes mises à jour")
        
        # Prédiction
        model = FootballPredictionModel()
        
        home_stats = db.get_team_stats("Manchester United")
        away_stats = db.get_team_stats("Liverpool")
        
        home_dict = {
            'recent_form': home_stats.recent_form,
            'home_matches': home_stats.home_matches,
            'home_wins': home_stats.home_wins,
            'home_goals_scored': home_stats.home_goals_scored,
            'home_goals_conceded': home_stats.home_goals_conceded,
            'position': home_stats.position,
            'points': home_stats.points
        }
        
        away_dict = {
            'recent_form': away_stats.recent_form,
            'away_matches': away_stats.away_matches,
            'away_wins': away_stats.away_wins,
            'away_goals_scored': away_stats.away_goals_scored,
            'away_goals_conceded': away_stats.away_goals_conceded,
            'position': away_stats.position,
            'points': away_stats.points
        }
        
        prediction = model.predict(home_dict, away_dict)
        
        # Sauvegarder la prédiction
        db.create_prediction(match.id, prediction)
        logger.info("  ✅ Prédiction sauvegardée")
        
        # Vérifier
        saved_pred = db.get_prediction_by_match(match.id)
        assert saved_pred is not None, "La prédiction doit être sauvegardée"
        logger.info(f"  ✅ Prédiction récupérée: {saved_pred.predicted_result}")
        
        db.close()
        logger.info("✅ Test Intégration: PASS\n")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test Intégration: FAIL - {e}\n")
        return False

def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*60)
    print("🧪 SUITE DE TESTS DU BOT DE PRONOSTICS FOOTBALL")
    print("="*60 + "\n")
    
    results = {
        'Database': test_database(),
        'ML Model': test_ml_model(),
        'Data Collector': test_data_collector(),
        'Integration': test_integration()
    }
    
    print("="*60)
    print("📊 RÉSULTATS DES TESTS")
    print("="*60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("="*60)
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\nRésultat global: {passed}/{total} tests réussis")
    
    if passed == total:
        print("🎉 Tous les tests sont passés! Le système est prêt.")
        return 0
    else:
        print("⚠️  Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
        return 1

if __name__ == '__main__':
    sys.exit(run_all_tests())
