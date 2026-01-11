"""
Main Telegram Bot for Subito.it Collector Deal Monitor
"""
import asyncio
import logging
import os
from typing import Optional
from datetime import datetime

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

from src.db import DatabaseManager
from src.scraper import SubitoScraper
from src.evaluator import GrokEvaluator
from src.notifier import AlertFormatter
from src.init_db import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
XAI_API_KEY = os.getenv('XAI_API_KEY')
DB_PATH = os.getenv('DB_PATH', 'affari_bot.db')

if not TELEGRAM_BOT_TOKEN or not XAI_API_KEY:
    raise ValueError("Missing required environment variables: TELEGRAM_BOT_TOKEN or XAI_API_KEY")

# Initialize bot and dispatcher
bot = Bot(token=TELEGRAM_BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Initialize database and services
init_db(DB_PATH)
db = DatabaseManager(DB_PATH)
scraper = SubitoScraper()
evaluator = GrokEvaluator(XAI_API_KEY)
formatter = AlertFormatter()

# FSM States
class UserPreferences(StatesGroup):
    choosing_categories = State()
    entering_location = State()
    entering_price = State()
    entering_keywords = State()

class AdDetails(StatesGroup):
    waiting_for_ad_id = State()

# ============ COMMAND HANDLERS ============

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    """Start command - greet user and show setup options."""
    user_id = message.from_user.id
    username = message.from_user.username or "User"

    # Add user to database
    db.add_user(user_id, username)

    await message.answer(
        formatter.format_setup_start(),
        parse_mode="HTML",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="📋 Configurazione")],
                [KeyboardButton(text="🎯 Affari Attivi")],
                [KeyboardButton(text="⚙️ Preferenze")],
                [KeyboardButton(text="📚 Help")],
            ],
            resize_keyboard=True
        )
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Show help message."""
    await message.answer(
        formatter.format_help(),
        parse_mode="HTML"
    )

@dp.message(Command("imposta_categorie"))
async def cmd_set_categories(message: types.Message, state: FSMContext):
    """Set user categories preferences."""
    categories = db.get_all_categories()

    if not categories:
        await message.answer("❌ Nessuna categoria disponibile.")
        return

    # Create inline keyboard with categories
    keyboard = []
    for cat in categories:
        keyboard.append([InlineKeyboardButton(
            text=cat['name'],
            callback_data=f"cat_{cat['category_id']}"
        )])

    keyboard.append([InlineKeyboardButton(text="✅ Fatto", callback_data="cat_done")])

    await message.answer(
        "Seleziona le categorie di interesse:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
    )

@dp.callback_query(F.data.startswith("cat_"))
async def handle_category_selection(callback: types.CallbackQuery, state: FSMContext):
    """Handle category selection."""
    user_id = callback.from_user.id
    data = callback.data

    if data == "cat_done":
        await callback.message.edit_text("✅ Categorie salvate!")
        await callback.answer()
        return

    try:
        category_id = int(data.replace("cat_", ""))
        db.add_user_category(user_id, category_id)
        await callback.answer("✅ Categoria aggiunta")
    except Exception as e:
        logger.error(f"Error adding category: {e}")
        await callback.answer("❌ Errore nell'aggiunta della categoria")

@dp.message(Command("imposta_location"))
async def cmd_set_location(message: types.Message, state: FSMContext):
    """Set user location."""
    await message.answer(
        "Invia la tua posizione (condividi location da Telegram) oppure scrivi una città:\n\nEsempio: Milano, Roma, Napoli",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📍 Condividi Posizione", request_location=True)]],
            resize_keyboard=True
        )
    )
    await state.set_state(UserPreferences.entering_location)

@dp.message(UserPreferences.entering_location)
async def process_location(message: types.Message, state: FSMContext):
    """Process location input."""
    user_id = message.from_user.id

    if message.location:
        # Location shared via Telegram
        lat = message.location.latitude
        lon = message.location.longitude
        db.set_user_location(user_id, lat, lon, 50)
        await message.answer(f"✅ Location impostata: {lat:.4f}, {lon:.4f}\n(Raggio: 50km)")
    else:
        # City name entered
        city = message.text.strip()
        # TODO: Use geopy to convert city to coordinates
        await message.answer(f"⚠️ Funzione di geolocalizzazione da città in sviluppo.\nPer ora usa Telegram per condividere la posizione.")

    await state.clear()

@dp.message(Command("imposta_prezzo"))
async def cmd_set_price(message: types.Message, state: FSMContext):
    """Set user max price."""
    try:
        parts = message.text.split()
        if len(parts) < 2:
            await message.answer("Uso: /imposta_prezzo 500")
            return

        max_price = float(parts[1])
        if max_price <= 0:
            await message.answer(formatter.format_error('invalid_price'), parse_mode="HTML")
            return

        user_id = message.from_user.id
        db.set_user_max_price(user_id, max_price)
        await message.answer(f"✅ Prezzo massimo impostato a {max_price}€")

    except ValueError:
        await message.answer(formatter.format_error('invalid_price'), parse_mode="HTML")

@dp.message(Command("imposta_keyword"))
async def cmd_set_keywords(message: types.Message, state: FSMContext):
    """Set user search keywords."""
    await message.answer("Scrivi le parole chiave separate da virgola (es: raro, vintage, originale)")
    await state.set_state(UserPreferences.entering_keywords)

@dp.message(UserPreferences.entering_keywords)
async def process_keywords(message: types.Message, state: FSMContext):
    """Process keywords input."""
    user_id = message.from_user.id
    keywords = message.text.strip()

    db.set_user_keywords(user_id, keywords)
    await message.answer(f"✅ Parole chiave impostate: {keywords}")
    await state.clear()

@dp.message(Command("mostra_preferenze"))
async def cmd_show_preferences(message: types.Message):
    """Show user preferences."""
    user_id = message.from_user.id
    prefs = db.get_user_preferences(user_id)
    categories = db.get_user_categories(user_id)

    if prefs:
        await message.answer(
            formatter.format_preferences(prefs, categories),
            parse_mode="HTML"
        )
    else:
        await message.answer("Nessuna preferenza impostata.")

@dp.message(Command("deals_attivi"))
async def cmd_active_deals(message: types.Message):
    """Show active deals."""
    try:
        deals = db.get_deal_ads(min_discount=10)

        if not deals:
            await message.answer(formatter.format_deals_list([]), parse_mode="HTML")
            return

        # Filter by user preferences
        user_id = message.from_user.id
        user_prefs = db.get_user_preferences(user_id)
        user_categories = db.get_user_categories(user_id)

        filtered_deals = []
        for deal in deals:
            # Check if already ignored
            if db.is_ad_ignored(user_id, deal['ad_id']):
                continue

            # Filter by category if user has preferences
            if user_categories and deal.get('category_id'):
                # Get category name for this deal
                pass  # TODO: implement category filtering

            filtered_deals.append(deal)

        await message.answer(
            formatter.format_deals_list(filtered_deals, limit=20),
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Error showing active deals: {e}")
        await message.answer(formatter.format_error('api_error'), parse_mode="HTML")

@dp.message(Command("dettagli"))
async def cmd_ad_details(message: types.Message, state: FSMContext):
    """Show ad details - prompt for ad_id."""
    await message.answer("Invia l'ID dell'annuncio:")
    await state.set_state(AdDetails.waiting_for_ad_id)

@dp.message(AdDetails.waiting_for_ad_id)
async def process_ad_details(message: types.Message, state: FSMContext):
    """Process ad details request."""
    ad_id = message.text.strip()
    ad = db.get_ad(ad_id)

    if not ad:
        await message.answer(formatter.format_error('not_found'), parse_mode="HTML")
        await state.clear()
        return

    evaluation = db.get_evaluation(ad_id)

    if evaluation:
        await message.answer(
            formatter.format_ad_details(ad, evaluation),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            formatter.format_ad_details(ad, None),
            parse_mode="HTML"
        )

    await state.clear()

@dp.message(Command("ignora"))
async def cmd_ignore_ad(message: types.Message):
    """Ignore an ad."""
    try:
        parts = message.text.split()
        if len(parts) < 2:
            await message.answer("Uso: /ignora [ad_id]")
            return

        user_id = message.from_user.id
        ad_id = parts[1]

        db.add_ignored_ad(user_id, ad_id, "Manually ignored")
        await message.answer("✅ Annuncio ignorato - non riceverai alert simili.")

    except Exception as e:
        logger.error(f"Error ignoring ad: {e}")
        await message.answer(formatter.format_error('api_error'), parse_mode="HTML")

@dp.message(Command("pause"))
async def cmd_pause(message: types.Message):
    """Pause alerts."""
    user_id = message.from_user.id
    db.set_user_paused(user_id, True)
    await message.answer("🔕 Alert paused - non riceverai notifiche fino a /resume")

@dp.message(Command("resume"))
async def cmd_resume(message: types.Message):
    """Resume alerts."""
    user_id = message.from_user.id
    db.set_user_paused(user_id, False)
    await message.answer("✅ Alert riattivati!")

@dp.message(Command("stats"))
async def cmd_stats(message: types.Message):
    """Show statistics."""
    try:
        deals = db.get_deal_ads()
        user_id = message.from_user.id
        prefs = db.get_user_preferences(user_id)

        stats = f"""📊 <b>Statistiche</b>

