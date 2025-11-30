from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
import config

Base = declarative_base()

class Team(Base):
    """Modèle pour les équipes"""
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    country = Column(String(50))
    league = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    home_matches = relationship('Match', foreign_keys='Match.home_team_id', back_populates='home_team')
    away_matches = relationship('Match', foreign_keys='Match.away_team_id', back_populates='away_team')
    stats = relationship('TeamStats', back_populates='team')

class Match(Base):
    """Modèle pour les matchs"""
    __tablename__ = 'matches'
    
    id = Column(Integer, primary_key=True)
    home_team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    away_team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    league = Column(String(100))
    match_date = Column(DateTime, nullable=False)
    home_score = Column(Integer)
    away_score = Column(Integer)
    result = Column(String(1))  # H (home win), D (draw), A (away win)
    is_finished = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    home_team = relationship('Team', foreign_keys=[home_team_id], back_populates='home_matches')
    away_team = relationship('Team', foreign_keys=[away_team_id], back_populates='away_matches')
    prediction = relationship('Prediction', back_populates='match', uselist=False)

class TeamStats(Base):
    """Statistiques des équipes"""
    __tablename__ = 'team_stats'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    season = Column(String(20))
    
    # Statistiques générales
    matches_played = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    goals_scored = Column(Integer, default=0)
    goals_conceded = Column(Integer, default=0)
    points = Column(Integer, default=0)
    position = Column(Integer)
    
    # Statistiques domicile
    home_matches = Column(Integer, default=0)
    home_wins = Column(Integer, default=0)
    home_draws = Column(Integer, default=0)
    home_losses = Column(Integer, default=0)
    home_goals_scored = Column(Integer, default=0)
    home_goals_conceded = Column(Integer, default=0)
    
    # Statistiques extérieur
    away_matches = Column(Integer, default=0)
    away_wins = Column(Integer, default=0)
    away_draws = Column(Integer, default=0)
    away_losses = Column(Integer, default=0)
    away_goals_scored = Column(Integer, default=0)
    away_goals_conceded = Column(Integer, default=0)
    
    # Forme récente (5 derniers matchs)
    recent_form = Column(String(5))  # Ex: "WWDLW"
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relation
    team = relationship('Team', back_populates='stats')

class Prediction(Base):
    """Prédictions du modèle"""
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey('matches.id'), nullable=False)
    
    # Prédictions
    predicted_result = Column(String(1))  # H, D, A
    home_win_probability = Column(Float)
    draw_probability = Column(Float)
    away_win_probability = Column(Float)
    
    # Prédiction de score
    predicted_home_score = Column(Float)
    predicted_away_score = Column(Float)
    
    # Métriques
    confidence = Column(Float)  # Confiance globale de la prédiction
    model_version = Column(String(20))
    
    # Résultat réel
    was_correct = Column(Boolean)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relation
    match = relationship('Match', back_populates='prediction')

class User(Base):
    """Utilisateurs du bot"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    
    # Préférences
    notifications_enabled = Column(Boolean, default=True)
    favorite_league = Column(String(100))
    
    # Statistiques
    predictions_received = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    
    # Relations
    subscriptions = relationship('UserSubscription', back_populates='user')

class UserSubscription(Base):
    """Abonnements des utilisateurs aux équipes/ligues"""
    __tablename__ = 'user_subscriptions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    subscription_type = Column(String(20))  # 'team' ou 'league'
    subscription_value = Column(String(100))  # Nom de l'équipe ou ligue
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relation
    user = relationship('User', back_populates='subscriptions')

class ModelPerformance(Base):
    """Suivi des performances du modèle"""
    __tablename__ = 'model_performance'
    
    id = Column(Integer, primary_key=True)
    model_version = Column(String(20))
    
    # Métriques
    total_predictions = Column(Integer, default=0)
    correct_predictions = Column(Integer, default=0)
    accuracy = Column(Float)
    
    # Par type de résultat
    home_wins_predicted = Column(Integer, default=0)
    home_wins_correct = Column(Integer, default=0)
    draws_predicted = Column(Integer, default=0)
    draws_correct = Column(Integer, default=0)
    away_wins_predicted = Column(Integer, default=0)
    away_wins_correct = Column(Integer, default=0)
    
    evaluation_date = Column(DateTime, default=datetime.utcnow)

# Fonction pour créer la base de données
def create_database():
    """Crée toutes les tables dans la base de données"""
    engine = create_engine(config.DATABASE_URL)
    Base.metadata.create_all(engine)
    print("✅ Base de données créée avec succès!")
    return engine

# Fonction pour obtenir une session
def get_session():
    """Retourne une session de base de données"""
    engine = create_engine(config.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    return Session()

if __name__ == '__main__':
    create_database()
