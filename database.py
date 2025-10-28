import sqlite3
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional

class PredictionTracker:
    def __init__(self, db_path: str = "predisport.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialise la base de données avec les tables nécessaires"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Table des prédictions
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT UNIQUE NOT NULL,
            date TEXT NOT NULL,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            predicted_winner TEXT NOT NULL,
            home_win_prob REAL NOT NULL,
            away_win_prob REAL NOT NULL,
            predicted_over_under TEXT NOT NULL,
            over_prob REAL NOT NULL,
            under_prob REAL NOT NULL,
            expected_score_home REAL NOT NULL,
            expected_score_away REAL NOT NULL,
            confidence TEXT NOT NULL,
            ot_prob REAL,
            created_at TEXT NOT NULL
        )
        """)

        # Table des résultats
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT UNIQUE NOT NULL,
            actual_winner TEXT NOT NULL,
            actual_score_home INTEGER NOT NULL,
            actual_score_away INTEGER NOT NULL,
            actual_total_goals INTEGER NOT NULL,
            went_to_ot INTEGER DEFAULT 0,
            prediction_winner_correct INTEGER,
            prediction_ou_correct INTEGER,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (game_id) REFERENCES predictions(game_id)
        )
        """)

        conn.commit()
        conn.close()

    def save_prediction(self, game_id: str, date: str, home_team: str, away_team: str,
                       prediction: Dict) -> bool:
        """Sauvegarde une prédiction dans la base de données"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            over_under = "Over 5.5" if prediction['over_5_5_prob'] > prediction['under_5_5_prob'] else "Under 5.5"

            cursor.execute("""
            INSERT OR REPLACE INTO predictions
            (game_id, date, home_team, away_team, predicted_winner, home_win_prob,
             away_win_prob, predicted_over_under, over_prob, under_prob,
             expected_score_home, expected_score_away, confidence, ot_prob, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                game_id,
                date,
                home_team,
                away_team,
                prediction['recommendation'],
                prediction['home_win_prob'],
                prediction['away_win_prob'],
                over_under,
                prediction['over_5_5_prob'],
                prediction['under_5_5_prob'],
                prediction['expected_goals_home'],
                prediction['expected_goals_away'],
                prediction['confidence'],
                prediction.get('ot_prob', 0),
                datetime.now().isoformat()
            ))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de la prédiction : {e}")
            return False

    def save_result(self, game_id: str, winner: str, score_home: int, score_away: int,
                   went_to_ot: bool = False) -> bool:
        """Sauvegarde le résultat d'un match et calcule la précision de la prédiction"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Récupérer la prédiction
            cursor.execute("""
            SELECT predicted_winner, predicted_over_under
            FROM predictions WHERE game_id = ?
            """, (game_id,))

            prediction = cursor.fetchone()
            if not prediction:
                conn.close()
                return False

            predicted_winner, predicted_ou = prediction
            total_goals = score_home + score_away
            actual_ou = "Over 5.5" if total_goals > 5.5 else "Under 5.5"

            winner_correct = 1 if predicted_winner == winner else 0
            ou_correct = 1 if predicted_ou == actual_ou else 0

            cursor.execute("""
            INSERT OR REPLACE INTO results
            (game_id, actual_winner, actual_score_home, actual_score_away,
             actual_total_goals, went_to_ot, prediction_winner_correct,
             prediction_ou_correct, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                game_id,
                winner,
                score_home,
                score_away,
                total_goals,
                1 if went_to_ot else 0,
                winner_correct,
                ou_correct,
                datetime.now().isoformat()
            ))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde du résultat : {e}")
            return False

    def get_all_predictions(self) -> pd.DataFrame:
        """Récupère toutes les prédictions avec leurs résultats"""
        conn = sqlite3.connect(self.db_path)

        query = """
        SELECT
            p.*,
            r.actual_winner,
            r.actual_score_home,
            r.actual_score_away,
            r.actual_total_goals,
            r.went_to_ot,
            r.prediction_winner_correct,
            r.prediction_ou_correct
        FROM predictions p
        LEFT JOIN results r ON p.game_id = r.game_id
        ORDER BY p.date DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def get_performance_stats(self) -> Dict:
        """Calcule les statistiques de performance globales"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Nombre total de prédictions
        cursor.execute("SELECT COUNT(*) FROM predictions")
        total_predictions = cursor.fetchone()[0]

        # Nombre de résultats disponibles
        cursor.execute("SELECT COUNT(*) FROM results")
        total_results = cursor.fetchone()[0]

        # Taux de réussite vainqueur
        cursor.execute("""
        SELECT
            SUM(prediction_winner_correct) as correct,
            COUNT(*) as total
        FROM results
        WHERE prediction_winner_correct IS NOT NULL
        """)
        winner_stats = cursor.fetchone()
        winner_accuracy = (winner_stats[0] / winner_stats[1] * 100) if winner_stats[1] > 0 else 0

        # Taux de réussite Over/Under
        cursor.execute("""
        SELECT
            SUM(prediction_ou_correct) as correct,
            COUNT(*) as total
        FROM results
        WHERE prediction_ou_correct IS NOT NULL
        """)
        ou_stats = cursor.fetchone()
        ou_accuracy = (ou_stats[0] / ou_stats[1] * 100) if ou_stats[1] > 0 else 0

        # Taux de réussite par niveau de confiance
        cursor.execute("""
        SELECT
            p.confidence,
            SUM(r.prediction_winner_correct) as correct,
            COUNT(*) as total
        FROM predictions p
        JOIN results r ON p.game_id = r.game_id
        WHERE r.prediction_winner_correct IS NOT NULL
        GROUP BY p.confidence
        """)
        confidence_stats = cursor.fetchall()

        conn.close()

        return {
            'total_predictions': total_predictions,
            'total_results': total_results,
            'pending_results': total_predictions - total_results,
            'winner_accuracy': round(winner_accuracy, 2),
            'winner_correct': winner_stats[0] if winner_stats[1] > 0 else 0,
            'winner_total': winner_stats[1],
            'ou_accuracy': round(ou_accuracy, 2),
            'ou_correct': ou_stats[0] if ou_stats[1] > 0 else 0,
            'ou_total': ou_stats[1],
            'confidence_breakdown': [
                {
                    'confidence': stat[0],
                    'accuracy': round(stat[1] / stat[2] * 100, 2),
                    'correct': stat[1],
                    'total': stat[2]
                }
                for stat in confidence_stats
            ]
        }

    def get_pending_predictions(self) -> List[Dict]:
        """Récupère les prédictions sans résultat"""
        conn = sqlite3.connect(self.db_path)

        query = """
        SELECT p.*
        FROM predictions p
        LEFT JOIN results r ON p.game_id = r.game_id
        WHERE r.game_id IS NULL
        ORDER BY p.date DESC
        """

        cursor = conn.cursor()
        cursor.execute(query)

        columns = [description[0] for description in cursor.description]
        pending = [dict(zip(columns, row)) for row in cursor.fetchall()]

        conn.close()
        return pending

    def prediction_exists(self, game_id: str) -> bool:
        """Vérifie si une prédiction existe déjà pour ce match"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE game_id = ?", (game_id,))
        count = cursor.fetchone()[0]

        conn.close()
        return count > 0
