"""
Database operations module for Subito Monitor Bot
"""
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # ============ USER OPERATIONS ============

    def add_user(self, user_id: int, username: str) -> bool:
        """Add new user to database."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO users (user_id, username)
                VALUES (?, ?)
            ''', (user_id, username))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding user {user_id}: {e}")
            return False

    def user_exists(self, user_id: int) -> bool:
        """Check if user exists."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM users WHERE user_id = ?', (user_id,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def set_user_location(self, user_id: int, lat: float, lon: float, radius_km: int = 50) -> bool:
        """Set user location (latitude, longitude) and radius."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users
                SET location_lat = ?, location_long = ?, location_radius_km = ?, last_active = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (lat, lon, radius_km, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error setting location for user {user_id}: {e}")
            return False

    def set_user_max_price(self, user_id: int, max_price: float) -> bool:
        """Set user max price filter."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users
                SET max_price = ?, last_active = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (max_price, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error setting max price for user {user_id}: {e}")
            return False

    def set_user_keywords(self, user_id: int, keywords: str) -> bool:
        """Set user keywords filter (comma-separated)."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users
                SET keywords = ?, last_active = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (keywords, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error setting keywords for user {user_id}: {e}")
            return False

    def get_user_preferences(self, user_id: int) -> Optional[Dict]:
        """Get all user preferences."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            user = cursor.fetchone()
            conn.close()
            if user:
                return dict(user)
            return None
        except Exception as e:
            logger.error(f"Error getting preferences for user {user_id}: {e}")
            return None

    def set_user_paused(self, user_id: int, paused: bool) -> bool:
        """Pause or resume alerts for user."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users
                SET paused = ?, last_active = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (1 if paused else 0, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error setting pause status for user {user_id}: {e}")
            return False

    # ============ CATEGORY OPERATIONS ============

    def get_all_categories(self) -> List[Dict]:
        """Get all categories."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM categories ORDER BY name')
            categories = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return categories
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []

    def get_category_id(self, category_name: str) -> Optional[int]:
        """Get category ID by name."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT category_id FROM categories WHERE name = ?', (category_name,))
            result = cursor.fetchone()
            conn.close()
            return result['category_id'] if result else None
        except Exception as e:
            logger.error(f"Error getting category ID for {category_name}: {e}")
            return None

    def add_user_category(self, user_id: int, category_id: int) -> bool:
        """Add category to user preferences."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO users_categories (user_id, category_id)
                VALUES (?, ?)
            ''', (user_id, category_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding category {category_id} to user {user_id}: {e}")
            return False

    def remove_user_category(self, user_id: int, category_id: int) -> bool:
        """Remove category from user preferences."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM users_categories
                WHERE user_id = ? AND category_id = ?
            ''', (user_id, category_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error removing category {category_id} from user {user_id}: {e}")
            return False

    def get_user_categories(self, user_id: int) -> List[str]:
        """Get list of categories for user."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT c.name FROM categories c
                JOIN users_categories uc ON c.category_id = uc.category_id
                WHERE uc.user_id = ?
                ORDER BY c.name
            ''', (user_id,))
            categories = [row['name'] for row in cursor.fetchall()]
            conn.close()
            return categories
        except Exception as e:
            logger.error(f"Error getting categories for user {user_id}: {e}")
            return []

    # ============ AD OPERATIONS ============

    def add_or_update_ad(self, ad_id: str, title: str, price: float, description: str,
                        condition: str, location: str, lat: float, lon: float,
                        link: str, category_id: int) -> bool:
        """Add or update ad in database."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO ads (ad_id, title, price, description, condition, location,
                               location_lat, location_long, link, category_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(ad_id) DO UPDATE SET
                    title=excluded.title, price=excluded.price, description=excluded.description,
                    condition=excluded.condition, location=excluded.location,
                    location_lat=excluded.location_lat, location_long=excluded.location_long
            ''', (ad_id, title, price, description, condition, location, lat, lon, link, category_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding/updating ad {ad_id}: {e}")
            return False

    def get_ad(self, ad_id: str) -> Optional[Dict]:
        """Get ad details."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM ads WHERE ad_id = ?', (ad_id,))
            ad = cursor.fetchone()
            conn.close()
            return dict(ad) if ad else None
        except Exception as e:
            logger.error(f"Error getting ad {ad_id}: {e}")
            return None

    def get_recent_ads(self, limit: int = 100, hours: int = 24) -> List[Dict]:
        """Get recent ads from last N hours."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM ads
                WHERE scraped_at > datetime('now', '-' || ? || ' hours')
                ORDER BY scraped_at DESC
                LIMIT ?
            ''', (hours, limit))
            ads = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return ads
        except Exception as e:
            logger.error(f"Error getting recent ads: {e}")
            return []

    def ad_exists(self, link: str) -> bool:
        """Check if ad link already exists."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT 1 FROM ads WHERE link = ?', (link,))
            exists = cursor.fetchone() is not None
            conn.close()
            return exists
        except Exception as e:
            logger.error(f"Error checking ad existence: {e}")
            return False

    # ============ EVALUATION OPERATIONS ============

    def add_evaluation(self, ad_id: str, evaluation_text: str, is_deal: str,
                      estimated_value: float, discount_percent: float) -> bool:
        """Add evaluation for an ad."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO evaluations (ad_id, evaluation_text, is_deal, estimated_value, discount_percent)
                VALUES (?, ?, ?, ?, ?)
            ''', (ad_id, evaluation_text, is_deal, estimated_value, discount_percent))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding evaluation for ad {ad_id}: {e}")
            return False

    def get_evaluation(self, ad_id: str) -> Optional[Dict]:
        """Get evaluation for an ad."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM evaluations WHERE ad_id = ?
                ORDER BY evaluated_at DESC LIMIT 1
            ''', (ad_id,))
            evaluation = cursor.fetchone()
            conn.close()
            return dict(evaluation) if evaluation else None
        except Exception as e:
            logger.error(f"Error getting evaluation for ad {ad_id}: {e}")
            return None

    def get_deal_ads(self, min_discount: float = 10) -> List[Dict]:
        """Get ads evaluated as deals with sufficient discount."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT a.*, e.is_deal, e.discount_percent, e.evaluation_text
                FROM ads a
                JOIN evaluations e ON a.ad_id = e.ad_id
                WHERE e.is_deal IN ('sì', 'magari')
                AND e.discount_percent > ?
                ORDER BY e.discount_percent DESC
                LIMIT 20
            ''', (min_discount,))
            deals = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return deals
        except Exception as e:
            logger.error(f"Error getting deal ads: {e}")
            return []

    # ============ ALERT LOG OPERATIONS ============

    def log_alert(self, user_id: int, ad_id: str, status: str = 'sent') -> bool:
        """Log alert sent to user."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO alert_log (user_id, ad_id, status)
                VALUES (?, ?, ?)
            ''', (user_id, ad_id, status))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error logging alert: {e}")
            return False

    def user_already_notified(self, user_id: int, ad_id: str) -> bool:
        """Check if user was already notified about this ad."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 1 FROM alert_log
                WHERE user_id = ? AND ad_id = ?
            ''', (user_id, ad_id))
            exists = cursor.fetchone() is not None
            conn.close()
            return exists
        except Exception as e:
            logger.error(f"Error checking notification status: {e}")
            return False

    # ============ IGNORED ADS OPERATIONS ============

    def add_ignored_ad(self, user_id: int, ad_id: str, reason: str = '') -> bool:
        """Add ad to user's ignore list."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO ignored_ads (user_id, ad_id, reason)
                VALUES (?, ?, ?)
            ''', (user_id, ad_id, reason))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error ignoring ad: {e}")
            return False

    def is_ad_ignored(self, user_id: int, ad_id: str) -> bool:
        """Check if ad is in user's ignore list."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 1 FROM ignored_ads
                WHERE user_id = ? AND ad_id = ?
            ''', (user_id, ad_id))
            exists = cursor.fetchone() is not None
            conn.close()
            return exists
        except Exception as e:
            logger.error(f"Error checking ignore status: {e}")
            return False

    # ============ UTILITY OPERATIONS ============

    def get_active_users(self) -> List[int]:
        """Get list of active, non-paused users."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT user_id FROM users WHERE paused = 0')
            users = [row['user_id'] for row in cursor.fetchall()]
            conn.close()
            return users
        except Exception as e:
            logger.error(f"Error getting active users: {e}")
            return []

    def get_users_by_category(self, category_id: int) -> List[int]:
        """Get list of users interested in a specific category."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT u.user_id FROM users u
                JOIN users_categories uc ON u.user_id = uc.user_id
                WHERE uc.category_id = ? AND u.paused = 0
            ''', (category_id,))
            users = [row['user_id'] for row in cursor.fetchall()]
            conn.close()
            return users
        except Exception as e:
            logger.error(f"Error getting users by category: {e}")
            return []
