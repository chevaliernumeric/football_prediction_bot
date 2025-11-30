# ⚽ Bot Telegram de Pronostics Football IA

## 🚀 Démarrage Rapide (5 minutes)

### Étape 1: Obtenir un Token Telegram
1. Ouvrez Telegram et cherchez **@BotFather**
2. Envoyez `/newbot`
3. Donnez un nom et un username à votre bot
4. **Copiez le token** (format: `123456789:ABCdefGhi...`)

### Étape 2: Configuration
```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer et ajouter votre token
nano .env
# ou
notepad .env  # Windows
```

Ajoutez votre token:
```
TELEGRAM_TOKEN=VOTRE_TOKEN_ICI
```

### Étape 3: Installation
```bash
# Installer les dépendances
pip install -r requirements.txt

# Initialiser la base de données
python manage.py init

# Entraîner le modèle (optionnel mais recommandé)
python train_model.py
```

### Étape 4: Lancer le Bot
```bash
python main.py
```

### Étape 5: Tester
1. Ouvrez Telegram
2. Cherchez votre bot
3. Envoyez `/start`
4. Profitez! 🎉

## 📚 Documentation Complète

- [Guide d'Installation Détaillé](INSTALLATION.md)
- [README Principal](README.md)

## 🛠️ Commandes Utiles

```bash
# Tester le système
python test_system.py

# Voir les statistiques
python manage.py stats

# Mettre à jour les données
python manage.py update

# Sauvegarder la base
python manage.py backup
```

## 🔧 Commandes du Bot

- `/start` - Démarrer le bot
- `/predict` - Obtenir un pronostic
- `/upcoming` - Matchs à venir
- `/stats` - Vos statistiques
- `/performance` - Performance du modèle
- `/history` - Historique des prédictions

## ⚽ Fonctionnalités

✅ Prédictions ML avancées  
✅ Support de 6+ ligues majeures  
✅ Analyse Head-to-Head  
✅ Scores de confiance  
✅ Historique des prédictions  
✅ Statistiques détaillées  
✅ Interface interactive  

## 🎯 Prochaines Étapes

1. Personnaliser les ligues dans `config.py`
2. Améliorer le scraping dans `scraper/data_collector.py`
3. Ajouter des features ML dans `ml/model.py`
4. Déployer sur un serveur (voir INSTALLATION.md)

## 📞 Besoin d'Aide?

- Vérifiez `bot.log` pour les erreurs
- Consultez `INSTALLATION.md` pour des instructions détaillées
- Testez avec `python test_system.py`

**Bon pronostic! ⚽🎯**
