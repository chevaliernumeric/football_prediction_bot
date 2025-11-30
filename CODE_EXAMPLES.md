# 💡 Exemples de Code pour Extensions

## 1️⃣ Ajouter une Commande Personnalisée

### Exemple: Commande `/top_teams`

**Dans `bot/handlers.py`:**

```python
async def top_teams_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Affiche le top 10 des équipes par points"""
    
    from database.models import TeamStats
    
    # Récupérer les meilleures équipes
    top_teams = self.db.session.query(TeamStats).order_by(
        TeamStats.points.desc()
    ).limit(10).all()
    
    text = "🏆 **TOP 10 ÉQUIPES**\n\n"
    
    for i, team_stats in enumerate(top_teams, 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        text += f"{medal} {team_stats.team.name}\n"
        text += f"   Points: {team_stats.points} | Position: {team_stats.position}\n\n"
    
    await update.message.reply_text(text, parse_mode='Markdown')
```

**Dans `bot/telegram_bot.py`:**

```python
# Ajouter dans setup_handlers()
self.application.add_handler(CommandHandler("top_teams", self.handlers.top_teams_command))
```

## 2️⃣ Système de Favoris

### Ajouter des Équipes Favorites

**Nouveau fichier: `database/favorites.py`**

```python
from database.models import Base
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from datetime import datetime

class UserFavorite(Base):
    __tablename__ = 'user_favorites'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    team_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
```

**Dans `bot/handlers.py`:**

```python
async def add_favorite(self, query, context):
    """Ajouter une équipe aux favoris"""
    team_name = query.data.replace("add_fav_", "")
    user_id = query.from_user.id
    
    # Sauvegarder dans la DB
    from database.favorites import UserFavorite
    
    favorite = UserFavorite(
        user_id=user_id,
        team_name=team_name
    )
    self.db.session.add(favorite)
    self.db.session.commit()
    
    await query.answer("⭐ Équipe ajoutée aux favoris!")
```

## 3️⃣ Notifications Programmées

### Envoyer des Pronostics Quotidiens

**Nouveau fichier: `bot/scheduler.py`**

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta

class DailyNotifications:
    def __init__(self, bot, db_manager):
        self.bot = bot
        self.db = db_manager
        self.scheduler = AsyncIOScheduler()
    
    def start(self):
        """Démarre le scheduler"""
        # Tous les jours à 10h
        self.scheduler.add_job(
            self.send_daily_predictions,
            'cron',
            hour=10,
            minute=0
        )
        self.scheduler.start()
    
    async def send_daily_predictions(self):
        """Envoie les pronostics du jour"""
        from database.models import User
        
        # Récupérer tous les utilisateurs avec notifications activées
        users = self.db.session.query(User).filter(
            User.notifications_enabled == True
        ).all()
        
        # Récupérer les matchs du jour
        today_matches = self.db.get_upcoming_matches(days=1)
        
        if not today_matches:
            return
        
        # Préparer le message
        message = "🌅 **Pronostics du Jour**\n\n"
        for match in today_matches[:5]:  # Top 5 matchs
            message += f"⚽ {match.home_team.name} vs {match.away_team.name}\n"
            message += f"🏆 {match.league}\n"
            message += f"📅 {match.match_date.strftime('%H:%M')}\n\n"
        
        # Envoyer à tous les utilisateurs
        for user in users:
            try:
                await self.bot.send_message(
                    chat_id=user.telegram_id,
                    text=message,
                    parse_mode='Markdown'
                )
            except Exception as e:
                print(f"Erreur envoi à {user.telegram_id}: {e}")
```

**Dans `bot/telegram_bot.py`:**

```python
from bot.scheduler import DailyNotifications

# Dans __init__
self.scheduler = DailyNotifications(self.application.bot, self.handlers.db)

