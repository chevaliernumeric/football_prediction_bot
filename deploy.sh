#!/bin/bash
# Script de déploiement automatique du Bot de Pronostics Football

set -e  # Arrêter en cas d'erreur

echo "========================================"
echo "⚽ Déploiement du Bot de Pronostics IA"
echo "========================================"
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Vérifier Python
echo -e "${YELLOW}🔍 Vérification de Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 n'est pas installé!${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python 3 trouvé${NC}"

# Vérifier pip
echo -e "${YELLOW}🔍 Vérification de pip...${NC}"
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    echo -e "${RED}❌ pip n'est pas installé!${NC}"
    exit 1
fi
echo -e "${GREEN}✅ pip trouvé${NC}"

# Créer l'environnement virtuel
echo -e "${YELLOW}📦 Création de l'environnement virtuel...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ Environnement virtuel créé${NC}"
else
    echo -e "${GREEN}✅ Environnement virtuel existe déjà${NC}"
fi

# Activer l'environnement virtuel
echo -e "${YELLOW}🔄 Activation de l'environnement virtuel...${NC}"
source venv/bin/activate

# Mettre à jour pip
echo -e "${YELLOW}📦 Mise à jour de pip...${NC}"
pip install --upgrade pip > /dev/null 2>&1

# Installer les dépendances
echo -e "${YELLOW}📦 Installation des dépendances...${NC}"
pip install -r requirements.txt

echo -e "${GREEN}✅ Dépendances installées${NC}"

# Vérifier le fichier .env
echo -e "${YELLOW}🔍 Vérification de la configuration...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  Fichier .env non trouvé. Création...${NC}"
    cp .env.example .env
    echo -e "${RED}❌ IMPORTANT: Éditez le fichier .env et ajoutez votre TELEGRAM_TOKEN${NC}"
    echo -e "${YELLOW}   Pour obtenir un token:${NC}"
    echo -e "${YELLOW}   1. Parlez à @BotFather sur Telegram${NC}"
    echo -e "${YELLOW}   2. Utilisez /newbot${NC}"
    echo -e "${YELLOW}   3. Copiez le token dans .env${NC}"
    echo ""
    read -p "Appuyez sur Entrée après avoir configuré le token..."
fi

# Vérifier que le token est configuré
if grep -q "VOTRE_TOKEN_ICI" .env || grep -q "votre_token" .env; then
    echo -e "${RED}❌ Le token Telegram n'est pas configuré dans .env!${NC}"
    echo -e "${YELLOW}   Éditez le fichier .env et remplacez le token${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Configuration validée${NC}"

# Initialiser la base de données
echo -e "${YELLOW}📊 Initialisation de la base de données...${NC}"
python manage.py init
echo -e "${GREEN}✅ Base de données initialisée${NC}"

# Entraîner le modèle
echo -e "${YELLOW}🤖 Entraînement du modèle ML...${NC}"
echo -e "${YELLOW}   (Cela peut prendre quelques minutes)${NC}"
python train_model.py
echo -e "${GREEN}✅ Modèle entraîné${NC}"

# Tester le système
echo -e "${YELLOW}🧪 Test du système...${NC}"
python test_system.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Tous les tests sont passés!${NC}"
else
    echo -e "${RED}❌ Certains tests ont échoué${NC}"
    echo -e "${YELLOW}   Vérifiez les erreurs ci-dessus${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✅ Déploiement réussi!${NC}"
echo "========================================"
echo ""
echo -e "${YELLOW}Pour démarrer le bot:${NC}"
echo "  python main.py"
echo ""
echo -e "${YELLOW}Pour le démarrer en arrière-plan (Linux):${NC}"
echo "  nohup python main.py &"
echo ""
echo -e "${YELLOW}Pour l'installer comme service (Linux):${NC}"
echo "  Consultez INSTALLATION.md"
echo ""
echo -e "${GREEN}Bon pronostic! ⚽🎯${NC}"
