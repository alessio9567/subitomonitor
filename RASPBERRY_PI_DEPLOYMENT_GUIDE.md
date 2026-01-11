# Raspberry Pi Deployment & Scheduler Guide

## Part 1: Raspberry Pi Deployment

### Step 1: Prerequisites
- **Hardware**: Raspberry Pi (any model with 1GB+ RAM recommended)
- **OS**: Raspberry Pi OS (32-bit or 64-bit)
- **Network**: Internet connection
- **SSH Access**: Enabled on the Pi

### Step 2: Quick Installation (One Command)

SSH into your Raspberry Pi and run:

```bash
ssh pi@<raspberry_pi_ip>

# Clone the project
git clone <your_repo_url>
cd subitomonitor

# Make installation script executable
chmod +x install_rpi.sh

# Run installation (handles everything)
./install_rpi.sh
```

**What the install script does:**
1. Updates system packages
2. Installs Python 3.12 and pip
3. Creates project directory at `/home/pi/subitomonitor`
4. Sets up Python virtual environment
5. Installs dependencies from requirements.txt
6. Creates .env configuration file
7. Initializes the database
8. Installs systemd service for auto-start
9. Creates log file at `/var/log/subitomonitor.log`

### Step 3: Configure Credentials

Edit the .env file with your API keys:

```bash
nano /home/pi/subitomonitor/.env
```

Add these credentials:
```
TELEGRAM_BOT_TOKEN=your_telegram_token
XAI_API_KEY=your_xai_api_key
DB_PATH=/home/pi/subitomonitor/affari_bot.db
SCRAPING_HOUR=8
SCRAPING_MINUTE=0
```

Press **Ctrl+X** then **Y** to save.

### Step 4: Start the Service

```bash
# Start the bot
sudo systemctl start affari_bot

# Check if it's running
sudo systemctl status affari_bot

# View logs in real-time
tail -f /var/log/subitomonitor.log
```

### Step 5: Auto-Start on Boot

The installation script already enables this, but to verify:

```bash
sudo systemctl enable affari_bot
```

Now the bot will automatically start whenever the Raspberry Pi boots up.

---

## Part 2: Scheduler Explained

### How It Works

The scheduler uses **APScheduler** with a **CronTrigger** to run the monitoring task automatically at a set time each day.

#### Configuration
In `.env`:
```
SCRAPING_HOUR=8        # Hour (0-23 in 24-hour format)
SCRAPING_MINUTE=0      # Minute (0-59)
```

Example times:
- `8:00` - 8 AM
- `14:30` - 2:30 PM
- `23:59` - 11:59 PM

#### What Happens at Scheduled Time

```
8:00 AM (or your configured time)
    ↓
monitor_annunci() function starts
    ↓
1. Fetch all active users from database
2. Scrape recent ads from Subito.it (max 30)
3. For each ad:
   - Check if already in database
   - Evaluate with Grok AI
   - Check if it's a good deal (≥10% discount)
4. Send alerts to interested users
5. Log all activity
    ↓
Task completes, waits until next day
```

### Scheduler Architecture

**File: src/bot.py - setup_scheduler() function**

```python
async def setup_scheduler():
    scheduler = AsyncIOScheduler()  # Create async scheduler
    
    # Read config from .env
    scraping_hour = int(os.getenv('SCRAPING_HOUR', 8))
    scraping_minute = int(os.getenv('SCRAPING_MINUTE', 0))
    
    # Schedule the job
    scheduler.add_job(
        monitor_annunci,                    # Function to run
        CronTrigger(hour=8, minute=0),     # When to run (daily at 8:00)
        id='monitor_annunci',
        name='Monitor Subito.it for deals'
    )
    
    scheduler.start()  # Start the scheduler
    return scheduler
```

### Key Features

✅ **Asynchronous**: Doesn't block the bot from responding to user commands
✅ **Persistent**: Keeps running even if bot restarts
✅ **Error Handling**: Catches exceptions and logs them
✅ **Timezone Aware**: Uses system timezone
✅ **Rate Limited**: 5-10 second delays between requests
✅ **User-Respecting**: Checks robots.txt before scraping

---

## Part 3: Managing the Service

### Check Status
```bash
sudo systemctl status affari_bot
```

### View Logs
```bash
# Last 50 lines
tail -50 /var/log/subitomonitor.log

# Real-time logs
tail -f /var/log/subitomonitor.log

# Search for errors
grep "ERROR" /var/log/subitomonitor.log
```

