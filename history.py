"""
Prediction history manager to store and retrieve user crop predictions.
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime


class HistoryManager:
    """Manage prediction history for each user."""
    
    def __init__(self, db_path: str = "data/predictions.db"):
        """Initialize the history manager."""
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Create predictions table if it doesn't exist."""
        Path("data").mkdir(exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                predicted_crop TEXT NOT NULL,
                n INTEGER,
                p INTEGER,
                k INTEGER,
                temperature REAL,
                humidity REAL,
                ph REAL,
                rainfall REAL,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS crop_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                crop_name TEXT NOT NULL,
                prediction_count INTEGER DEFAULT 1,
                last_predicted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, crop_name),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        conn.close()
    
    def save_prediction(self, user_id: int, predicted_crop: str, params: dict, confidence: float = None) -> bool:
        """
        Save a prediction to history.
        
        Args:
            user_id: User ID
            predicted_crop: Name of predicted crop
            params: Dictionary with keys {N, P, K, temperature, humidity, ph, rainfall}
            confidence: Prediction confidence (optional)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Insert prediction
            cursor.execute("""
                INSERT INTO predictions 
                (user_id, predicted_crop, n, p, k, temperature, humidity, ph, rainfall, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                predicted_crop,
                params.get("N"),
                params.get("P"),
                params.get("K"),
                params.get("temperature"),
                params.get("humidity"),
                params.get("ph"),
                params.get("rainfall"),
                confidence
            ))
            
            # Update crop stats
            cursor.execute("""
                INSERT INTO crop_stats (user_id, crop_name, prediction_count, last_predicted)
                VALUES (?, ?, 1, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id, crop_name) 
                DO UPDATE SET 
                    prediction_count = prediction_count + 1,
                    last_predicted = CURRENT_TIMESTAMP
            """, (user_id, predicted_crop))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving prediction: {e}")
            return False
    
    def get_user_history(self, user_id: int, limit: int = 100, order: str = "DESC") -> list[dict]:
        """
        Get prediction history for a user.
        
        Args:
            user_id: User ID
            limit: Maximum number of records to retrieve
            order: Sort order ("DESC" for newest first, "ASC" for oldest first)
        
        Returns:
            List of prediction dictionaries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            
            cursor.execute(f"""
                SELECT id, predicted_crop, n, p, k, temperature, humidity, ph, rainfall, confidence, created_at
                FROM predictions
                WHERE user_id = ?
                ORDER BY created_at {order}
                LIMIT ?
            """, (user_id, limit))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error retrieving history: {e}")
            return []
    
    def get_crop_statistics(self, user_id: int) -> dict:
        """
        Get crop prediction statistics for a user.
        
        Returns:
            Dictionary with crop names as keys and prediction counts as values
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT crop_name, prediction_count, last_predicted
                FROM crop_stats
                WHERE user_id = ?
                ORDER BY prediction_count DESC
            """, (user_id,))
            
            stats = {}
            for row in cursor.fetchall():
                stats[row[0]] = {
                    "count": row[1],
                    "last_predicted": row[2]
                }
            
            conn.close()
            return stats
        except Exception as e:
            print(f"Error retrieving crop stats: {e}")
            return {}
    
    def delete_prediction(self, prediction_id: int, user_id: int) -> bool:
        """Delete a specific prediction (with authorization check)."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Verify ownership before deleting
            cursor.execute("SELECT user_id FROM predictions WHERE id = ?", (prediction_id,))
            result = cursor.fetchone()
            
            if result and result[0] == user_id:
                cursor.execute("DELETE FROM predictions WHERE id = ?", (prediction_id,))
                conn.commit()
                conn.close()
                return True
            else:
                conn.close()
                return False
        except Exception as e:
            print(f"Error deleting prediction: {e}")
            return False
    
    def clear_user_history(self, user_id: int) -> bool:
        """Clear all predictions for a user."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM predictions WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM crop_stats WHERE user_id = ?", (user_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error clearing history: {e}")
            return False
    
    def export_history_to_csv(self, user_id: int) -> str | None:
        """
        Export prediction history to CSV format string.
        
        Returns:
            CSV formatted string or None on error
        """
        try:
            import pandas as pd
            history = self.get_user_history(user_id, limit=10000)
            
            if not history:
                return None
            
            df = pd.DataFrame(history)
            return df.to_csv(index=False)
        except Exception as e:
            print(f"Error exporting history: {e}")
            return None
