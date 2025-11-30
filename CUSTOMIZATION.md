# 🎨 Guide de Personnalisation

## 📝 Personnaliser Votre Bot

### 1. Modifier les Ligues Supportées

**Fichier:** `config.py`

```python
SUPPORTED_LEAGUES = {
    'Premier League': 'england/premier-league',
    'La Liga': 'spain/la-liga',
    'Serie A': 'italy/serie-a',
    'Bundesliga': 'germany/bundesliga',
    'Ligue 1': 'france/ligue-1',
    'Champions League': 'europe/champions-league',
    
    # Ajoutez vos ligues:
    'Ligue Sénégalaise': 'senegal/ligue-1',
    'Europa League': 'europe/europa-league',
}
```

### 2. Personnaliser les Messages du Bot

**Fichier:** `config.py`

```python
BOT_MESSAGES = {
    'welcome': """
🤖 Bienvenue sur MON Bot de Pronostics!

Personnalisez ce message selon vos besoins...
    """,
    
    'help': """
Votre message d'aide personnalisé...
    """
}
```

### 3. Ajouter Votre Logo/Image

**Dans:** `bot/handlers.py`

Ajoutez cette fonction:

```python
async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Envoyer une image de bienvenue
    await update.message.reply_photo(
        photo='URL_DE_VOTRE_IMAGE',
        caption=config.BOT_MESSAGES['welcome']
    )
    
    await update.message.reply_text(
        "Que voulez-vous faire?",
        reply_markup=self.keyboards.main_menu()
    )
```

### 4. Modifier les Paramètres ML

**Fichier:** `config.py`

```python
ML_PARAMS = {
    'epochs': 100,              # Augmentez pour plus de précision
    'batch_size': 32,           # Ajustez selon votre RAM
    'validation_split': 0.2,    # 20% pour validation
    'learning_rate': 0.001,     # Taux d'apprentissage
    'dropout_rate': 0.3         # Régularisation
}
```

### 5. Ajouter Plus de Features ML

**Fichier:** `config.py`

```python
FEATURES = [
    # Vos nouvelles features:
    'home_team_form',
    'away_team_form',
    'weather_condition',        # Nouveau!
    'referee_strictness',       # Nouveau!
    'player_injuries',          # Nouveau!
    # ... etc
]
```

Puis implémentez-les dans `ml/model.py`:

```python
def prepare_features(self, home_stats, away_stats, h2h_stats, weather=None):
    features = []
    
    # Features existantes
    # ...
    
    # Nouvelles features
    if weather:
        features.append(weather['temperature'])
        features.append(weather['rain_probability'])
    
    return np.array(features).reshape(1, -1)
```

### 6. Personnaliser l'Interface (Boutons)

**Fichier:** `bot/keyboards.py`

```python
@staticmethod
def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("🔮 Pronostic", callback_data="new_prediction"),
            InlineKeyboardButton("⭐ Mes Favoris", callback_data="favorites")  # Nouveau!
        ],
        [
            InlineKeyboardButton("📊 Stats", callback_data="my_stats"),
            InlineKeyboardButton("🎁 Bonus", callback_data="bonus")  # Nouveau!
        ],
        # ... vos boutons personnalisés
    ]
    return InlineKeyboardMarkup(keyboard)
```

### 7. Ajouter des Notifications Programmées

**Nouveau fichier:** `bot/scheduler.py`

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

class NotificationScheduler:
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler()
    
    def start(self):
        # Notifications quotidiennes à 10h
        self.scheduler.add_job(
            self.send_daily_predictions,
            'cron',
            hour=10,
            minute=0
        )
        self.scheduler.start()
    
    async def send_daily_predictions(self):
        # Envoyer les pronostics du jour
        # à tous les utilisateurs abonnés
        pass
```

### 8. Personnaliser les Sources de Données

**Fichier:** `scraper/data_collector.py`

Ajoutez vos propres sources:

```python
def scrape_custom_source(self, league: str) -> List[Dict]:
    """Scrape depuis votre source favorite"""
    url = f"https://votre-source.com/{league}"
    
    soup = self._get_soup(url)
    
    # Votre logique de scraping
    matches = []
    
    # Parser les données...
    
    return matches
