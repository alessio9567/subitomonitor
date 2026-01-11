"""
Debug utilities and testing helpers
"""
import logging
import sqlite3
from src.db import DatabaseManager
from src.config import DB_PATH

logger = logging.getLogger(__name__)

def print_database_stats(db_path: str = DB_PATH):
    """Print database statistics."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n" + "="*60)
        print("DATABASE STATISTICS")
        print("="*60 + "\n")
        
        tables = {
            'users': 'SELECT COUNT(*) FROM users',
            'categories': 'SELECT COUNT(*) FROM categories',
            'ads': 'SELECT COUNT(*) FROM ads',
            'evaluations': 'SELECT COUNT(*) FROM evaluations',
            'alert_log': 'SELECT COUNT(*) FROM alert_log',
            'ignored_ads': 'SELECT COUNT(*) FROM ignored_ads',
            'users_categories': 'SELECT COUNT(*) FROM users_categories'
        }
        
        for table, query in tables.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]
            print(f"{table:20} : {count:6} records")
        
        # Database size
        cursor.execute("SELECT page_count * page_size / 1024 FROM pragma_page_count(), pragma_page_size()")
        size_kb = cursor.fetchone()[0]
        print(f"\nDatabase size        : {size_kb:6} KB")
        
        # Recent ads
        cursor.execute("SELECT COUNT(*) FROM ads WHERE scraped_at > datetime('now', '-1 day')")
        recent = cursor.fetchone()[0]
        print(f"Recent ads (24h)     : {recent:6} records")
        
        # Active deals
        cursor.execute("""
            SELECT COUNT(*) FROM evaluations 
            WHERE is_deal IN ('sì', 'magari') 
            AND discount_percent > 10
        """)
        deals = cursor.fetchone()[0]
        print(f"Active deals         : {deals:6} records")
        
        conn.close()
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")

def test_database_connection(db_path: str = DB_PATH):
    """Test database connection."""
    try:
        db = DatabaseManager(db_path)
        categories = db.get_all_categories()
        
        print("\n✅ Database connection OK")
        print(f"   Categories loaded: {len(categories)}")
        
        return True
    except Exception as e:
        print(f"\n❌ Database connection failed: {e}")
        return False

def test_all_modules():
    """Test all bot modules."""
    print("\n" + "="*60)
    print("MODULE IMPORT TEST")
    print("="*60 + "\n")
    
    modules = [
        ('src.db', 'DatabaseManager'),
        ('src.scraper', 'SubitoScraper'),
        ('src.evaluator', 'GrokEvaluator'),
        ('src.notifier', 'AlertFormatter'),
        ('src.config', 'validate_config'),
    ]
    
    success = True
    for module_name, class_name in modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"✅ {module_name:25} OK")
        except Exception as e:
            print(f"❌ {module_name:25} FAILED: {e}")
            success = False
    
    print("\n" + "="*60 + "\n")
    return success

def validate_environment():
    """Validate environment configuration."""
    from src.config import validate_config
    
    print("\n" + "="*60)
    print("ENVIRONMENT VALIDATION")
    print("="*60 + "\n")
    
    errors = validate_config()
    
    if not errors:
        print("✅ All environment variables configured correctly")
    else:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"   - {error}")
    
    print("\n" + "="*60 + "\n")
    return len(errors) == 0

def run_diagnostics():
    """Run full diagnostics."""
    print("\n🔍 Running Full Diagnostics...\n")
    
    results = {
        'modules': test_all_modules(),
        'environment': validate_environment(),
        'database': test_database_connection(),
    }
    
    print_database_stats()
    
    print("="*60)
    print("DIAGNOSTIC SUMMARY")
    print("="*60)
    print(f"Modules:      {'✅ OK' if results['modules'] else '❌ FAILED'}")
    print(f"Environment:  {'✅ OK' if results['environment'] else '❌ FAILED'}")
    print(f"Database:     {'✅ OK' if results['database'] else '❌ FAILED'}")
    print("="*60 + "\n")
    
    return all(results.values())

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    success = run_diagnostics()
    exit(0 if success else 1)