<b>Globali:</b>
• Affari trovati: {len(deals)}

<b>Tuoi:</b>
• Utente ID: {user_id}
• Iscritto dal: {prefs.get('created_at', 'N/A') if prefs else 'N/A'}
• Ultimi attivo: {prefs.get('last_active', 'N/A') if prefs else 'N/A'}
"""
        await message.answer(stats, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        await message.answer(formatter.format_error('api_error'), parse_mode="HTML")

# ============ MESSAGE HANDLERS ============

@dp.message(F.text == "📋 Configurazione")
async def handle_setup_button(message: types.Message):
    """Handle setup button press."""
    await message.answer(
        "Scegli cosa configurare:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📂 Categorie", callback_data="setup_categories")],
            [InlineKeyboardButton(text="📍 Location", callback_data="setup_location")],
            [InlineKeyboardButton(text="💰 Prezzo Max", callback_data="setup_price")],
            [InlineKeyboardButton(text="🔤 Parole chiave", callback_data="setup_keywords")],
        ])
    )

@dp.message(F.text == "🎯 Affari Attivi")
async def handle_deals_button(message: types.Message):
    """Handle active deals button press."""
    await cmd_active_deals(message)

@dp.message(F.text == "⚙️ Preferenze")
async def handle_preferences_button(message: types.Message):
    """Handle preferences button press."""
    await cmd_show_preferences(message)

@dp.message(F.text == "📚 Help")
async def handle_help_button(message: types.Message):
    """Handle help button press."""
    await cmd_help(message)

# ============ SETUP CALLBACK HANDLERS ============

@dp.callback_query(F.data == "setup_categories")
async def handle_setup_categories_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle categories setup callback."""
    await callback.answer()
    await cmd_set_categories(callback.message, state)

