"""
Configuration constants and utilities
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
XAI_API_KEY = os.getenv('XAI_API_KEY')

# Database Configuration
DB_PATH = os.getenv('DB_PATH', 'affari_bot.db')

# Scraping Configuration
SCRAPING_HOUR = int(os.getenv('SCRAPING_HOUR', 8))
SCRAPING_MINUTE = int(os.getenv('SCRAPING_MINUTE', 0))
SCRAPING_DELAY_MIN = int(os.getenv('SCRAPING_DELAY_MIN', 5))
SCRAPING_DELAY_MAX = int(os.getenv('SCRAPING_DELAY_MAX', 10))

# User Settings Defaults
DEFAULT_RADIUS_KM = int(os.getenv('DEFAULT_RADIUS_KM', 50))
DEFAULT_MAX_PRICE = float(os.getenv('DEFAULT_MAX_PRICE', 500))
MIN_DISCOUNT_PERCENT = float(os.getenv('MIN_DISCOUNT_PERCENT', 10))

# Bot Configuration
BOT_VERSION = "1.0.0"
MAX_ADS_PER_BATCH = 30  # Max ads to evaluate per monitoring cycle
MAX_ALERTS_PER_CYCLE = 100  # Max alerts to send per cycle

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', '/var/log/subitomonitor.log')

# Categories
PREDEFINED_CATEGORIES = [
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

# Grok API
GROK_MODEL = "grok-beta"
GROK_TEMPERATURE = 0.7
GROK_MAX_TOKENS = 300
GROK_TIMEOUT = 30

# Scraping
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
]

PROXY_URL = os.getenv('PROXY_URL', None)

# Validation
def validate_config():
    """Validate critical configuration."""
    errors = []
    
    if not TELEGRAM_BOT_TOKEN:
        errors.append("TELEGRAM_BOT_TOKEN not set in .env")
    
    if not XAI_API_KEY:
        errors.append("XAI_API_KEY not set in .env")
    
    if MIN_DISCOUNT_PERCENT < 0 or MIN_DISCOUNT_PERCENT > 100:
        errors.append("MIN_DISCOUNT_PERCENT must be between 0-100")
    
    if SCRAPING_HOUR < 0 or SCRAPING_HOUR > 23:
        errors.append("SCRAPING_HOUR must be 0-23")
    
    if SCRAPING_MINUTE < 0 or SCRAPING_MINUTE > 59:
        errors.append("SCRAPING_MINUTE must be 0-59")
    
    return errors