# Dans run()
self.scheduler.start()
```

## 4️⃣ Analyse des Buteurs

### Prédire les Buteurs Probables

**Nouveau fichier: `ml/scorer_predictor.py`**

```python
class ScorerPredictor:
    def __init__(self):
        self.player_stats = {}  # Cache des stats joueurs
    
    def predict_scorers(self, match, num_predictions=3):
        """Prédit les buteurs probables"""
        
        # Récupérer les stats des joueurs
        home_players = self.get_team_players(match.home_team.name)
        away_players = self.get_team_players(match.away_team.name)
        
        # Calculer les probabilités
        home_scorers = []
        for player in home_players:
            prob = self.calculate_scoring_probability(player)
            home_scorers.append((player['name'], prob))
        
        away_scorers = []
        for player in away_players:
            prob = self.calculate_scoring_probability(player)
            away_scorers.append((player['name'], prob))
        
        # Trier et retourner top N
        home_top = sorted(home_scorers, key=lambda x: x[1], reverse=True)[:num_predictions]
        away_top = sorted(away_scorers, key=lambda x: x[1], reverse=True)[:num_predictions]
        
        return {
            'home': home_top,
            'away': away_top
        }
    
    def calculate_scoring_probability(self, player):
        """Calcule la probabilité de marquer"""
        goals = player.get('goals', 0)
        matches = player.get('matches', 1)
        form = player.get('form', 0.5)
        
        # Formule simple
        prob = (goals / matches) * form
        return min(prob, 1.0)
```

## 5️⃣ Comparaison d'Équipes

### Comparer Deux Équipes

**Dans `bot/handlers.py`:**

```python
async def compare_teams(self, query, context):
    """Compare deux équipes statistiquement"""
    
    # Exemple: callback_data = "compare_team1_vs_team2"
    teams = query.data.replace("compare_", "").split("_vs_")
    team1_name, team2_name = teams[0], teams[1]
    
    # Récupérer les stats
    team1_stats = self.db.get_team_stats(team1_name)
    team2_stats = self.db.get_team_stats(team2_name)
    
    # Créer le comparatif
    text = f"📊 **Comparaison**\n\n"
    text += f"**{team1_name}** vs **{team2_name}**\n\n"
    
    # Victoires
    text += f"🏆 Victoires:\n"
    text += f"   {team1_name}: {team1_stats.wins}\n"
    text += f"   {team2_name}: {team2_stats.wins}\n\n"
    
    # Buts marqués
    text += f"⚽ Buts marqués:\n"
    text += f"   {team1_name}: {team1_stats.goals_scored}\n"
    text += f"   {team2_name}: {team2_stats.goals_scored}\n\n"
    
    # Forme
    text += f"📈 Forme récente:\n"
    text += f"   {team1_name}: {team1_stats.recent_form}\n"
    text += f"   {team2_name}: {team2_stats.recent_form}\n\n"
    
    # Position
    text += f"📍 Position:\n"
    text += f"   {team1_name}: #{team1_stats.position}\n"
    text += f"   {team2_name}: #{team2_stats.position}\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')
```

## 6️⃣ Graphiques de Statistiques

### Générer des Graphiques

**Installer matplotlib:**
```bash
pip install matplotlib
```

**Nouveau fichier: `utils/charts.py`**

```python
import matplotlib.pyplot as plt
import io

class ChartGenerator:
    @staticmethod
    def create_form_chart(team_stats):
        """Crée un graphique de forme"""
        form = team_stats.recent_form
        
        # Convertir en valeurs
        values = []
        for char in form:
            if char == 'W':
                values.append(3)
            elif char == 'D':
                values.append(1)
            else:
                values.append(0)
        
        # Créer le graphique
        plt.figure(figsize=(10, 5))
        plt.plot(values, marker='o', linewidth=2, markersize=8)
        plt.title(f'Forme de {team_stats.team.name}')
        plt.ylabel('Points')
        plt.xlabel('Matchs')
        plt.grid(True)
        
        # Sauvegarder en mémoire
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plt.close()
        
        return buf

# Utilisation dans handlers.py
async def show_team_chart(self, query, context):
    team_name = query.data.replace("chart_", "")
    team_stats = self.db.get_team_stats(team_name)
    
    from utils.charts import ChartGenerator
    chart = ChartGenerator.create_form_chart(team_stats)
    
    await query.message.reply_photo(
        photo=chart,
        caption=f"📈 Forme de {team_name}"
    )
