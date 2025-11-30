import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import config
import logging

logger = logging.getLogger(__name__)

class FootballDataCollector:
    """Collecteur de données football depuis diverses sources web"""
    
    def __init__(self):
        self.headers = {'User-Agent': config.USER_AGENT}
        self.delay = config.SCRAPING_DELAY
    
    def _wait(self):
        """Attend entre les requêtes pour éviter le rate limiting"""
        time.sleep(self.delay)
    
    def _get_soup(self, url: str) -> Optional[BeautifulSoup]:
        """Récupère et parse une page web"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except Exception as e:
            logger.error(f"Erreur lors du scraping de {url}: {e}")
            return None
    
    # ========== FLASHSCORE ==========
    
    def scrape_flashscore_matches(self, league: str, date: datetime = None) -> List[Dict]:
        """Scrape les matchs depuis Flashscore"""
        matches = []
        
        if date is None:
            date = datetime.now()
        
        try:
            logger.info(f"Scraping des matchs pour {league}")
            
            # Matchs d'exemple - Ajustés pour aujourd'hui
            now = datetime.now()
            
            sample_matches = [
                {
                    'home_team': 'Manchester United',
                    'away_team': 'Liverpool',
                    'league': league,
                    'match_date': now + timedelta(hours=2),
                    'status': 'upcoming'
                },
                {
                    'home_team': 'Chelsea',
                    'away_team': 'Arsenal',
                    'league': league,
                    'match_date': now + timedelta(hours=4),
                    'status': 'upcoming'
                },
                {
                    'home_team': 'Barcelona',
                    'away_team': 'Real Madrid',
                    'league': league,
                    'match_date': now + timedelta(hours=6),
                    'status': 'upcoming'
                },
                {
                    'home_team': 'Bayern Munich',
                    'away_team': 'Dortmund',
                    'league': league,
                    'match_date': now + timedelta(days=1, hours=2),
                    'status': 'upcoming'
                },
                {
                    'home_team': 'PSG',
                    'away_team': 'Marseille',
                    'league': league,
                    'match_date': now + timedelta(days=1, hours=5),
                    'status': 'upcoming'
                }
            ]
            
            matches.extend(sample_matches)
            
        except Exception as e:
            logger.error(f"Erreur scraping Flashscore: {e}")
        
        self._wait()
        return matches
    
    def scrape_flashscore_results(self, league: str, date: datetime = None) -> List[Dict]:
        """Scrape les résultats terminés depuis Flashscore"""
        results = []
        
        try:
            logger.info(f"Scraping des résultats pour {league}")
            
            sample_results = [
                {
                    'home_team': 'Real Madrid',
                    'away_team': 'Barcelona',
                    'home_score': 2,
                    'away_score': 1,
                    'league': league,
                    'match_date': datetime.now() - timedelta(days=1)
                },
                {
                    'home_team': 'Bayern Munich',
                    'away_team': 'Dortmund',
                    'home_score': 3,
                    'away_score': 3,
                    'league': league,
                    'match_date': datetime.now() - timedelta(days=1)
                }
            ]
            
            results.extend(sample_results)
            
        except Exception as e:
            logger.error(f"Erreur scraping résultats: {e}")
        
        self._wait()
        return results
    
    # ========== FOOTYSTATS ==========
    
    def scrape_team_stats(self, team_name: str, league: str) -> Optional[Dict]:
        """Scrape les statistiques d'une équipe"""
        try:
            logger.info(f"Scraping stats pour {team_name}")
            
            # Stats d'exemple
            stats = {
                'matches_played': 20,
                'wins': 12,
                'draws': 5,
                'losses': 3,
                'goals_scored': 35,
                'goals_conceded': 18,
                'points': 41,
                'position': 3,
                'home_matches': 10,
                'home_wins': 7,
                'home_draws': 2,
                'home_losses': 1,
                'home_goals_scored': 20,
                'home_goals_conceded': 8,
                'away_matches': 10,
                'away_wins': 5,
                'away_draws': 3,
                'away_losses': 2,
                'away_goals_scored': 15,
                'away_goals_conceded': 10,
                'recent_form': 'WWDWL'
            }
            
            self._wait()
            return stats
            
        except Exception as e:
            logger.error(f"Erreur scraping stats pour {team_name}: {e}")
            return None
    
    # ========== DONNÉES GÉNÉRIQUES ==========
    
    def get_league_table(self, league: str, season: str = None) -> List[Dict]:
        """Récupère le classement d'une ligue"""
        try:
            logger.info(f"Récupération du classement {league}")
            
            table = [
                {'position': 1, 'team': 'Team A', 'points': 65, 'matches': 25},
                {'position': 2, 'team': 'Team B', 'points': 62, 'matches': 25},
                {'position': 3, 'team': 'Team C', 'points': 58, 'matches': 25},
            ]
            
            self._wait()
            return table
            
        except Exception as e:
            logger.error(f"Erreur récupération classement: {e}")
            return []
    
    def get_upcoming_matches(self, league: str = None, days: int = 7) -> List[Dict]:
        """Récupère les matchs à venir"""
        try:
            logger.info(f"Récupération des matchs à venir ({days} jours)")
            
            matches = []
            
            if league:
                matches.extend(self.scrape_flashscore_matches(league))
            else:
                for league_name in config.SUPPORTED_LEAGUES.keys():
                    matches.extend(self.scrape_flashscore_matches(league_name))
            
            return matches
            
        except Exception as e:
            logger.error(f"Erreur récupération matchs: {e}")
            return []
    
    def get_finished_matches(self, league: str = None, days: int = 7) -> List[Dict]:
        """Récupère les matchs terminés récents"""
        try:
            logger.info(f"Récupération des matchs terminés ({days} derniers jours)")
            
            results = []
            
            if league:
                results.extend(self.scrape_flashscore_results(league))
            else:
                for league_name in config.SUPPORTED_LEAGUES.keys():
                    results.extend(self.scrape_flashscore_results(league_name))
            
            return results
            
        except Exception as e:
            logger.error(f"Erreur récupération résultats: {e}")
            return []
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def calculate_form_score(self, form_string: str) -> float:
        """Calcule un score de forme"""
        if not form_string:
            return 0.0
        
        points = {'W': 3, 'D': 1, 'L': 0}
        total = sum(points.get(char, 0) for char in form_string)
        max_points = len(form_string) * 3
        
        return total / max_points if max_points > 0 else 0.0
    
    def calculate_average_goals(self, goals: int, matches: int) -> float:
        """Calcule la moyenne de buts"""
        return goals / matches if matches > 0 else 0.0
    
    def update_all_data(self, db_manager):
        """Met à jour toutes les données dans la base de données"""
        logger.info("🔄 Mise à jour complète des données...")
        
        try:
            # 1. Mettre à jour les matchs à venir
            upcoming = self.get_upcoming_matches(days=14)
            for match_data in upcoming:
                try:
                    db_manager.create_match(
                        home_team_name=match_data['home_team'],
                        away_team_name=match_data['away_team'],
                        match_date=match_data['match_date'],
                        league=match_data['league']
                    )
                except Exception as e:
                    logger.error(f"Erreur création match: {e}")
            
            # 2. Mettre à jour les résultats récents
            finished = self.get_finished_matches(days=7)
            for result in finished:
                try:
                    match = db_manager.create_match(
                        home_team_name=result['home_team'],
                        away_team_name=result['away_team'],
                        match_date=result['match_date'],
                        league=result['league']
                    )
                    db_manager.update_match_result(
                        match.id,
                        result['home_score'],
                        result['away_score']
                    )
                except Exception as e:
                    logger.error(f"Erreur mise à jour résultat: {e}")
            
            # 3. Mettre à jour les stats des équipes
            for league in config.SUPPORTED_LEAGUES.keys():
                table = self.get_league_table(league)
                for team_data in table:
                    try:
                        stats = self.scrape_team_stats(team_data['team'], league)
                        if stats:
                            db_manager.update_team_stats(
                                team_data['team'],
                                '2024-2025',
                                stats
                            )
                    except Exception as e:
                        logger.error(f"Erreur mise à jour stats: {e}")
            
            logger.info("✅ Mise à jour des données terminée!")
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour globale: {e}")

if __name__ == '__main__':
    collector = FootballDataCollector()
    matches = collector.get_upcoming_matches('Premier League')
    print(f"Matchs à venir: {len(matches)}")
    for match in matches:
        print(f"{match['home_team']} vs {match['away_team']}")