### Start/Stop/Restart
```bash
# Start
sudo systemctl start affari_bot

# Stop
sudo systemctl stop affari_bot

# Restart
sudo systemctl restart affari_bot

# Enable auto-start
sudo systemctl enable affari_bot

# Disable auto-start
sudo systemctl disable affari_bot
```

### Monitor Resource Usage
```bash
# RAM usage
free -h

# CPU usage
top

# Disk space
df -h
```

---

## Part 4: Troubleshooting

### Bot Won't Start
```bash
# Check service status
sudo systemctl status affari_bot

# Check logs
tail -50 /var/log/subitomonitor.log

# Verify .env file exists
cat /home/pi/subitomonitor/.env

# Check Python installation
python3.12 --version
```

### Scheduler Not Running
```bash
# Check logs for scheduler messages
grep "Scheduler" /var/log/subitomonitor.log

# Verify system time
date

# Check if bot is running
sudo systemctl status affari_bot
```

### API Errors
```bash
# Check API credentials in .env
nano /home/pi/subitomonitor/.env

# Verify credentials are correct
# Restart bot
sudo systemctl restart affari_bot

# Check logs
tail -f /var/log/subitomonitor.log
```

### Database Errors
```bash
# Check database file exists
ls -la /home/pi/subitomonitor/affari_bot.db

# Check database permissions
sudo chown pi:pi /home/pi/subitomonitor/affari_bot.db

# Reinitialize database if corrupted
python3 -m src.init_db
```

---

## Part 5: Performance Optimization

### Memory Usage Target: <100MB

**Monitor RAM:**
```bash
free -h
```

**If memory is high:**
1. Reduce `MAX_ADS_PER_BATCH` in config.py (default: 30)
2. Reduce `MAX_ALERTS_PER_CYCLE` in config.py (default: 100)
3. Check for duplicate processes: `ps aux | grep python`

### CPU Usage
The bot should use minimal CPU since it:
- Only monitors once per day (not continuously)
- Sleeps between requests (5-10 seconds)
- Most time spent waiting for user commands

### Disk Space
Expected usage:
- Database: 50-100MB (grows with ads/users)
- Logs: 1-5MB per month
- Code: ~5MB

---

## Part 6: Daily Monitoring Example

### Timeline
```
Day 1 @ 8:00 AM
├─ Scrape 30 ads from Subito
├─ Evaluate each with Grok API
├─ Find 2 deals (≥10% discount)
├─ Send alerts to 5 interested users
└─ Log results

Day 2 @ 8:00 AM
├─ Scrape 30 new ads
├─ Skip already-seen ads
├─ Find 3 deals
├─ Send alerts to interested users
└─ Log results

...repeats daily...
```

### Logs Example
```
2026-01-12 08:00:01,234 - src.bot - INFO - Starting annunci monitoring...
2026-01-12 08:00:15,567 - src.scraper - INFO - Found 30 ads from scraper
2026-01-12 08:00:25,890 - src.evaluator - INFO - Evaluated ad: Carte Pokémon Rare
2026-01-12 08:00:26,123 - src.bot - INFO - Deal found: 35% discount
2026-01-12 08:00:27,456 - src.bot - INFO - Alert sent to user 12345
2026-01-12 08:05:32,789 - src.bot - INFO - Annunci monitoring completed
```

---

## Part 7: Useful Commands

```bash
# SSH into Pi
ssh pi@<ip>

# Update bot code
cd /home/pi/subitomonitor
git pull origin main
sudo systemctl restart affari_bot

# Check current configuration
cat /home/pi/subitomonitor/.env

# Change monitoring time (edit .env)
nano /home/pi/subitomonitor/.env
# Change SCRAPING_HOUR=8 to your preferred time
sudo systemctl restart affari_bot

# View full logs
sudo journalctl -u affari_bot -n 100

# Check if bot is listening to Telegram
grep "Run polling" /var/log/subitomonitor.log
```

---

## Summary

**Deployment**: One installation script handles everything - it's production-ready!

**Scheduler**: Runs `monitor_annunci()` function once daily at 8:00 AM (configurable), checks Subito for deals, evaluates with Grok AI, and sends user alerts automatically.

**Management**: Use systemctl commands to start/stop/restart and check logs.
