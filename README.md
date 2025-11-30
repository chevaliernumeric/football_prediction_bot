# Bot Telegram de Pronostics Football avec IA

## Description
Bot Telegram intelligent utilisant le Machine Learning pour prédire les résultats des matchs de football.

## Fonctionnalités
- ✅ Pronostics automatiques basés sur ML
- ✅ Analyse de matchs en temps réel
- ✅ Historique et suivi des performances
- ✅ Notifications automatiques
- ✅ Statistiques détaillées
- ✅ Scraping automatique de données

## Structure du Projet
```
football_prediction_bot/
├── bot/
│   ├── __init__.py
│   ├── telegram_bot.py      # Bot Telegram principal
│   ├── handlers.py           # Gestionnaires de commandes
│   └── keyboards.py          # Claviers inline
├── ml/
│   ├── __init__.py
│   ├── model.py              # Modèle ML
│   ├── trainer.py            # Entraînement du modèle
│   └── predictor.py          # Prédictions
├── scraper/
│   ├── __init__.py
│   ├── data_collector.py     # Collecte de données
│   └── sources.py            # Sources de données
├── database/
│   ├── __init__.py
│   ├── models.py             # Modèles de données
│   └── db_manager.py         # Gestionnaire DB
├── utils/
│   ├── __init__.py
│   └── helpers.py            # Fonctions utilitaires
├── config.py                 # Configuration
├── requirements.txt          # Dépendances
└── main.py                   # Point d'entrée
```

## Installation

1. Cloner le projet
2. Installer les dépendances : `pip install -r requirements.txt`
3. Configurer le token Telegram dans `config.py`
4. Lancer le bot : `python main.py`

## Configuration
Créer un fichier `.env` avec :
```
TELEGRAM_TOKEN=votre_token_telegram
DATABASE_URL=sqlite:///football_bot.db
```

## Commandes du Bot
- `/start` - Démarrer le bot
- `/predict` - Obtenir un pronostic
- `/stats` - Voir les statistiques
- `/history` - Historique des prédictions
- `/upcoming` - Matchs à venir
- `/performance` - Performance du modèle
