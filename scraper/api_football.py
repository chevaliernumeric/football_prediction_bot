import requests
from datetime import datetime, timedelta
from typing import List, Dict
import os

class FootballAPI:
    def __init__(self):
        self.api_key = os.getenv('FOOTBALL_API_KEY')
        self.base_url = "https://v3.football.api-sports.io"
    
    def get_todays_matches(self, league_id: int = None) -> List[Dict]:
        """Récupère les matchs d'aujourd'hui"""
        headers = {
            'x-rapidapi-host': "v3.football.api-sports.io",
            'x-rapidapi-key': self.api_key
        }
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        url = f"{self.base_url}/fixtures"
        params = {'date': today}
        
        if league_id:
            params['league'] = league_id
        
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            matches = []
            
            for fixture in data.get('response', []):
                matches.append({
                    'home_team': fixture['teams']['home']['name'],
                    'away_team': fixture['teams']['away']['name'],
                    'league': fixture['league']['name'],
                    'match_date': datetime.fromisoformat(fixture['fixture']['date'].replace('Z', '+00:00')),
                    'status': 'upcoming'
                })
            
            return matches
        
        return []

# IDs des ligues populaires
LEAGUE_IDS = {
    'Premier League': 39,
    'La Liga': 140,
    'Serie A': 135,
    'Bundesliga': 78,
    'Ligue 1': 61,
    'Champions League': 2
}