```

## 7️⃣ Export des Données

### Exporter l'Historique en CSV

**Dans `bot/handlers.py`:**

```python
async def export_history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Exporte l'historique en CSV"""
    import csv
    from io import StringIO
    
    user = self.db.get_user_by_telegram_id(update.effective_user.id)
    predictions = self.db.get_recent_predictions(limit=100)
    
    # Créer le CSV
    output = StringIO()
    writer = csv.writer(output)
    
    # En-têtes
    writer.writerow([
        'Date', 'Équipe Domicile', 'Équipe Extérieur', 
        'Prédiction', 'Confiance', 'Résultat Réel', 'Correct'
    ])
    
    # Données
    for pred in predictions:
        match = pred.match
        writer.writerow([
            match.match_date.strftime('%Y-%m-%d'),
            match.home_team.name,
            match.away_team.name,
            pred.predicted_result,
            f"{pred.confidence:.2%}",
            match.result if match.is_finished else 'N/A',
            '✅' if pred.was_correct else '❌' if match.is_finished else '⏳'
        ])
    
    # Envoyer le fichier
    output.seek(0)
    await update.message.reply_document(
        document=output.getvalue().encode('utf-8'),
        filename='historique_predictions.csv',
        caption='📊 Votre historique de prédictions'
    )
```

## 8️⃣ Système de Badges

### Attribuer des Badges aux Utilisateurs

**Dans `database/models.py`:**

```python
class Badge(Base):
    __tablename__ = 'badges'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    description = Column(String(200))
    icon = Column(String(10))  # Emoji
    requirement = Column(String(100))  # Ex: "10_predictions"

class UserBadge(Base):
    __tablename__ = 'user_badges'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    badge_id = Column(Integer, ForeignKey('badges.id'))
    earned_at = Column(DateTime, default=datetime.utcnow)
```

**Vérification des badges:**

```python
def check_and_award_badges(self, user_id):
    """Vérifie et attribue les badges"""
    user = self.db.get_user_by_telegram_id(user_id)
    
    badges_to_award = []
    
    # Badge débutant
    if user.predictions_received >= 10:
        badges_to_award.append('rookie')
    
    # Badge expert
    if user.predictions_received >= 100:
        badges_to_award.append('expert')
    
    # Attribuer les badges
    for badge_name in badges_to_award:
        self.award_badge(user.id, badge_name)
```

## 9️⃣ Mode Premium

### Système d'Abonnement

**Dans `database/models.py`:**

```python
class Subscription(Base):
    __tablename__ = 'subscriptions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    plan = Column(String(20))  # 'free', 'premium', 'vip'
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
```

**Vérification du statut:**

```python
def is_premium_user(self, user_id):
    """Vérifie si l'utilisateur est premium"""
    from database.models import Subscription
    
    sub = self.db.session.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.is_active == True,
        Subscription.expires_at > datetime.now()
    ).first()
    
    return sub is not None and sub.plan in ['premium', 'vip']
```

## 🔟 Intégration API Externe

### Utiliser une API Football (si disponible)

**Nouveau fichier: `scraper/football_api.py`**

```python
import requests

class FootballAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.football-data.org/v4"
    
    def get_matches(self, league_code):
        """Récupère les matchs d'une ligue"""
        headers = {'X-Auth-Token': self.api_key}
        
        response = requests.get(
            f"{self.base_url}/competitions/{league_code}/matches",
            headers=headers
        )
        
        if response.status_code == 200:
            return response.json()['matches']
        return []
    
    def get_team_stats(self, team_id):
        """Récupère les stats d'une équipe"""
        headers = {'X-Auth-Token': self.api_key}
        
        response = requests.get(
            f"{self.base_url}/teams/{team_id}",
            headers=headers
        )
        
        if response.status_code == 200:
            return response.json()
        return None
```

---

## 📝 Notes Importantes

1. **Testez toujours** vos modifications avec `python test_system.py`
2. **Sauvegardez la DB** avant les changements majeurs
3. **Utilisez l'environnement virtuel** pour les dépendances
4. **Documentez** vos nouvelles fonctionnalités
5. **Suivez la structure** du projet pour la cohérence

## 🎯 Prochains Ajouts Recommandés

1. ✅ Système de notifications push
2. ✅ Dashboard web avec Flask
3. ✅ API REST pour accès externe
4. ✅ Analyse vidéo des matchs
5. ✅ Prédiction des buteurs
6. ✅ Système de paris simulés
7. ✅ Intégration réseaux sociaux
8. ✅ Mode tournoi/compétition

Amusez-vous bien avec les extensions! 🚀
