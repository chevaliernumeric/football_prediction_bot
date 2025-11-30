from telegram import Update
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
import logging
from bot.keyboards import BotKeyboards
from database.db_manager import DatabaseManager
from ml.model import FootballPredictionModel
from scraper.data_collector import FootballDataCollector
import config

logger = logging.getLogger(__name__)

class BotHandlers:
    """Gestionnaires de commandes et callbacks du bot"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.ml_model = FootballPredictionModel()
        self.data_collector = FootballDataCollector()
        self.keyboards = BotKeyboards()
        
        # Charger le modèle ML s'il existe
        self.ml_model.load_model()
    
    # ========== COMMANDES ==========
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /start"""
        user = update.effective_user
        
        # Enregistrer l'utilisateur
        self.db.create_or_update_user(
            telegram_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name
        )
        
        await update.message.reply_text(
            config.BOT_MESSAGES['welcome'],
            reply_markup=self.keyboards.main_menu()
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /help"""
        await update.message.reply_text(
            config.BOT_MESSAGES['help'],
            reply_markup=self.keyboards.main_menu()
        )
    
    async def predict_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /predict"""
        await update.message.reply_text(
            "⚽ Choisissez une ligue pour voir les matchs disponibles:",
            reply_markup=self.keyboards.league_selection()
        )
    
    async def upcoming_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /upcoming"""
        matches = self.db.get_upcoming_matches(days=7)
        
        if not matches:
            await update.message.reply_text(
                "😕 Aucun match à venir dans les 7 prochains jours.\n"
                "Les données seront bientôt mises à jour!"
            )
            return
        
        # Formater les matchs
        text = "⚽ **Matchs à venir (7 prochains jours)**\n\n"
        for match in matches[:10]:  # Limiter à 10
            date_str = match.match_date.strftime("%d/%m %H:%M")
            text += f"🏆 {match.league}\n"
            text += f"📅 {date_str}\n"
            text += f"⚔️ {match.home_team.name} vs {match.away_team.name}\n\n"
        
        await update.message.reply_text(
            text,
            parse_mode='Markdown',
            reply_markup=self.keyboards.main_menu()
        )
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /stats"""
        user = self.db.get_user_by_telegram_id(update.effective_user.id)
        
        if not user:
            await update.message.reply_text("Erreur: utilisateur non trouvé")
            return
        
        text = f"📊 **Vos Statistiques**\n\n"
        text += f"👤 Utilisateur: {user.first_name}\n"
        text += f"🔮 Prédictions reçues: {user.predictions_received}\n"
        text += f"📅 Membre depuis: {user.created_at.strftime('%d/%m/%Y')}\n"
        
        await update.message.reply_text(text, parse_mode='Markdown')
    
    async def performance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /performance - Affiche les performances du modèle"""
        perf = self.db.get_model_performance()
        
        if not perf or perf.total_predictions == 0:
            await update.message.reply_text(
                "📊 Le modèle n'a pas encore de données de performance.\n"
                "Les statistiques seront disponibles après les premières prédictions!"
            )
            return
        
        accuracy = perf.accuracy * 100 if perf.accuracy else 0
        
        text = f"🎯 **Performance du Modèle IA**\n\n"
        text += f"📈 Précision globale: **{accuracy:.1f}%**\n"
        text += f"📊 Total prédictions: {perf.total_predictions}\n"
        text += f"✅ Prédictions correctes: {perf.correct_predictions}\n\n"
        
        text += f"**Détails par type:**\n"
        
        # Victoires domicile
        if perf.home_wins_predicted > 0:
            home_acc = (perf.home_wins_correct / perf.home_wins_predicted) * 100
            text += f"🏠 Victoires domicile: {home_acc:.1f}% ({perf.home_wins_correct}/{perf.home_wins_predicted})\n"
        
        # Nuls
        if perf.draws_predicted > 0:
            draw_acc = (perf.draws_correct / perf.draws_predicted) * 100
            text += f"🤝 Matchs nuls: {draw_acc:.1f}% ({perf.draws_correct}/{perf.draws_predicted})\n"
        
        # Victoires extérieur
        if perf.away_wins_predicted > 0:
            away_acc = (perf.away_wins_correct / perf.away_wins_predicted) * 100
            text += f"✈️ Victoires extérieur: {away_acc:.1f}% ({perf.away_wins_correct}/{perf.away_wins_predicted})\n"
        
        text += f"\n🔄 Dernière mise à jour: {perf.evaluation_date.strftime('%d/%m/%Y')}"
        
        await update.message.reply_text(text, parse_mode='Markdown')
    
    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Commande /history - Affiche l'historique des prédictions"""
        predictions = self.db.get_recent_predictions(limit=10)
        
        if not predictions:
            await update.message.reply_text(
                "📜 Aucune prédiction dans l'historique.\n"
                "Commencez par demander un pronostic avec /predict!"
            )
            return
        
        text = "📜 **Historique des Prédictions**\n\n"
        
        for pred in predictions:
            match = pred.match
            date_str = match.match_date.strftime("%d/%m")
            
            text += f"⚽ {match.home_team.name} vs {match.away_team.name}\n"
            text += f"📅 {date_str} | 🏆 {match.league}\n"
            text += f"🔮 Prédit: {self.keyboards.result_emoji(pred.predicted_result)} "
            text += f"({pred.confidence*100:.0f}% confiance)\n"
            
            if match.is_finished:
                result_emoji = "✅" if pred.was_correct else "❌"
                text += f"{result_emoji} Résultat: {match.home_score}-{match.away_score}\n"
            else:
                text += f"⏳ Match pas encore joué\n"
            
            text += "\n"
        
        await update.message.reply_text(
            text,
            parse_mode='Markdown',
            reply_markup=self.keyboards.main_menu()
        )
    
    # ========== CALLBACKS ==========
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestionnaire général des callbacks"""
        query = update.callback_query
        await query.answer()
        
        callback_data = query.data
        
        # Router vers le bon handler
        if callback_data == "main_menu":
            await self.show_main_menu(query, context)
        
        elif callback_data == "new_prediction":
            await self.show_league_selection(query, context)
        
        elif callback_data.startswith("league_"):
            await self.show_matches_for_league(query, context)
        
        elif callback_data.startswith("match_"):
            await self.show_prediction(query, context)
        
        elif callback_data == "upcoming_matches":
            await self.show_upcoming_matches(query, context)
        
        elif callback_data == "my_stats":
            await self.show_user_stats(query, context)
        
        elif callback_data == "model_performance":
            await self.show_model_performance(query, context)
        
        elif callback_data == "history":
            await self.show_history(query, context)
        
        elif callback_data == "settings":
            await self.show_settings(query, context)
        
        elif callback_data == "update_data":
            await self.update_data(query, context)
    
    async def show_main_menu(self, query, context):
        """Affiche le menu principal"""
        await query.edit_message_text(
            "🏠 **Menu Principal**\n\nQue souhaitez-vous faire?",
            reply_markup=self.keyboards.main_menu(),
            parse_mode='Markdown'
        )
    
    async def show_league_selection(self, query, context):
        """Affiche la sélection de ligue"""
        await query.edit_message_text(
            "⚽ **Choisissez une ligue:**",
            reply_markup=self.keyboards.league_selection(),
            parse_mode='Markdown'
        )
    
    async def show_matches_for_league(self, query, context):
        """Affiche les matchs d'une ligue"""
        league = query.data.replace("league_", "")
        
        if league == "all":
            matches = self.db.get_upcoming_matches(days=7)
        else:
            matches = self.db.get_upcoming_matches(days=7, league=league)
        
        if not matches:
            await query.edit_message_text(
                f"😕 Aucun match à venir pour {league}.\n"
                "Essayez une autre ligue ou revenez plus tard!",
                reply_markup=self.keyboards.league_selection()
            )
            return
        
        # Préparer la liste de matchs
        matches_data = []
        for match in matches:
            matches_data.append({
                'id': match.id,
                'home_team': match.home_team.name,
                'away_team': match.away_team.name,
                'date': match.match_date
            })
        
        # Sauvegarder dans le contexte pour pagination
        context.user_data['matches'] = matches_data
        
        await query.edit_message_text(
            f"⚽ **Matchs à venir - {league}**\n\nChoisissez un match:",
            reply_markup=self.keyboards.match_selection(matches_data),
            parse_mode='Markdown'
        )
    
    async def show_prediction(self, query, context):
        """Affiche la prédiction pour un match"""
        match_id = int(query.data.replace("match_", ""))
        match = self.db.get_match_by_id(match_id)
        
        if not match:
            await query.edit_message_text("❌ Match non trouvé!")
            return
        
        # Vérifier si une prédiction existe déjà
        existing_pred = self.db.get_prediction_by_match(match_id)
        
        if existing_pred:
            prediction_data = {
                'predicted_result': existing_pred.predicted_result,
                'home_win_probability': existing_pred.home_win_probability,
                'draw_probability': existing_pred.draw_probability,
                'away_win_probability': existing_pred.away_win_probability,
                'confidence': existing_pred.confidence,
                'predicted_home_score': existing_pred.predicted_home_score,
                'predicted_away_score': existing_pred.predicted_away_score
            }
        else:
            # Générer une nouvelle prédiction
            await query.edit_message_text("🔄 Analyse en cours...")
            
            # Récupérer les stats des équipes
            home_stats = self.db.get_team_stats(match.home_team.name)
            away_stats = self.db.get_team_stats(match.away_team.name)
            
            # Utiliser des stats par défaut si non disponibles
            home_stats_dict = self._stats_to_dict(home_stats) if home_stats else self._default_stats()
            away_stats_dict = self._stats_to_dict(away_stats) if away_stats else self._default_stats()
            
            # H2H stats
            h2h_matches = self.db.get_head_to_head(match.home_team.name, match.away_team.name)
            h2h_stats = self._calculate_h2h_stats(h2h_matches, match.home_team.id)
            
            # Prédiction ML
            prediction_data = self.ml_model.predict(home_stats_dict, away_stats_dict, h2h_stats)
            
            # Sauvegarder la prédiction
            self.db.create_prediction(match_id, prediction_data)
        
        # Incrémenter le compteur de l'utilisateur
        self.db.increment_user_predictions(query.from_user.id)
        
        # Formater le message
        text = self._format_prediction_message(match, prediction_data)
        
        await query.edit_message_text(
            text,
            reply_markup=self.keyboards.prediction_actions(match_id),
            parse_mode='Markdown'
        )
    
    def _stats_to_dict(self, stats):
        """Convertit un objet TeamStats en dictionnaire"""
        return {
            'recent_form': stats.recent_form or 'DDDDD',
            'home_matches': stats.home_matches,
            'home_wins': stats.home_wins,
            'home_goals_scored': stats.home_goals_scored,
            'home_goals_conceded': stats.home_goals_conceded,
            'away_matches': stats.away_matches,
            'away_wins': stats.away_wins,
            'away_goals_scored': stats.away_goals_scored,
            'away_goals_conceded': stats.away_goals_conceded,
            'position': stats.position or 10,
            'points': stats.points or 0
        }
    
    def _default_stats(self):
        """Stats par défaut quand aucune donnée n'est disponible"""
        return {
            'recent_form': 'DDDDD',
            'home_matches': 10,
            'home_wins': 5,
            'home_goals_scored': 15,
            'home_goals_conceded': 15,
            'away_matches': 10,
            'away_wins': 3,
            'away_goals_scored': 12,
            'away_goals_conceded': 15,
            'position': 10,
            'points': 30
        }
    
    def _calculate_h2h_stats(self, matches, home_team_id):
        """Calcule les stats H2H"""
        stats = {'home_wins': 0, 'draws': 0, 'away_wins': 0}
        
        for match in matches:
            if not match.is_finished:
                continue
            
            if match.result == 'D':
                stats['draws'] += 1
            elif match.result == 'H':
                if match.home_team_id == home_team_id:
                    stats['home_wins'] += 1
                else:
                    stats['away_wins'] += 1
            elif match.result == 'A':
                if match.away_team_id == home_team_id:
                    stats['home_wins'] += 1
                else:
                    stats['away_wins'] += 1
        
        return stats
    
    def _format_prediction_message(self, match, prediction):
        """Formate le message de prédiction"""
        date_str = match.match_date.strftime("%d/%m/%Y %H:%M")
        
        text = f"🎯 **PRONOSTIC IA**\n\n"
        text += f"⚽ **{match.home_team.name}** vs **{match.away_team.name}**\n"
        text += f"🏆 {match.league}\n"
        text += f"📅 {date_str}\n\n"
        
        text += f"**--- PRÉDICTION ---**\n"
        result_text = {
            'H': f'🏠 Victoire {match.home_team.name}',
            'D': '🤝 Match Nul',
            'A': f'✈️ Victoire {match.away_team.name}'
        }
        text += f"🔮 {result_text[prediction['predicted_result']]}\n\n"
        
        text += f"**--- PROBABILITÉS ---**\n"
        text += f"🏠 Victoire domicile: {prediction['home_win_probability']*100:.1f}%\n"
        text += f"🤝 Match nul: {prediction['draw_probability']*100:.1f}%\n"
        text += f"✈️ Victoire extérieur: {prediction['away_win_probability']*100:.1f}%\n\n"
        
        text += f"**--- SCORE PRÉDIT ---**\n"
        text += f"⚽ {prediction['predicted_home_score']} - {prediction['predicted_away_score']}\n\n"
        
        text += f"**--- CONFIANCE ---**\n"
        conf_indicator = self.keyboards.confidence_indicator(prediction['confidence'])
        text += f"{conf_indicator} {prediction['confidence']*100:.1f}%\n"
        
        return text
    
    async def show_upcoming_matches(self, query, context):
        """Affiche les matchs à venir"""
        matches = self.db.get_upcoming_matches(days=7)
        
        if not matches:
            await query.edit_message_text(
                "😕 Aucun match à venir.",
                reply_markup=self.keyboards.main_menu()
            )
            return
        
        text = "⚽ **Matchs à venir (7 jours)**\n\n"
        for match in matches[:10]:
            date_str = match.match_date.strftime("%d/%m %H:%M")
            text += f"🏆 {match.league}\n"
            text += f"📅 {date_str}\n"
            text += f"⚔️ {match.home_team.name} vs {match.away_team.name}\n\n"
        
        await query.edit_message_text(
            text,
            reply_markup=self.keyboards.main_menu(),
            parse_mode='Markdown'
        )
    
    async def show_user_stats(self, query, context):
        """Affiche les stats utilisateur"""
        user = self.db.get_user_by_telegram_id(query.from_user.id)
        
        text = f"📊 **Vos Statistiques**\n\n"
        text += f"👤 {user.first_name}\n"
        text += f"🔮 Prédictions: {user.predictions_received}\n"
        text += f"📅 Membre depuis: {user.created_at.strftime('%d/%m/%Y')}\n"
        
        await query.edit_message_text(
            text,
            reply_markup=self.keyboards.main_menu(),
            parse_mode='Markdown'
        )
    
    async def show_model_performance(self, query, context):
        """Affiche les performances du modèle"""
        # Réutiliser la logique de performance_command
        await query.message.delete()
        await self.performance_command(
            type('obj', (object,), {'message': query.message, 'effective_user': query.from_user})(),
            context
        )
    
    async def show_history(self, query, context):
        """Affiche l'historique"""
        await query.message.delete()
        await self.history_command(
            type('obj', (object,), {'message': query.message, 'effective_user': query.from_user})(),
            context
        )
    
    async def show_settings(self, query, context):
        """Affiche les paramètres"""
        await query.edit_message_text(
            "⚙️ **Paramètres**\n\nChoisissez une option:",
            reply_markup=self.keyboards.settings_menu(),
            parse_mode='Markdown'
        )
    
    async def update_data(self, query, context):
        """Met à jour les données"""
        await query.edit_message_text("🔄 Mise à jour des données en cours...\nCela peut prendre quelques minutes.")
        
        try:
            self.data_collector.update_all_data(self.db)
            await query.edit_message_text(
                "✅ Données mises à jour avec succès!",
                reply_markup=self.keyboards.main_menu()
            )
        except Exception as e:
            logger.error(f"Erreur mise à jour: {e}")
            await query.edit_message_text(
                "❌ Erreur lors de la mise à jour.\nRéessayez plus tard.",
                reply_markup=self.keyboards.main_menu()
            )
