#!/usr/bin/env python3
"""
Script utilitaire pour gérer le bot
"""

import argparse
import sys
import logging
from database.models import create_database
from database.db_manager import DatabaseManager
from scraper.data_collector import FootballDataCollector
from ml.model import FootballPredictionModel
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Initialise la base de données"""
    logger.info("📊 Initialisation de la base de données...")
    try:
        create_database()
        logger.info("✅ Base de données initialisée!")
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    return True

def update_data():
    """Met à jour les données depuis les sources"""
    logger.info("🔄 Mise à jour des données...")
    try:
        collector = FootballDataCollector()
        db = DatabaseManager()
        
        collector.update_all_data(db)
        
        db.close()
        logger.info("✅ Données mises à jour!")
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    return True

def train_model():
    """Entraîne le modèle ML"""
    logger.info("🚀 Entraînement du modèle...")
    try:
        from train_model import train_model as train
        train()
        logger.info("✅ Modèle entraîné!")
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    return True

def show_stats():
    """Affiche les statistiques du bot"""
    logger.info("📊 Statistiques du Bot\n")
    
    try:
        db = DatabaseManager()
        
        # Stats globales
        from database.models import Team, Match, Prediction, User
        
        num_teams = db.session.query(Team).count()
        num_matches = db.session.query(Match).count()
        num_predictions = db.session.query(Prediction).count()
        num_users = db.session.query(User).count()
        
        finished_matches = db.session.query(Match).filter(Match.is_finished == True).count()
        upcoming_matches = db.session.query(Match).filter(Match.is_finished == False).count()
        
        print("="*50)
        print("📈 STATISTIQUES GLOBALES")
        print("="*50)
        print(f"👥 Utilisateurs: {num_users}")
        print(f"⚽ Équipes: {num_teams}")
        print(f"📅 Matchs total: {num_matches}")
        print(f"   ✅ Terminés: {finished_matches}")
        print(f"   ⏳ À venir: {upcoming_matches}")
        print(f"🔮 Prédictions: {num_predictions}")
        print("="*50)
        
        # Performance du modèle
        perf = db.get_model_performance()
        if perf and perf.total_predictions > 0:
            print("\n📊 PERFORMANCE DU MODÈLE")
            print("="*50)
            print(f"🎯 Précision: {perf.accuracy*100:.1f}%")
            print(f"📊 Total prédictions: {perf.total_predictions}")
            print(f"✅ Correctes: {perf.correct_predictions}")
            print(f"❌ Incorrectes: {perf.total_predictions - perf.correct_predictions}")
            
            if perf.home_wins_predicted > 0:
                home_acc = (perf.home_wins_correct / perf.home_wins_predicted) * 100
                print(f"\n🏠 Victoires domicile: {home_acc:.1f}%")
            if perf.draws_predicted > 0:
                draw_acc = (perf.draws_correct / perf.draws_predicted) * 100
                print(f"🤝 Matchs nuls: {draw_acc:.1f}%")
            if perf.away_wins_predicted > 0:
                away_acc = (perf.away_wins_correct / perf.away_wins_predicted) * 100
                print(f"✈️ Victoires extérieur: {away_acc:.1f}%")
            print("="*50)
        
        # Top utilisateurs
        top_users = db.session.query(User).order_by(
            User.predictions_received.desc()
        ).limit(5).all()
        
        if top_users:
            print("\n👑 TOP 5 UTILISATEURS")
            print("="*50)
            for i, user in enumerate(top_users, 1):
                print(f"{i}. {user.first_name or user.username}: {user.predictions_received} prédictions")
            print("="*50)
        
        db.close()
        
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    
    return True

def reset_database():
    """Réinitialise la base de données (ATTENTION: supprime toutes les données!)"""
    response = input("⚠️  ATTENTION: Cela va supprimer TOUTES les données! Continuer? (oui/non): ")
    
    if response.lower() != 'oui':
        logger.info("❌ Opération annulée")
        return False
    
    logger.info("🔄 Réinitialisation de la base de données...")
    
    try:
        import os
        if os.path.exists('football_bot.db'):
            os.remove('football_bot.db')
            logger.info("✅ Ancienne base supprimée")
        
        create_database()
        logger.info("✅ Nouvelle base créée!")
        
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    
    return True

def backup_database():
    """Crée une sauvegarde de la base de données"""
    logger.info("💾 Sauvegarde de la base de données...")
    
    try:
        import shutil
        from datetime import datetime
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f'football_bot_backup_{timestamp}.db'
        
        shutil.copy2('football_bot.db', backup_name)
        logger.info(f"✅ Sauvegarde créée: {backup_name}")
        
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        return False
    
    return True

def main():
    parser = argparse.ArgumentParser(
        description='Utilitaire de gestion du Bot de Pronostics Football'
    )
    
    parser.add_argument(
        'command',
        choices=['init', 'update', 'train', 'stats', 'reset', 'backup'],
        help='Commande à exécuter'
    )
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("⚽ BOT DE PRONOSTICS FOOTBALL - UTILITAIRE")
    print("="*60 + "\n")
    
    commands = {
        'init': init_database,
        'update': update_data,
        'train': train_model,
        'stats': show_stats,
        'reset': reset_database,
        'backup': backup_database
    }
    
    success = commands[args.command]()
    
    print()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
