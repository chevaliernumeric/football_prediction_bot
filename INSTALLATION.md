# Guide d'Installation et de Déploiement

## 📋 Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Un compte Telegram
- 2-4 GB d'espace disque

## 🚀 Installation Rapide

### 1. Cloner ou télécharger le projet

```bash
cd football_prediction_bot
```

### 2. Créer un environnement virtuel (recommandé)

```bash
# Créer l'environnement virtuel
python3 -m venv venv

# Activer l'environnement
# Sur Linux/Mac:
source venv/bin/activate

# Sur Windows:
venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Créer votre bot Telegram

1. Ouvrez Telegram et cherchez **@BotFather**
2. Envoyez `/newbot`
3. Suivez les instructions pour créer votre bot
4. Copiez le **token** fourni (ressemble à: `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`)

### 5. Configurer le bot

Créez un fichier `.env` à la racine du projet:

```bash
cp .env.example .env
```

Éditez le fichier `.env` et ajoutez votre token:

```
TELEGRAM_TOKEN=votre_token_ici
DATABASE_URL=sqlite:///football_bot.db
```

### 6. Initialiser la base de données

```bash
python -c "from database.models import create_database; create_database()"
```

### 7. Entraîner le modèle ML (optionnel mais recommandé)

```bash
python train_model.py
```

Cette étape créera un modèle pré-entraîné avec des données synthétiques.

### 8. Lancer le bot

```bash
python main.py
```

Vous devriez voir:

```
✅ Bot démarré - En attente de messages...
```

### 9. Tester le bot

1. Ouvrez Telegram
2. Cherchez votre bot par son nom
3. Envoyez `/start`
4. Profitez des pronostics! ⚽

## 🔧 Configuration Avancée

### Base de données PostgreSQL (Production)

Pour une utilisation en production, PostgreSQL est recommandé:

1. Installer PostgreSQL
2. Créer une base de données:
```sql
CREATE DATABASE football_bot;
```

3. Modifier `.env`:
```
DATABASE_URL=postgresql://user:password@localhost/football_bot
```

### Variables d'environnement disponibles

```bash
# Obligatoire
TELEGRAM_TOKEN=votre_token

# Base de données
DATABASE_URL=sqlite:///football_bot.db

# Scraping (optionnel)
SCRAPING_DELAY=2

# ML (optionnel)
MIN_TRAINING_SAMPLES=1000
```

## 📊 Mise à jour des données

Le bot utilise du scraping pour collecter les données. Pour mettre à jour:

```bash
# Via le bot Telegram
/settings > Mettre à jour données

# Ou via script Python
python -c "from scraper.data_collector import FootballDataCollector; from database.db_manager import DatabaseManager; dc = FootballDataCollector(); db = DatabaseManager(); dc.update_all_data(db)"
```

## 🐳 Déploiement avec Docker (Optionnel)

Créer un `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

Lancer avec Docker:

```bash
docker build -t football-bot .
docker run -d --env-file .env football-bot
```

## 🌐 Déploiement sur Serveur

### Option 1: VPS (DigitalOcean, AWS, etc.)

```bash
# Sur le serveur
git clone votre_repo
cd football_prediction_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Créer le fichier .env avec vos credentials

# Lancer avec nohup
nohup python main.py &
```

### Option 2: Heroku

```bash
# Créer Procfile
echo "worker: python main.py" > Procfile

# Déployer
heroku create nom-de-votre-bot
heroku config:set TELEGRAM_TOKEN=votre_token
git push heroku main
```

### Option 3: systemd (Linux)

Créer `/etc/systemd/system/football-bot.service`:

```ini
[Unit]
Description=Football Prediction Bot
After=network.target

[Service]
Type=simple
User=votre_user
WorkingDirectory=/chemin/vers/football_prediction_bot
ExecStart=/chemin/vers/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Activer:
```bash
sudo systemctl enable football-bot
sudo systemctl start football-bot
sudo systemctl status football-bot
```

## 🔍 Dépannage

### Problème: "ModuleNotFoundError"
```bash
# Réinstallez les dépendances
pip install -r requirements.txt --upgrade
```

### Problème: "Token invalide"
- Vérifiez que le token dans `.env` est correct
- Assurez-vous qu'il n'y a pas d'espaces avant/après le token

### Problème: "Base de données verrouillée"
```bash
# Utilisez PostgreSQL au lieu de SQLite pour la production
```

### Problème: Le bot ne répond pas
```bash
# Vérifiez les logs
tail -f bot.log

# Vérifiez que le bot tourne
ps aux | grep python
```

## 📈 Amélioration des Prédictions

Plus vous avez de données réelles, meilleures seront les prédictions:

1. Collectez régulièrement les résultats de matchs
2. Réentraînez le modèle périodiquement:
```bash
python train_model.py
```

3. Surveillez les performances:
```bash
# Dans le bot
/performance
```

## 🔐 Sécurité

- **Ne jamais** commiter le fichier `.env`
- Gardez votre token secret
- Utilisez des variables d'environnement en production
- Limitez les accès à la base de données

## 📞 Support

Pour toute question:
- Vérifiez les logs: `bot.log`
- Consultez la documentation Telegram Bot API
- Vérifiez les issues GitHub du projet

## 🎯 Prochaines Étapes

1. Personnaliser les ligues supportées dans `config.py`
2. Améliorer le scraping avec vos sources préférées
3. Ajouter plus de features au modèle ML
4. Implémenter des notifications programmées
5. Créer des rapports hebdomadaires automatiques

Bon pronostic! ⚽🎯
