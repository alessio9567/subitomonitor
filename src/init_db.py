"""
Database initialization and schema for Subito Monitor Bot
"""
import sqlite3
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def init_db(db_path: str) -> None:
    """Initialize SQLite database with required schema."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_categories_name ON categories(name)')

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            location_lat REAL,
            location_long REAL,
            location_radius_km INTEGER DEFAULT 50,
            max_price REAL,
            keywords TEXT,
            paused INTEGER DEFAULT 0,
            last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_location ON users(location_lat, location_long)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_active ON users(last_active)')

    # Users-Categories junction table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users_categories (
            user_category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE CASCADE,
            UNIQUE(user_id, category_id)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_categories ON users_categories(user_id, category_id)')

    # Ads table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ads (
            ad_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            price REAL,
            description TEXT,
            condition TEXT,
            location TEXT,
            location_lat REAL,
            location_long REAL,
            link TEXT UNIQUE NOT NULL,
            category_id INTEGER,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(category_id)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ads_category ON ads(category_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ads_location ON ads(location_lat, location_long)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ads_scraped ON ads(scraped_at)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ads_price ON ads(price)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ads_link ON ads(link)')

    # Evaluations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS evaluations (
            eval_id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_id TEXT NOT NULL,
            evaluation_text TEXT,
            is_deal TEXT,
            estimated_value REAL,
            discount_percent REAL,
            evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ad_id) REFERENCES ads(ad_id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_evaluations_ad ON evaluations(ad_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_evaluations_is_deal ON evaluations(is_deal)')

    # Alert log table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alert_log (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ad_id TEXT NOT NULL,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'sent',
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (ad_id) REFERENCES ads(ad_id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_alert_log_user ON alert_log(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_alert_log_ad ON alert_log(ad_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_alert_log_sent ON alert_log(sent_at)')

    # Ignored ads table (per tracciare annunci ignorati)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ignored_ads (
            ignore_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ad_id TEXT NOT NULL,
            reason TEXT,
            ignored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (ad_id) REFERENCES ads(ad_id) ON DELETE CASCADE,
            UNIQUE(user_id, ad_id)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ignored_ads_user ON ignored_ads(user_id)')

    # Insert default categories
    default_categories = [
        'Monete d\'argento',
        'Carte Pokémon',
        'Console vintage',
        'Action figure',
        'Fumetti',
        'Giocattoli rari',
        'Libri da collezione',
        'Orologi vintage',
        'Vinili',
        'Francobolli',
        'Modellini',
        'Fotografie d\'epoca',
        'Militaria',
        'Gioielli vintage'
    ]

    for category in default_categories:
        try:
            cursor.execute('INSERT INTO categories (name) VALUES (?)', (category,))
        except sqlite3.IntegrityError:
            pass  # Already exists

    conn.commit()
    conn.close()
    logger.info(f"Database initialized at {db_path}")

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    init_db('affari_bot.db')
