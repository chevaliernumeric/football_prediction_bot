#!/usr/bin/env python3
"""
Bot Telegram de Pronostics Football avec Intelligence Artificielle
Auteur: Modou Bousso
Date: 2024
"""

import sys
import os
import logging
from database.models import create_database
from bot.telegram_bot import FootballPredictionBot
import config

# Configuration du logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def print_banner():
    """Affiche le banner de démarrage"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║   ⚽ BOT TELEGRAM DE PRONOSTICS FOOTBALL IA ⚽          ║
    ║                                                          ║
    ║   🤖 Prédictions alimentées par Machine Learning        ║
    ║   📊 Analyse avancée des statistiques                   ║
    ║   🎯 Pronostics fiables et précis                       ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)

def initialize_database():
    """Initialise la base de données"""
    logger.info("📊 Initialisation de la base de données...")
    try:
        create_database()
        logger.info("✅ Base de données initialisée avec succès!")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'initialisation de la base de données: {e}")
        return False

def check_configuration():
    """Vérifie la configuration"""
    logger.info("🔍 Vérification de la configuration...")
    
    # Vérifier le token Telegram
    if config.TELEGRAM_TOKEN == 'VOTRE_TOKEN_ICI':
        logger.error("❌ Token Telegram non configuré!")
        logger.error("📝 Instructions:")
        logger.error("1. Créez un fichier .env à la racine du projet")
        logger.error("2. Ajoutez: TELEGRAM_TOKEN=votre_token_ici")
        logger.error("3. Ou modifiez config.py directement")
        logger.error("\n💡 Pour obtenir un token:")
        logger.error("   - Parlez à @BotFather sur Telegram")
        logger.error("   - Utilisez /newbot pour créer un bot")
        logger.error("   - Copiez le token fourni")
        return False
    
    logger.info("✅ Configuration validée!")
    return True

def create_directories():
    """Crée les répertoires nécessaires"""
    directories = [
        'ml/models',
        'data',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"📁 Répertoire créé/vérifié: {directory}")

def main():
    """Fonction principale"""
    print_banner()
    
    # Créer les répertoires nécessaires
    create_directories()
    
    # Vérifier la configuration
    if not check_configuration():
        sys.exit(1)
    
    # Initialiser la base de données
    if not initialize_database():
        logger.error("❌ Impossible de continuer sans base de données")
        sys.exit(1)
    
    # Créer et lancer le bot
    try:
        logger.info("🚀 Lancement du bot...")
        bot = FootballPredictionBot(config.TELEGRAM_TOKEN)
        bot.run()
    except KeyboardInterrupt:
        logger.info("\n⏸️  Arrêt du bot (Ctrl+C)...")
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
