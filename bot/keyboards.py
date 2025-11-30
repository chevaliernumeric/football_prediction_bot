from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import config

class BotKeyboards:
    """Générateur de claviers inline pour le bot"""
    
    @staticmethod
    def main_menu():
        """Menu principal"""
        keyboard = [
            [
                InlineKeyboardButton("🔮 Nouveau Pronostic", callback_data="new_prediction"),
                InlineKeyboardButton("📊 Mes Stats", callback_data="my_stats")
            ],
            [
                InlineKeyboardButton("⚽ Matchs à venir", callback_data="upcoming_matches"),
                InlineKeyboardButton("📜 Historique", callback_data="history")
            ],
            [
                InlineKeyboardButton("🎯 Performance IA", callback_data="model_performance"),
                InlineKeyboardButton("⚙️ Paramètres", callback_data="settings")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def league_selection():
        """Sélection de ligue"""
        keyboard = []
        
        # Créer des boutons pour chaque ligue
        leagues = list(config.SUPPORTED_LEAGUES.keys())
        
        # Grouper par 2
        for i in range(0, len(leagues), 2):
            row = []
            for j in range(2):
                if i + j < len(leagues):
                    league = leagues[i + j]
                    row.append(InlineKeyboardButton(
                        league, 
                        callback_data=f"league_{league}"
                    ))
            keyboard.append(row)
        
        # Bouton "Toutes les ligues"
        keyboard.append([InlineKeyboardButton("🌍 Toutes les ligues", callback_data="league_all")])
        keyboard.append([InlineKeyboardButton("« Retour", callback_data="main_menu")])
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def match_selection(matches: list, page: int = 0, matches_per_page: int = 5):
        """Sélection de match avec pagination"""
        keyboard = []
        
        # Calculer les indices de pagination
        start_idx = page * matches_per_page
        end_idx = min(start_idx + matches_per_page, len(matches))
        
        # Boutons pour chaque match
        for i in range(start_idx, end_idx):
            match = matches[i]
            match_text = f"{match['home_team']} vs {match['away_team']}"
            keyboard.append([
                InlineKeyboardButton(
                    match_text,
                    callback_data=f"match_{match['id']}"
                )
            ])
        
        # Boutons de navigation
        nav_buttons = []
        if page > 0:
            nav_buttons.append(InlineKeyboardButton("◀️ Précédent", callback_data=f"matches_page_{page-1}"))
        if end_idx < len(matches):
            nav_buttons.append(InlineKeyboardButton("Suivant ▶️", callback_data=f"matches_page_{page+1}"))
        
        if nav_buttons:
            keyboard.append(nav_buttons)
        
        keyboard.append([InlineKeyboardButton("« Retour", callback_data="main_menu")])
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def prediction_actions(match_id: int):
        """Actions après une prédiction"""
        keyboard = [
            [
                InlineKeyboardButton("📊 Statistiques détaillées", callback_data=f"stats_{match_id}"),
            ],
            [
                InlineKeyboardButton("🔔 Recevoir notification", callback_data=f"notify_{match_id}"),
                InlineKeyboardButton("🔮 Autre pronostic", callback_data="new_prediction")
            ],
            [
                InlineKeyboardButton("« Menu principal", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def settings_menu():
        """Menu des paramètres"""
        keyboard = [
            [
                InlineKeyboardButton("🔔 Notifications ON/OFF", callback_data="toggle_notifications")
            ],
            [
                InlineKeyboardButton("⚽ Ligue favorite", callback_data="set_favorite_league")
            ],
            [
                InlineKeyboardButton("🔄 Mettre à jour données", callback_data="update_data")
            ],
            [
                InlineKeyboardButton("« Retour", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def confidence_indicator(confidence: float) -> str:
        """Génère un indicateur visuel de confiance"""
        if confidence >= 0.8:
            return "🟢🟢🟢🟢🟢"
        elif confidence >= 0.7:
            return "🟢🟢🟢🟢⚪"
        elif confidence >= 0.6:
            return "🟢🟢🟢⚪⚪"
        elif confidence >= 0.5:
            return "🟡🟡⚪⚪⚪"
        else:
            return "🔴⚪⚪⚪⚪"
    
    @staticmethod
    def result_emoji(result: str) -> str:
        """Emoji pour le résultat"""
        emojis = {
            'H': '🏠',  # Victoire domicile
            'D': '🤝',  # Match nul
            'A': '✈️'   # Victoire extérieur
        }
        return emojis.get(result, '❓')
    
    @staticmethod
    def yes_no_keyboard(callback_prefix: str):
        """Clavier Oui/Non générique"""
        keyboard = [
            [
                InlineKeyboardButton("✅ Oui", callback_data=f"{callback_prefix}_yes"),
                InlineKeyboardButton("❌ Non", callback_data=f"{callback_prefix}_no")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)

    @staticmethod
    def time_filter():
        """Filtre temporel pour les matchs"""
        keyboard = [
            [
                InlineKeyboardButton("📅 Aujourd'hui", callback_data="time_today"),
                InlineKeyboardButton("📅 Demain", callback_data="time_tomorrow")
            ],
            [
                InlineKeyboardButton("📅 Cette semaine", callback_data="time_week"),
                InlineKeyboardButton("📅 Ce mois", callback_data="time_month")
            ],
            [
                InlineKeyboardButton("« Retour", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