@dp.callback_query(F.data == "setup_location")
async def handle_setup_location_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle location setup callback."""
    await callback.answer()
    await cmd_set_location(callback.message, state)

@dp.callback_query(F.data == "setup_price")
async def handle_setup_price_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle price setup callback."""
    await callback.answer()
    await callback.message.answer("Scrivi il prezzo massimo che vuoi pagare:\n\nEsempio: 500")
    await state.set_state(UserPreferences.entering_price)

@dp.callback_query(F.data == "setup_keywords")
async def handle_setup_keywords_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle keywords setup callback."""
    await callback.answer()
    await cmd_set_keywords(callback.message, state)

@dp.message(UserPreferences.entering_price)
async def process_price(message: types.Message, state: FSMContext):
    """Process price input from state."""
    user_id = message.from_user.id
    try:
        max_price = float(message.text.strip())
        if max_price <= 0:
            await message.answer("❌ Inserisci un numero positivo")
            return
        
        db.set_user_max_price(user_id, max_price)
        await message.answer(f"✅ Prezzo massimo impostato a {max_price}€")
    except ValueError:
        await message.answer("❌ Inserisci un numero valido (es: 500)")
    
    await state.clear()

# ============ MONITORING FUNCTION ============

async def monitor_annunci():
    """
    Monitor for new ads, evaluate them, and send alerts to users.
    Runs periodically (scheduled daily).
    """
    logger.info("Starting annunci monitoring...")

    try:
        # Get all active users
        active_users = db.get_active_users()
        if not active_users:
            logger.info("No active users found")
            return

        # Scrape recent ads from collezionismo category
        ads = scraper.search_category('collezionismo', page=1)

        if not ads:
            logger.warning("No ads found from scraper")
            return

        logger.info(f"Found {len(ads)} ads from scraper")

        # Process each ad
        for ad in ads[:30]:  # Limit to 30 ads per monitoring cycle
            try:
                # Check if ad already exists
                if db.ad_exists(ad.get('link', '')):
                    logger.debug(f"Ad already exists: {ad.get('title')}")
                    continue

                # Add ad to database
                ad_id = ad.get('ad_id')
                db.add_or_update_ad(
                    ad_id=ad_id,
                    title=ad.get('title', ''),
                    price=ad.get('price', 0),
                    description=ad.get('description', ''),
                    condition=ad.get('condition', ''),
                    location=ad.get('location', ''),
                    lat=ad.get('location_lat') or 0,
                    lon=ad.get('location_long') or 0,
                    link=ad.get('link', ''),
                    category_id=1  # Default to collezionismo (ID=1)
                )

                # Evaluate ad with Grok
                evaluation = evaluator.evaluate_ad(
                    category=ad.get('category', 'collezionismo'),
                    title=ad.get('title', ''),
                    price=ad.get('price', 0),
                    description=ad.get('description', ''),
                    condition=ad.get('condition', ''),
                    location=ad.get('location', '')
                )

                if not evaluation:
                    logger.warning(f"Failed to evaluate ad: {ad_id}")
                    continue

                # Store evaluation
                db.add_evaluation(
                    ad_id=ad_id,
                    evaluation_text=evaluation.get('evaluation_text', ''),
                    is_deal=evaluation.get('is_deal', 'no'),
                    estimated_value=evaluation.get('estimated_value', 0),
                    discount_percent=evaluation.get('discount_percent', 0)
                )

                # Check if it's a good deal
                if evaluator.is_good_deal(
                    evaluation.get('is_deal', 'no'),
                    evaluation.get('discount_percent', 0),
                    min_discount=10
                ):
                    # Send alerts to interested users
                    for user_id in active_users:
                        try:
                            # Check if user already notified
                            if db.user_already_notified(user_id, ad_id):
                                continue

                            # Check if user ignored this ad
                            if db.is_ad_ignored(user_id, ad_id):
                                continue

                            # Send alert
                            alert_message = formatter.format_deal_alert(ad, evaluation)
                            try:
                                await bot.send_message(
                                    user_id,
                                    alert_message,
                                    parse_mode="HTML"
                                )
                                db.log_alert(user_id, ad_id, 'sent')
                                logger.info(f"Alert sent to {user_id} for ad {ad_id}")
                            except Exception as e:
                                logger.error(f"Error sending message to {user_id}: {e}")

                        except Exception as e:
                            logger.error(f"Error processing user {user_id}: {e}")

            except Exception as e:
                logger.error(f"Error processing ad: {e}")
                continue

        logger.info("Annunci monitoring completed")

    except Exception as e:
        logger.error(f"Error in monitor_annunci: {e}")

# ============ SCHEDULER SETUP ============

async def setup_scheduler():
    """Setup APScheduler for daily monitoring."""
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.cron import CronTrigger
    import os

    scheduler = AsyncIOScheduler()

    # Schedule monitoring at 8:00 AM every day
    scraping_hour = int(os.getenv('SCRAPING_HOUR', 8))
    scraping_minute = int(os.getenv('SCRAPING_MINUTE', 0))

    scheduler.add_job(
        monitor_annunci,
        CronTrigger(hour=scraping_hour, minute=scraping_minute),
        id='monitor_annunci',
        name='Monitor Subito.it for deals'
    )

    scheduler.start()
    logger.info(f"Scheduler started - monitoring at {scraping_hour:02d}:{scraping_minute:02d} daily")

    return scheduler

# ============ MAIN ============

async def main():
    """Main entry point."""
    logger.info("Starting Subito Monitor Bot...")

    # Setup scheduler
    scheduler = await setup_scheduler()

    # Start polling
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown()
        await bot.session.close()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