```

### 9. Ajouter une Langue (Multilingue)

**Nouveau fichier:** `locales/fr.py`

```python
TRANSLATIONS = {
    'welcome': "Bienvenue!",
    'predict': "Prédiction",
    'stats': "Statistiques",
    # ... toutes vos traductions
}
```

**Nouveau fichier:** `locales/en.py`

```python
TRANSLATIONS = {
    'welcome': "Welcome!",
    'predict': "Prediction",
    'stats': "Statistics",
    # ...
}
```

Puis dans `config.py`:

```python
LANGUAGE = 'fr'  # ou 'en', 'es', etc.
```

### 10. Ajouter un Système de Points/Récompenses

**Dans:** `database/models.py`

Ajoutez:

```python
class UserPoints(Base):
    __tablename__ = 'user_points'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(String)  # JSON des badges
```

**Dans:** `bot/handlers.py`

```python
def award_points(self, user_id: int, points: int):
    """Attribuer des points à un utilisateur"""
    # Logique de points
    pass
```

### 11. Personnaliser les Couleurs et Emojis

**Fichier:** `bot/keyboards.py`

```python
@staticmethod
def result_emoji(result: str) -> str:
    emojis = {
        'H': '🟢',  # Changez comme vous voulez
        'D': '🟡',
        'A': '🔴'
    }
    return emojis.get(result, '⚪')
```

### 12. Ajouter des Analyses Avancées

**Nouveau fichier:** `analytics/advanced_stats.py`

```python
class AdvancedAnalytics:
    def calculate_expected_goals(self, team_stats):
        """Calcule les xG (Expected Goals)"""
        pass
    
    def analyze_form_trend(self, recent_matches):
        """Analyse la tendance de forme"""
        pass
    
    def predict_scorers(self, match_data):
        """Prédit les buteurs probables"""
        pass
```

### 13. Intégrer des API Externes (si disponibles)

**Fichier:** `scraper/api_client.py`

```python
import requests

class FootballAPIClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.football-data.org/v4"
    
    def get_matches(self, league_id):
        headers = {'X-Auth-Token': self.api_key}
        response = requests.get(
            f"{self.base_url}/competitions/{league_id}/matches",
            headers=headers
        )
        return response.json()
```

### 14. Personnaliser le Format des Prédictions

**Dans:** `bot/handlers.py`

Modifiez `_format_prediction_message`:

```python
def _format_prediction_message(self, match, prediction):
    # Votre format personnalisé
    text = f"""
🎯 **SUPER PRONOSTIC**

{match.home_team.name} 🆚 {match.away_team.name}

⭐ Résultat prédit: {prediction['predicted_result']}
📊 Confiance: {prediction['confidence']*100:.0f}%
⚽ Score: {prediction['predicted_home_score']}-{prediction['predicted_away_score']}

💡 Conseil: {"Mise recommandée" if prediction['confidence'] > 0.7 else "Prudence conseillée"}
    """
    return text
```

### 15. Ajouter un Dashboard Web (Bonus)

**Nouveau fichier:** `web/dashboard.py`

```python
from flask import Flask, render_template
from database.db_manager import DatabaseManager

app = Flask(__name__)
db = DatabaseManager()

@app.route('/')
def index():
    stats = db.get_model_performance()
    return render_template('dashboard.html', stats=stats)

if __name__ == '__main__':
    app.run(port=5000)
```

## 🎯 Idées de Fonctionnalités Avancées

1. **Système d'abonnement premium**
   - Prédictions VIP avec plus de détails
   - Notifications en temps réel
   - Analyses exclusives

2. **Partage social**
   - Partager les prédictions sur Twitter/Facebook
   - Classement des meilleurs pronostiqueurs

3. **Chatbot conversationnel**
   - Répondre aux questions en langage naturel
   - "Qui va gagner entre X et Y?"

4. **Analyse vidéo** (avancé)
   - Intégrer l'analyse de highlights
   - Détection automatique de forme

5. **Paris simulés**
   - Suivre les gains hypothétiques
   - Classement des utilisateurs

## 📚 Ressources

- Documentation Telegram Bot API: https://core.telegram.org/bots/api
- TensorFlow/Keras: https://www.tensorflow.org/guide
- BeautifulSoup: https://www.crummy.com/software/BeautifulSoup/
- SQLAlchemy: https://docs.sqlalchemy.org/

## 💡 Conseil Final

Commencez par de petites modifications, testez, puis ajoutez progressivement plus de fonctionnalités. N'oubliez pas de tester avec `python test_system.py` après chaque modification importante!

Amusez-vous bien avec votre bot personnalisé! 🚀⚽
