import requests
from typing import Dict, List, Optional, Tuple
import pandas as pd
from datetime import datetime
import math
from statistics import stdev, mean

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

    def get_team_goalies(self, team_code: str, top_n: int = 5) -> List[Dict]:
        data = self.get_team_stats(team_code)
        if not data or 'goalies' not in data:
            return []

        goalies = []
        for goalie in data['goalies']:
            goalies.append({
                'Nom': f"{goalie['firstName']['default']} {goalie['lastName']['default']}",
                'Photo': goalie.get('headshot', ''),
                'MJ': goalie['gamesPlayed'],
                'Départs': goalie.get('gamesStarted', 0),
                'V': goalie.get('wins', 0),
                'D': goalie.get('losses', 0),
                'DP': goalie.get('overtimeLosses', 0),
                'MOY': round(goalie.get('goalsAgainstAverage', 0), 2),
                '% Arrêts': round(goalie.get('savePercentage', 0), 3),
                'Tirs contre': goalie.get('shotsAgainst', 0),
                'Arrêts': goalie.get('saves', 0),
                'Buts contre': goalie.get('goalsAgainst', 0),
                'Blanchissages': goalie.get('shutouts', 0)
            })

        goalies.sort(key=lambda x: x['MJ'], reverse=True)
        return goalies[:top_n]

    def get_standings_with_l10(self) -> List[Dict]:
        data = self.get_standings()
        if not data or 'standings' not in data:
            return []

        teams = []
        for team in data['standings']:
            l10_data = team.get('l10Wins', 0), team.get('l10Losses', 0), team.get('l10OtLosses', 0)
            teams.append({
                'name': team['teamName']['default'],
                'abbrev': team['teamAbbrev']['default'],
                'logo': team.get('teamLogo', ''),
                'points': team['points'],
                'wins': team['wins'],
                'losses': team['losses'],
                'otLosses': team['otLosses'],
                'gamesPlayed': team['gamesPlayed'],
                'goalDiff': team['goalDifferential'],
                'goalsFor': team.get('goalFor', 0),
                'goalsAgainst': team.get('goalAgainst', 0),
                'l10_wins': team.get('l10Wins', 0),
                'l10_losses': team.get('l10Losses', 0),
                'l10_otLosses': team.get('l10OtLosses', 0),
                'streak': f"{team.get('streakCode', '')}{team.get('streakCount', '')}",
                'conference': 'Est' if team.get('conferenceName') == 'Eastern' else 'Ouest',
                'division': team.get('divisionName', 'N/A'),
                'homeWins': team.get('homeWins', 0),
                'homeLosses': team.get('homeLosses', 0),
                'roadWins': team.get('roadWins', 0),
                'roadLosses': team.get('roadLosses', 0)
            })

        return teams

    def get_all_goalies(self, limit: int = 50) -> List[Dict]:
        teams = self.get_all_teams()
        all_goalies = []

        for team in teams:
            team_data = self.get_team_stats(team['abbrev'])
            if team_data and 'goalies' in team_data:
                for goalie in team_data['goalies']:
                    if goalie['gamesPlayed'] > 0:
                        all_goalies.append({
                            'Nom': f"{goalie['firstName']['default']} {goalie['lastName']['default']}",
                            'Équipe': team['abbrev'],
                            'Logo équipe': team['logo'],
                            'Photo': goalie.get('headshot', ''),
                            'MJ': goalie['gamesPlayed'],
                            'Départs': goalie.get('gamesStarted', 0),
                            'V': goalie.get('wins', 0),
                            'D': goalie.get('losses', 0),
                            'DP': goalie.get('overtimeLosses', 0),
                            'MOY': round(goalie.get('goalsAgainstAverage', 0), 2),
                            '% Arrêts': round(goalie.get('savePercentage', 0), 3),
                            'Tirs contre': goalie.get('shotsAgainst', 0),
                            'Arrêts': goalie.get('saves', 0),
                            'Buts contre': goalie.get('goalsAgainst', 0),
                            'Blanchissages': goalie.get('shutouts', 0)
                        })

        all_goalies.sort(key=lambda x: x['% Arrêts'], reverse=True)
        return all_goalies[:limit]

    def get_advanced_team_stats(self, team_abbrev: str) -> Dict:
        """Récupère et calcule les statistiques avancées d'une équipe"""
        data = self.get_team_stats(team_abbrev)
        if not data or 'skaters' not in data:
            return {}

        # Agréger les stats des joueurs
        total_faceoffs = 0
        total_faceoffs_won = 0
        total_pp_goals = 0
        total_sh_goals = 0
        total_shots = 0
        total_goals = 0

        for player in data['skaters']:
            if player.get('gamesPlayed', 0) > 0:
                # Faceoffs (centres uniquement)
                if player['positionCode'] == 'C':
                    faceoff_pct = player.get('faceoffWinPctg', 0)
                    games = player.get('gamesPlayed', 0)
                    # Estimation du nombre de faceoffs basé sur ~25 faceoffs par match pour un centre
                    estimated_faceoffs = games * 25
                    total_faceoffs += estimated_faceoffs
                    total_faceoffs_won += estimated_faceoffs * faceoff_pct

                # Power Play et Shorthanded
                total_pp_goals += player.get('powerPlayGoals', 0)
                total_sh_goals += player.get('shorthandedGoals', 0)

                # Tirs et buts
                total_shots += player.get('shots', 0)
                total_goals += player.get('goals', 0)

        # Calculs des pourcentages
        faceoff_pct = (total_faceoffs_won / total_faceoffs * 100) if total_faceoffs > 0 else 50.0
        shooting_pct = (total_goals / total_shots * 100) if total_shots > 0 else 10.0

        # Pour PP% et PK%, on estime basé sur les buts
        # Moyenne NHL : ~20% PP efficiency, ~80% PK efficiency
        # On ajuste en fonction des buts PP et SH par rapport à la moyenne
        teams_data = self.get_standings_with_l10()
        team = next((t for t in teams_data if t['abbrev'] == team_abbrev), None)

        if not team:
            return {}

        games_played = team['gamesPlayed']

        # Estimation PP% : équipes ont ~4 opportunités PP par match
        # Estimation basée sur buts PP
        estimated_pp_opps = games_played * 4
        pp_pct = (total_pp_goals / estimated_pp_opps * 100) if estimated_pp_opps > 0 else 20.0

        # Estimation PK% : inverse - moins de buts SH concédés = meilleur PK
        # On utilise les buts SH marqués comme proxy de la qualité du PK adverse
        # Un bon PK permet peu de buts, donc plus de SH goals scored = bon PK
        estimated_pk_opps = games_played * 4
        pk_pct = 80.0 + (total_sh_goals / games_played) * 5  # Bonus pour SH goals

        return {
            'faceoff_pct': round(faceoff_pct, 1),
            'pp_pct': round(min(pp_pct, 35.0), 1),  # Cap à 35% (meilleur de la ligue)
            'pk_pct': round(min(pk_pct, 90.0), 1),   # Cap à 90%
            'shooting_pct': round(shooting_pct, 1),
            'shots_per_game': round(total_shots / games_played, 1) if games_played > 0 else 30.0,
            'pp_goals': total_pp_goals,
            'sh_goals': total_sh_goals
        }

    def detect_back_to_back(self, team_abbrev: str, game_date: str) -> Dict:
        """Détecte si une équipe joue en back-to-back et calcule la fatigue"""
        games = self.get_upcoming_games(days=14)  # Regarder 2 semaines

        team_games = []
        for game in games:
            if game['home_abbrev'] == team_abbrev or game['away_abbrev'] == team_abbrev:
                team_games.append({
                    'date': game['date'],
                    'is_home': game['home_abbrev'] == team_abbrev,
                    'state': game['game_state']
                })

        # Trier par date
        team_games.sort(key=lambda x: x['date'])

        # Trouver le match actuel
        current_game_idx = None
        for idx, game in enumerate(team_games):
            if game['date'] == game_date:
                current_game_idx = idx
                break

        if current_game_idx is None or current_game_idx == 0:
            return {
                'is_back_to_back': False,
                'is_second_of_b2b': False,
                'games_in_last_7_days': 0,
                'travel_fatigue': 0
            }

        # Vérifier back-to-back
        from datetime import datetime, timedelta
        current_date = datetime.fromisoformat(game_date.split('T')[0])
        previous_game = team_games[current_game_idx - 1]
        prev_date = datetime.fromisoformat(previous_game['date'].split('T')[0])

        days_diff = (current_date - prev_date).days
        is_back_to_back = days_diff == 1
        is_second_of_b2b = is_back_to_back

        # Compter les matchs dans les 7 derniers jours
        seven_days_ago = current_date - timedelta(days=7)
        games_in_last_7 = sum(1 for g in team_games[:current_game_idx]
                               if datetime.fromisoformat(g['date'].split('T')[0]) >= seven_days_ago)

        # Calculer fatigue voyage (home -> away -> away est plus fatiguant)
        travel_fatigue = 0
        if current_game_idx >= 2:
            last_3_games = team_games[current_game_idx-2:current_game_idx+1]
            # Si alternance home/away ou plusieurs away de suite = fatigue
            away_streak = sum(1 for g in last_3_games if not g['is_home'])
            travel_fatigue = away_streak * 2  # 0, 2, 4, ou 6

        return {
            'is_back_to_back': is_back_to_back,
            'is_second_of_b2b': is_second_of_b2b,
            'games_in_last_7_days': games_in_last_7,
            'travel_fatigue': travel_fatigue
        }

    def calculate_team_strength(self, team_abbrev: str) -> Dict:
        teams_data = self.get_standings_with_l10()
        team = next((t for t in teams_data if t['abbrev'] == team_abbrev), None)

        if not team:
            return {}

        win_rate = team['wins'] / team['gamesPlayed'] if team['gamesPlayed'] > 0 else 0
        l10_win_rate = team['l10_wins'] / 10
        goal_diff_per_game = team['goalDiff'] / team['gamesPlayed'] if team['gamesPlayed'] > 0 else 0
        home_win_rate = team['homeWins'] / (team['homeWins'] + team['homeLosses']) if (team['homeWins'] + team['homeLosses']) > 0 else 0
        road_win_rate = team['roadWins'] / (team['roadWins'] + team['roadLosses']) if (team['roadWins'] + team['roadLosses']) > 0 else 0

        form_weight = 0.6
        season_weight = 0.4
        strength_score = (l10_win_rate * form_weight + win_rate * season_weight) * 100

        return {
            'team': team['name'],
            'abbrev': team_abbrev,
            'strength_score': round(strength_score, 2),
            'win_rate': round(win_rate * 100, 1),
            'l10_win_rate': round(l10_win_rate * 100, 1),
            'goal_diff_per_game': round(goal_diff_per_game, 2),
            'home_win_rate': round(home_win_rate * 100, 1),
            'road_win_rate': round(road_win_rate * 100, 1),
            'form_indicator': 'Excellent' if l10_win_rate >= 0.7 else 'Bon' if l10_win_rate >= 0.5 else 'Moyen' if l10_win_rate >= 0.4 else 'Faible'
        }

    def predict_match_outcome(self, home_team: str, away_team: str, game_date: str = None) -> Dict:
        """Prédiction améliorée avec analyses avancées"""
        home_stats = self.calculate_team_strength(home_team)
        away_stats = self.calculate_team_strength(away_team)

        if not home_stats or not away_stats:
            return {}

        # Récupérer les données des équipes
        teams_data = self.get_standings_with_l10()
        home_team_data = next((t for t in teams_data if t['abbrev'] == home_team), None)
        away_team_data = next((t for t in teams_data if t['abbrev'] == away_team), None)

        if not home_team_data or not away_team_data:
            return {}

        # ===== STATS AVANCÉES =====
        home_advanced = self.get_advanced_team_stats(home_team)
        away_advanced = self.get_advanced_team_stats(away_team)

        # ===== BACK-TO-BACK ET FATIGUE =====
        home_fatigue = {'is_back_to_back': False, 'travel_fatigue': 0, 'games_in_last_7_days': 0}
        away_fatigue = {'is_back_to_back': False, 'travel_fatigue': 0, 'games_in_last_7_days': 0}

        if game_date:
            home_fatigue = self.detect_back_to_back(home_team, game_date)
            away_fatigue = self.detect_back_to_back(away_team, game_date)

        # ===== EXPECTED GOALS AMÉLIORÉ =====
        league_avg = 3.0

        # Buts par match
        home_goals_for_pg = home_team_data['goalsFor'] / home_team_data['gamesPlayed'] if home_team_data['gamesPlayed'] > 0 else league_avg
        home_goals_against_pg = home_team_data['goalsAgainst'] / home_team_data['gamesPlayed'] if home_team_data['gamesPlayed'] > 0 else league_avg
        away_goals_for_pg = away_team_data['goalsFor'] / away_team_data['gamesPlayed'] if away_team_data['gamesPlayed'] > 0 else league_avg
        away_goals_against_pg = away_team_data['goalsAgainst'] / away_team_data['gamesPlayed'] if away_team_data['gamesPlayed'] > 0 else league_avg

        # Calcul xG de base
        home_attack_strength = home_goals_for_pg / league_avg
        away_defense_strength = away_goals_against_pg / league_avg
        expected_goals_home = home_attack_strength * away_defense_strength * league_avg

        away_attack_strength = away_goals_for_pg / league_avg
        home_defense_strength = home_goals_against_pg / league_avg
        expected_goals_away = away_attack_strength * home_defense_strength * league_avg

        # Ajustements avancés
        # 1. Forme récente (15%)
        home_form_factor = home_stats['l10_win_rate'] / 50
        away_form_factor = away_stats['l10_win_rate'] / 50
        expected_goals_home *= (0.85 + home_form_factor * 0.15)
        expected_goals_away *= (0.85 + away_form_factor * 0.15)

        # 2. Shooting % et tirs (10%)
        if home_advanced:
            shooting_factor_home = home_advanced['shooting_pct'] / 10.0  # Normaliser autour de 1.0
            expected_goals_home *= (0.9 + shooting_factor_home * 0.1)

        if away_advanced:
            shooting_factor_away = away_advanced['shooting_pct'] / 10.0
            expected_goals_away *= (0.9 + shooting_factor_away * 0.1)

        # 3. Power Play impact (5% - estimé à 1 PP goal tous les 5 matchs)
        if home_advanced and away_advanced:
            pp_impact_home = (home_advanced['pp_pct'] / 20.0 - 1) * 0.2  # +/- 20% max
            pp_impact_away = (away_advanced['pp_pct'] / 20.0 - 1) * 0.2
            expected_goals_home *= (1 + pp_impact_home * 0.05)
            expected_goals_away *= (1 + pp_impact_away * 0.05)

        # 4. Avantage domicile (+0.3 buts)
        expected_goals_home += 0.3

        # 5. Fatigue et back-to-back (-10% si B2B, -5% par niveau fatigue voyage)
        if home_fatigue['is_back_to_back']:
            expected_goals_home *= 0.90
        if home_fatigue['travel_fatigue'] > 0:
            expected_goals_home *= (1 - home_fatigue['travel_fatigue'] * 0.025)

        if away_fatigue['is_back_to_back']:
            expected_goals_away *= 0.90
        if away_fatigue['travel_fatigue'] > 0:
            expected_goals_away *= (1 - away_fatigue['travel_fatigue'] * 0.025)

        # ===== PROBABILITÉS DE VICTOIRE =====
        home_advantage = 5
        home_adjusted = home_stats['strength_score'] + home_advantage

        # Ajuster selon back-to-back
        if home_fatigue['is_back_to_back']:
            home_adjusted -= 3
        if away_fatigue['is_back_to_back']:
            home_adjusted += 3  # Avantage relatif

        # Ajuster selon faceoffs (petit impact: +/- 2 pts max)
        if home_advanced and away_advanced:
            faceoff_diff = (home_advanced['faceoff_pct'] - away_advanced['faceoff_pct']) / 10
            home_adjusted += faceoff_diff

        away_adjusted = away_stats['strength_score']

        total = home_adjusted + away_adjusted
        home_win_prob = (home_adjusted / total) * 100 if total > 0 else 50
        away_win_prob = (away_adjusted / total) * 100 if total > 0 else 50

        # Probabilité de prolongation
        strength_diff = abs(home_adjusted - away_adjusted)
        ot_prob = 20 if strength_diff < 5 else 15 if strength_diff < 10 else 10

        home_reg_prob = home_win_prob * (1 - ot_prob/100)
        away_reg_prob = away_win_prob * (1 - ot_prob/100)

        # Over/Under
        total_goals = expected_goals_home + expected_goals_away

        if total_goals > 6.5:
            over_5_5_prob = 75
        elif total_goals > 6.0:
            over_5_5_prob = 65
        elif total_goals > 5.5:
            over_5_5_prob = 55
        else:
            over_5_5_prob = 40 - (5.5 - total_goals) * 10

        over_5_5_prob = max(20, min(80, over_5_5_prob))
        under_5_5_prob = 100 - over_5_5_prob

        confidence = abs(home_win_prob - away_win_prob)
        confidence_level = 'Très élevée' if confidence > 25 else 'Élevée' if confidence > 15 else 'Moyenne' if confidence > 8 else 'Faible'

        return {
            'home_team': home_stats['team'],
            'away_team': away_stats['team'],
            'home_win_prob': round(home_win_prob, 1),
            'away_win_prob': round(away_win_prob, 1),
            'home_reg_prob': round(home_reg_prob, 1),
            'away_reg_prob': round(away_reg_prob, 1),
            'ot_prob': round(ot_prob, 1),
            'expected_goals_home': round(expected_goals_home, 1),
            'expected_goals_away': round(expected_goals_away, 1),
            'total_expected_goals': round(total_goals, 1),
            'over_5_5_prob': round(over_5_5_prob, 1),
            'under_5_5_prob': round(under_5_5_prob, 1),
            'confidence': confidence_level,
            'recommendation': home_stats['team'] if home_win_prob > away_win_prob else away_stats['team'],
            # Facteurs avancés pour affichage
            'home_advanced': home_advanced,
            'away_advanced': away_advanced,
            'home_fatigue': home_fatigue,
            'away_fatigue': away_fatigue
        }

    def calculate_value_bet(self, true_prob: float, odds: float) -> Dict:
        decimal_odds = odds
        implied_prob = (1 / decimal_odds) * 100
        edge = true_prob - implied_prob

        has_value = edge > 0

        if has_value and true_prob > 0:
            kelly_fraction = (decimal_odds * (true_prob/100) - 1) / (decimal_odds - 1)
            kelly_pct = max(0, min(kelly_fraction * 100, 25))
        else:
            kelly_pct = 0

        ev = (true_prob/100) * (decimal_odds - 1) - (1 - true_prob/100)
        roi_pct = ev * 100

        return {
            'true_probability': round(true_prob, 1),
            'implied_probability': round(implied_prob, 1),
            'edge': round(edge, 1),
            'has_value': has_value,
            'kelly_percentage': round(kelly_pct, 2),
            'expected_value': round(ev, 3),
            'roi_percentage': round(roi_pct, 1),
            'recommendation': 'MISE' if has_value and edge > 3 else 'PASSE' if not has_value else 'NEUTRE'
        }

    def get_betting_trends(self, team_abbrev: str) -> Dict:
        team_strength = self.calculate_team_strength(team_abbrev)

        if not team_strength:
            return {}

        l10_wr = team_strength['l10_win_rate']

        variance = abs(team_strength['home_win_rate'] - team_strength['road_win_rate'])
        consistency = 'Très consistant' if variance < 10 else 'Consistant' if variance < 20 else 'Variable' if variance < 30 else 'Très variable'

        momentum = 'Ascendant' if l10_wr > team_strength['win_rate'] else 'Descendant' if l10_wr < team_strength['win_rate'] - 5 else 'Stable'

        return {
            'team': team_strength['team'],
            'momentum': momentum,
            'consistency': consistency,
            'variance': round(variance, 1),
            'hot_streak': l10_wr >= 70,
            'cold_streak': l10_wr <= 30,
            'home_advantage': team_strength['home_win_rate'] - team_strength['road_win_rate'],
            'value_rating': round(team_strength['strength_score'] / 10, 1)
        }

    def get_game_result(self, game_id: str) -> Optional[Dict]:
        """Récupère le résultat final d'un match terminé"""
        try:
            data = self._make_request(f"gamecenter/{game_id}/landing")

            if not data:
                return None

            game_state = data.get('gameState')

            # Vérifier que le match est terminé
            if game_state not in ['OFF', 'FINAL']:
                return None

            home_team = data.get('homeTeam', {})
            away_team = data.get('awayTeam', {})

            home_score = home_team.get('score', 0)
            away_score = away_team.get('score', 0)

            # Déterminer le gagnant
            if home_score > away_score:
                winner = home_team.get('abbrev', '')
            elif away_score > home_score:
                winner = away_team.get('abbrev', '')
            else:
                winner = 'Égalité'

            # Vérifier s'il y a eu prolongation
            period = data.get('periodDescriptor', {})
            went_to_ot = period.get('periodType') in ['OT', 'SO']

            return {
                'game_id': str(game_id),
                'home_team': home_team.get('abbrev', ''),
                'away_team': away_team.get('abbrev', ''),
                'home_score': home_score,
                'away_score': away_score,
                'winner': winner,
                'total_goals': home_score + away_score,
                'went_to_ot': went_to_ot,
                'game_state': game_state
            }

        except Exception as e:
            print(f"Erreur lors de la récupération du résultat du match {game_id}: {e}")
            return None

    def update_results_from_schedule(self) -> List[Dict]:
        """Récupère les résultats de tous les matchs terminés récents"""
        games = self.get_upcoming_games(days=7)
        results = []

        for game in games:
            if game['game_state'] in ['OFF', 'FINAL'] and game.get('home_score') is not None:
                result = {
                    'game_id': str(game['game_id']),
                    'home_team': game['home_abbrev'],
                    'away_team': game['away_abbrev'],
                    'home_score': game['home_score'],
                    'away_score': game['away_score'],
                    'winner': game['home_abbrev'] if game['home_score'] > game['away_score'] else game['away_abbrev'],
                    'total_goals': game['home_score'] + game['away_score'],
                    'went_to_ot': game['period'] in ['OT', 'SO']
                }
                results.append(result)

        return results

    @staticmethod
    def _format_time(seconds: float) -> str:
        if not seconds:
            return "0:00"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"

api = NHLApi()
