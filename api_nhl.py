import requests
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime

class NHLApi:
    BASE_URL = "https://api-web.nhle.com/v1"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PrediSport-NHL-App/1.0'
        })

    def _make_request(self, endpoint: str) -> Optional[Dict]:
        try:
            url = f"{self.BASE_URL}/{endpoint}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erreur API: {e}")
            return None

    def get_standings(self) -> Optional[Dict]:
        return self._make_request("standings/now")

    def get_schedule(self) -> Optional[Dict]:
        return self._make_request("schedule/now")

    def get_team_stats(self, team_code: str) -> Optional[Dict]:
        return self._make_request(f"club-stats/{team_code}/now")

    def get_standings_dataframe(self) -> pd.DataFrame:
        data = self.get_standings()
        if not data or 'standings' not in data:
            return pd.DataFrame()

        standings_list = []
        for team in data['standings']:
            standings_list.append({
                'Équipe': team['teamName']['default'],
                'Abrév': team['teamAbbrev']['default'],
                'Conférence': 'Est' if team.get('conferenceName') == 'Eastern' else 'Ouest',
                'Division': team.get('divisionName', 'N/A'),
                'MJ': team['gamesPlayed'],
                'V': team['wins'],
                'D': team['losses'],
                'DP': team['otLosses'],
                'PTS': team['points'],
                '% Victoires': round(team['pointPctg'] * 100, 1),
                'Diff buts': team['goalDifferential'],
                'BP': team['goalFor'],
                'BC': team['goalAgainst'],
                'Logo': team.get('teamLogo', ''),
                'Série': f"{team.get('streakCode', '')}{team.get('streakCount', '')}"
            })

        df = pd.DataFrame(standings_list)
        # Trier par points décroissants
        df = df.sort_values('PTS', ascending=False).reset_index(drop=True)
        return df

    def get_upcoming_games(self, days: int = 7) -> List[Dict]:
        data = self.get_schedule()
        if not data or 'gameWeek' not in data:
            return []

        games = []
        for day in data['gameWeek'][:days]:
            for game in day.get('games', []):
                game_info = {
                    'date': day['date'],
                    'day': day['dayAbbrev'],
                    'home_team': game['homeTeam']['commonName']['default'],
                    'home_abbrev': game['homeTeam']['abbrev'],
                    'home_logo': game['homeTeam'].get('logo', ''),
                    'home_score': game['homeTeam'].get('score'),
                    'away_team': game['awayTeam']['commonName']['default'],
                    'away_abbrev': game['awayTeam']['abbrev'],
                    'away_logo': game['awayTeam'].get('logo', ''),
                    'away_score': game['awayTeam'].get('score'),
                    'venue': game['venue']['default'],
                    'start_time': game.get('startTimeUTC', ''),
                    'game_state': game.get('gameState', ''),
                    'game_id': game.get('id'),
                    'gamecenter_link': game.get('gameCenterLink', ''),
                    'recap_video': game.get('threeMinRecap', ''),
                    'condensed_game': game.get('condensedGame', ''),
                    'period': game.get('periodDescriptor', {}).get('periodType', ''),
                }
                games.append(game_info)

        return games

    def get_team_top_players(self, team_code: str, top_n: int = 7) -> List[Dict]:
        data = self.get_team_stats(team_code)
        if not data or 'skaters' not in data:
            return []

        players = []
        for player in data['skaters']:
            players.append({
                'Nom': f"{player['firstName']['default']} {player['lastName']['default']}",
                'Photo': player.get('headshot', ''),
                'Position': player['positionCode'],
                'MJ': player['gamesPlayed'],
                'Buts': player['goals'],
                'Passes': player['assists'],
                'Points': player['points'],
                '+/-': player['plusMinus'],
                'Temps/Match': self._format_time(player.get('avgTimeOnIcePerGame', 0)),
                'Tirs': player.get('shots', 0),
                '% Tir': round(player.get('shootingPctg', 0) * 100, 1) if player.get('shootingPctg') else 0
            })

        # Trier par points décroissants et prendre les top_n
        players.sort(key=lambda x: x['Points'], reverse=True)
        return players[:top_n]

    def get_all_teams(self) -> List[Dict]:
        data = self.get_standings()
        if not data or 'standings' not in data:
            return []

        teams = []
        for team in data['standings']:
            teams.append({
                'name': team['teamName']['default'],
                'abbrev': team['teamAbbrev']['default'],
                'logo': team.get('teamLogo', ''),
                'conference': 'Est' if team.get('conferenceName') == 'Eastern' else 'Ouest',
                'division': team.get('divisionName', 'N/A')
            })

        # Trier par nom
        teams.sort(key=lambda x: x['name'])
        return teams

    def get_league_top_scorers(self, limit: int = 50) -> List[Dict]:
        teams = self.get_all_teams()
        all_players = []

        for team in teams:
            team_data = self.get_team_stats(team['abbrev'])
            if team_data and 'skaters' in team_data:
                for player in team_data['skaters']:
                    all_players.append({
                        'Nom': f"{player['firstName']['default']} {player['lastName']['default']}",
                        'Équipe': team['abbrev'],
                        'Logo équipe': team['logo'],
                        'Photo': player.get('headshot', ''),
                        'Position': player['positionCode'],
                        'MJ': player['gamesPlayed'],
                        'Buts': player['goals'],
                        'Passes': player['assists'],
                        'Points': player['points'],
                        '+/-': player['plusMinus'],
                        'Tirs': player.get('shots', 0),
                        '% Tir': round(player.get('shootingPctg', 0) * 100, 1) if player.get('shootingPctg') else 0
                    })

        all_players.sort(key=lambda x: x['Points'], reverse=True)
        return all_players[:limit]

    @staticmethod
    def _format_time(seconds: float) -> str:
        if not seconds:
            return "0:00"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"

api = NHLApi()
