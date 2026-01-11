"""
Example usage and testing script for Subito Monitor Bot components
"""
import asyncio
import logging
from src.db import DatabaseManager
from src.scraper import SubitoScraper
from src.evaluator import GrokEvaluator
from src.notifier import AlertFormatter
from src.init_db import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def example_usage():
    """Demonstrate bot components functionality."""
    
    print("\n" + "="*60)
    print("Subito Monitor Bot - Component Demo")
    print("="*60 + "\n")
    
    # 1. Initialize Database
    print("1️⃣  Initializing Database...")
    db_path = 'test_demo.db'
    init_db(db_path)
    db = DatabaseManager(db_path)
    print("✅ Database ready\n")
    
    # 2. Add test user
    print("2️⃣  Adding test user...")
    test_user_id = 123456789
    db.add_user(test_user_id, "demo_user")
    db.set_user_location(test_user_id, 45.4642, 9.1900, 50)  # Milano
    db.set_user_max_price(test_user_id, 300)
    print(f"✅ User {test_user_id} created\n")
    
    # 3. Set user categories
    print("3️⃣  Setting user categories...")
    db.add_user_category(test_user_id, 1)  # Monete d'argento
    db.add_user_category(test_user_id, 2)  # Carte Pokémon
    categories = db.get_user_categories(test_user_id)
    print(f"✅ Categories: {categories}\n")
    
    # 4. Test notification formatting
    print("4️⃣  Testing notification formatting...")
    setup_msg = AlertFormatter.format_setup_start()
    print("Setup message preview:")
    print(setup_msg[:200] + "...\n")
    
    help_msg = AlertFormatter.format_help()
    print("Help message preview:")
    print(help_msg[:200] + "...\n")
    
    # 5. Add test ad
    print("5️⃣  Adding test ad...")
    test_ad_id = "demo_ad_001"
    db.add_or_update_ad(
        ad_id=test_ad_id,
        title="Moneta d'Argento 1960 - Rare",
        price=45.50,
        description="Moneta d'argento rara in ottime condizioni",
        condition="Ottima",
        location="Milano, Lombardia",
        lat=45.4642,
        lon=9.1900,
        link="https://subito.it/test-ad",
        category_id=1
    )
    print(f"✅ Ad {test_ad_id} added\n")
    
    # 6. Add evaluation
    print("6️⃣  Adding evaluation...")
    db.add_evaluation(
        ad_id=test_ad_id,
        evaluation_text="Potenziale affare - moneta autentica, prezzo sotto mercato di ~30%",
        is_deal="sì",
        estimated_value=65.0,
        discount_percent=30
    )
    eval_data = db.get_evaluation(test_ad_id)
    print(f"✅ Evaluation: {eval_data['is_deal']}, Discount: {eval_data['discount_percent']}%\n")
    
    # 7. Format deal alert
    print("7️⃣  Formatting deal alert...")
    ad = db.get_ad(test_ad_id)
    alert_msg = AlertFormatter.format_deal_alert(ad, eval_data)
    print("Alert message preview:")
    print(alert_msg + "\n")
    
    # 8. Test deal query
    print("8️⃣  Querying active deals...")
    deals = db.get_deal_ads(min_discount=10)
    print(f"✅ Found {len(deals)} deals\n")
    
    deals_list = AlertFormatter.format_deals_list(deals)
    print("Deals list preview:")
    print(deals_list[:300] + "...\n")
    
    # 9. Test scraper
    print("9️⃣  Testing Subito Scraper...")
    scraper = SubitoScraper()
    
    # Just verify it initializes (won't scrape to avoid rate limits)
    print(f"✅ Scraper initialized")
    print(f"   - Base URL: {scraper.base_url}")
    print(f"   - User Agent: {scraper.user_agent[:60]}...\n")
    
    # 10. Test ignored ads
    print("🔟 Testing ignored ads functionality...")
    db.add_ignored_ad(test_user_id, test_ad_id, "Not interested")
    is_ignored = db.is_ad_ignored(test_user_id, test_ad_id)
    print(f"✅ Ad ignored: {is_ignored}\n")
    
    # 11. Show user preferences
    print("1️⃣1️⃣  User preferences:")
    prefs = db.get_user_preferences(test_user_id)
    pref_msg = AlertFormatter.format_preferences(prefs, categories)
    print(pref_msg + "\n")
    
    # Cleanup
    import os
    os.remove(db_path)
    print("="*60)
    print("✅ Demo completed - test database removed")
    print("="*60 + "\n")

if __name__ == '__main__':
    asyncio.run(example_usage())
