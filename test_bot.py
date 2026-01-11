"""
Test suite per Subito Monitor Bot
"""
import unittest
import tempfile
import os
from datetime import datetime

from src.db import DatabaseManager
from src.scraper import SubitoScraper
from src.evaluator import GrokEvaluator
from src.notifier import AlertFormatter
from src.init_db import init_db


class TestDatabase(unittest.TestCase):
    """Test database operations."""

    def setUp(self):
        """Create temporary database for testing."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        init_db(self.db_path)
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        """Clean up temporary database."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_add_user(self):
        """Test adding user to database."""
        user_id = 12345
        username = "testuser"
        
        result = self.db.add_user(user_id, username)
        self.assertTrue(result)
        self.assertTrue(self.db.user_exists(user_id))

    def test_user_location(self):
        """Test setting user location."""
        user_id = 12345
        self.db.add_user(user_id, "testuser")
        
        result = self.db.set_user_location(user_id, 45.4642, 9.1900, 50)
        self.assertTrue(result)
        
        prefs = self.db.get_user_preferences(user_id)
        self.assertEqual(prefs['location_lat'], 45.4642)
        self.assertEqual(prefs['location_long'], 9.1900)

    def test_categories(self):
        """Test category operations."""
        categories = self.db.get_all_categories()
        self.assertGreater(len(categories), 0)
        
        # Test getting category ID
        cat_id = self.db.get_category_id("Monete d'argento")
        self.assertIsNotNone(cat_id)

    def test_user_categories(self):
        """Test user category preferences."""
        user_id = 12345
        self.db.add_user(user_id, "testuser")
        
        cat_id = self.db.get_category_id("Monete d'argento")
        result = self.db.add_user_category(user_id, cat_id)
        self.assertTrue(result)
        
        categories = self.db.get_user_categories(user_id)
        self.assertIn("Monete d'argento", categories)

    def test_ad_operations(self):
        """Test ad add/update operations."""
        ad_id = "test_ad_001"
        result = self.db.add_or_update_ad(
            ad_id=ad_id,
            title="Test Coin",
            price=50.0,
            description="A test coin",
            condition="Excellent",
            location="Milano",
            lat=45.4642,
            lon=9.1900,
            link="https://subito.it/test",
            category_id=1
        )
        self.assertTrue(result)
        
        # Retrieve ad
        ad = self.db.get_ad(ad_id)
        self.assertEqual(ad['title'], "Test Coin")
        self.assertEqual(ad['price'], 50.0)

    def test_evaluation(self):
        """Test evaluation operations."""
        ad_id = "test_ad_001"
        self.db.add_or_update_ad(
            ad_id=ad_id,
            title="Test",
            price=50.0,
            description="Test",
            condition="Good",
            location="Milano",
            lat=45.4642,
            lon=9.1900,
            link="https://subito.it/test",
            category_id=1
        )
        
        result = self.db.add_evaluation(
            ad_id=ad_id,
            evaluation_text="Good deal",
            is_deal="sì",
            estimated_value=75.0,
            discount_percent=33.3
        )
        self.assertTrue(result)
        
        evaluation = self.db.get_evaluation(ad_id)
        self.assertEqual(evaluation['is_deal'], 'sì')
        self.assertEqual(evaluation['discount_percent'], 33.3)

    def test_ignored_ads(self):
        """Test ad ignore functionality."""
        user_id = 12345
        ad_id = "test_ad_001"
        
        self.db.add_user(user_id, "testuser")
        
        result = self.db.add_ignored_ad(user_id, ad_id, "Not interested")
        self.assertTrue(result)
        
        is_ignored = self.db.is_ad_ignored(user_id, ad_id)
        self.assertTrue(is_ignored)


class TestNotifier(unittest.TestCase):
    """Test notification formatting."""

    def test_setup_start_message(self):
        """Test setup start message format."""
        message = AlertFormatter.format_setup_start()
        self.assertIn("Benvenuto", message)
        self.assertIn("Bot Subito Monitor", message)

    def test_help_message(self):
        """Test help message format."""
        message = AlertFormatter.format_help()
        self.assertIn("Comandi Disponibili", message)
        self.assertIn("/start", message)

    def test_error_messages(self):
        """Test error message formatting."""
        errors = [
            'invalid_location',
            'invalid_price',
            'no_categories',
            'api_error',
            'not_found'
        ]
        
        for error_type in errors:
            message = AlertFormatter.format_error(error_type)
            self.assertIsNotNone(message)
            self.assertGreater(len(message), 0)

    def test_deal_alert_format(self):
        """Test deal alert message format."""
        ad = {
            'title': 'Test Coin',
            'price': 50.0,
            'location': 'Milano',
            'description': 'A valuable test coin',
            'link': 'https://subito.it/test',
            'ad_id': 'test_001'
        }
        
        evaluation = {
            'estimated_value': 100.0,
            'discount_percent': 50,
            'evaluation_text': 'Good deal if authentic',
            'is_deal': 'sì'
        }
        
        message = AlertFormatter.format_deal_alert(ad, evaluation)
        self.assertIn("🔔", message)
        self.assertIn("Test Coin", message)
        self.assertIn("50", message)
        self.assertIn("100", message)


class TestScraper(unittest.TestCase):
    """Test scraper functionality."""

    def setUp(self):
        self.scraper = SubitoScraper()

    def test_price_parsing(self):
        """Test price extraction from text."""
        test_cases = [
            ("250€", 250.0),
            ("250,50 €", 250.50),
            ("1.000€", 1000.0),
            ("99,99 EUR", 99.99),
        ]
        
        for text, expected in test_cases:
            result = self.scraper.parse_price(text)
            self.assertAlmostEqual(result, expected, places=2)

    def test_category_mappings(self):
        """Test category URL slug mappings."""
        mappings = self.scraper.get_category_mappings()
        
        self.assertIn("Monete d'argento", mappings)
        self.assertIn("Carte Pokémon", mappings)
        
        # Check mapping format
        for category, slug in mappings.items():
            self.assertIsInstance(slug, str)
            self.assertGreater(len(slug), 0)


class TestEvaluator(unittest.TestCase):
    """Test evaluator response parsing."""

    def setUp(self):
        # Mock API key (won't be used in parsing tests)
        self.evaluator = GrokEvaluator("test_key")

    def test_parse_evaluation_response(self):
        """Test parsing Grok API response."""
        response = """ESTIMATED_VALUE: 150€
IS_DEAL: magari
DISCOUNT_PERCENT: 33
EVALUATION: Potrebbe essere affare se autentico."""

        result = self.evaluator._parse_evaluation_response(response, 100)
        
        self.assertEqual(result['estimated_value'], 150)
        self.assertIn(result['is_deal'], ['magari', 'maybe'])
        self.assertEqual(result['discount_percent'], 33)
        self.assertIn("Potrebbe", result['evaluation_text'])

    def test_is_good_deal(self):
        """Test deal threshold logic."""
        test_cases = [
            ('sì', 15, True),   # Deal with 15% discount
            ('sì', 5, False),   # Deal but <10% discount
            ('no', 20, False),  # Not a deal even with 20% discount
            ('magari', 10, True),  # Maybe with exactly 10% discount
        ]
        
        for is_deal, discount, expected in test_cases:
            result = self.evaluator.is_good_deal(is_deal, discount, min_discount=10)
            self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()
