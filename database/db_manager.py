from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from database.models import Team, Match, TeamStats, Prediction, User, UserSubscription, ModelPerformance, get_session

class DatabaseManager:
    """Gestionnaire pour toutes les opérations de base de données"""
    
    def __init__(self):
        self.session = get_session()
    
    # ========== TEAMS ==========
    
    def create_team(self, name: str, country: str = None, league: str = None) -> Team:
        """Crée une nouvelle équipe"""
        team = Team(name=name, country=country, league=league)
        self.session.add(team)
        self.session.commit()
        return team
    
    def get_team_by_name(self, name: str) -> Optional[Team]:
        """Récupère une équipe par son nom"""
        return self.session.query(Team).filter(Team.name == name).first()
    
    def get_or_create_team(self, name: str, country: str = None, league: str = None) -> Team:
        """Récupère ou crée une équipe"""
        team = self.get_team_by_name(name)
        if not team:
            team = self.create_team(name, country, league)
        return team
    
    # ========== MATCHES ==========
    
    def create_match(self, home_team_name: str, away_team_name: str, 
                    match_date: datetime, league: str) -> Match:
        """Crée un nouveau match"""
        home_team = self.get_or_create_team(home_team_name, league=league)
        away_team = self.get_or_create_team(away_team_name, league=league)
        
        match = Match(
            home_team_id=home_team.id,
            away_team_id=away_team.id,
            league=league,
            match_date=match_date
        )
        self.session.add(match)
        self.session.commit()
        return match
    
    def get_upcoming_matches(self, days: int = 7, league: str = None) -> List[Match]:
        """Récupère les matchs à venir"""
        now = datetime.utcnow()
        future_date = now + timedelta(days=days)
        
        query = self.session.query(Match).filter(
            Match.match_date >= now,
            Match.match_date <= future_date,
            Match.is_finished == False
        )
        
        if league:
            query = query.filter(Match.league == league)
        
        return query.order_by(Match.match_date).all()
    
    def get_match_by_id(self, match_id: int) -> Optional[Match]:
        """Récupère un match par ID"""
        return self.session.query(Match).filter(Match.id == match_id).first()
    
    def update_match_result(self, match_id: int, home_score: int, away_score: int):
        """Met à jour le résultat d'un match"""
        match = self.get_match_by_id(match_id)
        if match:
            match.home_score = home_score
            match.away_score = away_score
            match.is_finished = True
            
            # Déterminer le résultat
            if home_score > away_score:
                match.result = 'H'
            elif home_score < away_score:
                match.result = 'A'
            else:
                match.result = 'D'
            
            self.session.commit()
            
            # Vérifier la prédiction si elle existe
            if match.prediction:
                self._update_prediction_accuracy(match.prediction, match.result)
    
    def get_team_matches(self, team_name: str, limit: int = 10) -> List[Match]:
        """Récupère les derniers matchs d'une équipe"""
        team = self.get_team_by_name(team_name)
        if not team:
            return []
        
        matches = self.session.query(Match).filter(
            ((Match.home_team_id == team.id) | (Match.away_team_id == team.id)),
            Match.is_finished == True
        ).order_by(Match.match_date.desc()).limit(limit).all()
        
        return matches
    
    def get_head_to_head(self, team1_name: str, team2_name: str, limit: int = 10) -> List[Match]:
        """Récupère l'historique des confrontations directes"""
        team1 = self.get_team_by_name(team1_name)
        team2 = self.get_team_by_name(team2_name)
        
        if not team1 or not team2:
            return []
        
        matches = self.session.query(Match).filter(
            ((Match.home_team_id == team1.id) & (Match.away_team_id == team2.id)) |
            ((Match.home_team_id == team2.id) & (Match.away_team_id == team1.id)),
            Match.is_finished == True
        ).order_by(Match.match_date.desc()).limit(limit).all()
        
        return matches
    
    # ========== TEAM STATS ==========
    
    def update_team_stats(self, team_name: str, season: str, stats_data: dict):
        """Met à jour les statistiques d'une équipe"""
        team = self.get_or_create_team(team_name)
        
        # Chercher les stats existantes
        stats = self.session.query(TeamStats).filter(
            TeamStats.team_id == team.id,
            TeamStats.season == season
        ).first()
        
        if not stats:
            stats = TeamStats(team_id=team.id, season=season)
            self.session.add(stats)
        
        # Mettre à jour les stats
        for key, value in stats_data.items():
            if hasattr(stats, key):
                setattr(stats, key, value)
        
        stats.updated_at = datetime.utcnow()
        self.session.commit()
        return stats
    
    def get_team_stats(self, team_name: str, season: str = None) -> Optional[TeamStats]:
        """Récupère les statistiques d'une équipe"""
        team = self.get_team_by_name(team_name)
        if not team:
            return None
        
        query = self.session.query(TeamStats).filter(TeamStats.team_id == team.id)
        
        if season:
            query = query.filter(TeamStats.season == season)
        
        return query.order_by(TeamStats.updated_at.desc()).first()
    
    # ========== PREDICTIONS ==========
    
    def create_prediction(self, match_id: int, prediction_data: dict) -> Prediction:
        """Crée une nouvelle prédiction"""
        prediction = Prediction(match_id=match_id, **prediction_data)
        self.session.add(prediction)
        self.session.commit()
        return prediction
    
    def get_prediction_by_match(self, match_id: int) -> Optional[Prediction]:
        """Récupère la prédiction pour un match"""
        return self.session.query(Prediction).filter(Prediction.match_id == match_id).first()
    
    def get_recent_predictions(self, limit: int = 10) -> List[Prediction]:
        """Récupère les prédictions récentes"""
        return self.session.query(Prediction).order_by(
            Prediction.created_at.desc()
        ).limit(limit).all()
    
    def _update_prediction_accuracy(self, prediction: Prediction, actual_result: str):
        """Met à jour la précision d'une prédiction"""
        prediction.was_correct = (prediction.predicted_result == actual_result)
        self.session.commit()
        
        # Mettre à jour les performances du modèle
        self._update_model_performance(prediction)
    
    # ========== USERS ==========
    
    def create_or_update_user(self, telegram_id: int, username: str = None, 
                             first_name: str = None, last_name: str = None) -> User:
        """Crée ou met à jour un utilisateur"""
        user = self.session.query(User).filter(User.telegram_id == telegram_id).first()
        
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            self.session.add(user)
        else:
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.last_active = datetime.utcnow()
        
        self.session.commit()
        return user
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Récupère un utilisateur par son ID Telegram"""
        return self.session.query(User).filter(User.telegram_id == telegram_id).first()
    
    def increment_user_predictions(self, telegram_id: int):
        """Incrémente le compteur de prédictions d'un utilisateur"""
        user = self.get_user_by_telegram_id(telegram_id)
        if user:
            user.predictions_received += 1
            self.session.commit()
    
    # ========== MODEL PERFORMANCE ==========
    
    def _update_model_performance(self, prediction: Prediction):
        """Met à jour les performances du modèle"""
        perf = self.session.query(ModelPerformance).filter(
            ModelPerformance.model_version == prediction.model_version
        ).first()
        
        if not perf:
            perf = ModelPerformance(model_version=prediction.model_version)
            self.session.add(perf)
        
        perf.total_predictions += 1
        if prediction.was_correct:
            perf.correct_predictions += 1
        
        # Calculer l'accuracy
        if perf.total_predictions > 0:
            perf.accuracy = perf.correct_predictions / perf.total_predictions
        
        # Statistiques par type
        if prediction.predicted_result == 'H':
            perf.home_wins_predicted += 1
            if prediction.was_correct:
                perf.home_wins_correct += 1
        elif prediction.predicted_result == 'D':
            perf.draws_predicted += 1
            if prediction.was_correct:
                perf.draws_correct += 1
        elif prediction.predicted_result == 'A':
            perf.away_wins_predicted += 1
            if prediction.was_correct:
                perf.away_wins_correct += 1
        
        perf.evaluation_date = datetime.utcnow()
        self.session.commit()
    
    def get_model_performance(self, model_version: str = None) -> Optional[ModelPerformance]:
        """Récupère les performances du modèle"""
        query = self.session.query(ModelPerformance)
        
        if model_version:
            query = query.filter(ModelPerformance.model_version == model_version)
        
        return query.order_by(ModelPerformance.evaluation_date.desc()).first()
    
    def close(self):
        """Ferme la session"""
        self.session.close()
