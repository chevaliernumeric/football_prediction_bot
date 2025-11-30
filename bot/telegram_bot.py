import logging
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from bot.handlers import BotHandlers
import config

logger = logging.getLogger(__name__)

class FootballPredictionBot:
    """Bot Telegram principal pour les pronostics football"""
    
    def __init__(self, token: str):
        self.token = token
        self.handlers = BotHandlers()
        self.application = None
    
    def setup_handlers(self):
        """Configure tous les handlers du bot"""
        
        # Commandes
        self.application.add_handler(CommandHandler("start", self.handlers.start_command))
        self.application.add_handler(CommandHandler("help", self.handlers.help_command))
        self.application.add_handler(CommandHandler("predict", self.handlers.predict_command))
        self.application.add_handler(CommandHandler("upcoming", self.handlers.upcoming_command))
        self.application.add_handler(CommandHandler("stats", self.handlers.stats_command))
        self.application.add_handler(CommandHandler("performance", self.handlers.performance_command))
        self.application.add_handler(CommandHandler("history", self.handlers.history_command))
        
        # Callbacks (boutons inline)
        self.application.add_handler(CallbackQueryHandler(self.handlers.button_callback))
        
        logger.info("✅ Handlers configurés")
    
    async def post_init(self, application: Application):
        """Fonction appelée après l'initialisation"""
        logger.info("🤖 Bot initialisé et prêt!")
        logger.info(f"📝 Nom du bot: {(await application.bot.get_me()).first_name}")
    
    async def post_shutdown(self, application: Application):
        """Fonction appelée avant l'arrêt"""
        logger.info("🛑 Arrêt du bot...")
        # Fermer les connexions à la base de données
        self.handlers.db.close()
    
    def run(self):
        """Lance le bot"""
        logger.info("🚀 Démarrage du bot de pronostics football...")
        
        # Créer l'application
        self.application = (
            Application.builder()
            .token(self.token)
            .post_init(self.post_init)
            .post_shutdown(self.post_shutdown)
            .build()
        )
        
        # Configurer les handlers
        self.setup_handlers()
        
        # Démarrer le bot
        logger.info("✅ Bot démarré - En attente de messages...")
        self.application.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == '__main__':
    # Vérifier que le token est configuré
    if config.TELEGRAM_TOKEN == 'VOTRE_TOKEN_ICI':
        print("❌ ERREUR: Veuillez configurer votre token Telegram dans config.py ou .env")
        print("Pour obtenir un token:")
        print("1. Parlez à @BotFather sur Telegram")
        print("2. Créez un nouveau bot avec /newbot")
        print("3. Copiez le token fourni")
        exit(1)
    
    # Créer et lancer le bot
    bot = FootballPredictionBot(config.TELEGRAM_TOKEN)
    bot.run()
