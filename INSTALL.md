# Build and initialization guide

## Local Development

### Prerequisites
- Python 3.12+
- pip / venv

### Setup Steps

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.template .env
# Edit .env with your credentials

# Initialize database
python -m src.init_db

# Run example
python example_usage.py

# Run tests
python -m unittest test_bot

# Start bot
python -m src.bot
```

## Raspberry Pi Deployment

### Prerequisites
- Raspberry Pi with Raspberry Pi OS Lite (32-bit or 64-bit)
- SSH access
- 1GB RAM minimum
- Internet connection

### Installation

```bash
# SSH into Raspberry Pi
ssh pi@<ip_address>

# Clone repository
git clone <repo_url>
cd subitomonitor

# Run installation script (with sudo for systemd)
chmod +x install_rpi.sh
./install_rpi.sh

# Edit configuration
nano .env

# Start service
sudo systemctl start affari_bot

# Check status
sudo systemctl status affari_bot

# View logs
tail -f /var/log/subitomonitor.log
```

### Enable Auto-start on Boot

```bash
# Already enabled by install script, but to verify:
sudo systemctl enable affari_bot

# To disable auto-start:
sudo systemctl disable affari_bot
```

## Monitoring

### Check Bot Status

```bash
# Service status
sudo systemctl status affari_bot

# View logs (last 50 lines)
tail -50 /var/log/subitomonitor.log

# Follow logs in real-time
tail -f /var/log/subitomonitor.log

# Check for errors
grep "ERROR" /var/log/subitomonitor.log

# Check RAM usage
free -h

# Monitor processes
htop
```

### Restart Bot

```bash
# Restart service
sudo systemctl restart affari_bot

# Manual stop/start
sudo systemctl stop affari_bot
sudo systemctl start affari_bot
```

## Troubleshooting

### Bot doesn't start

```bash
# Check configuration
cat .env

# Validate Python environment
python -c "import aiogram; print('aiogram OK')"

# Run bot directly to see errors
python -m src.bot
```

### High memory usage

- Reduce `MAX_ADS_PER_BATCH` in `src/config.py`
- Increase `SCRAPING_DELAY_MIN/MAX` to reduce concurrent requests
- Prune old ads from database

### API errors

- Verify Telegram bot token is valid
- Verify Grok API key is valid
- Check internet connection
- Review API rate limits

## Database Management

### Backup

```bash
# Create backup
cp affari_bot.db affari_bot.db.backup

# Backup via remote
scp pi@<ip>:/path/to/affari_bot.db ./backup/
```

### Prune old data

```bash
# Remove ads older than 30 days
python -c "
import sqlite3
conn = sqlite3.connect('affari_bot.db')
conn.execute(\"DELETE FROM ads WHERE scraped_at < datetime('now', '-30 days')\")
conn.execute(\"DELETE FROM evaluations WHERE evaluated_at < datetime('now', '-30 days')\")
conn.commit()
print('Pruned old data')
"
```

### Reset database

```bash
# CAUTION: This deletes all data
rm affari_bot.db
python -m src.init_db
```

## Performance Optimization

### For Raspberry Pi 1GB RAM

1. **Limit concurrent operations**
   - Edit `MAX_ADS_PER_BATCH = 15` in src/config.py
   - Increase delays between requests

2. **Database optimization**
   - Prune old data regularly
   - Use indexes (already configured)

3. **Systemd limits**
   - Edit `/etc/systemd/system/affari_bot.service`
   - Set MemoryLimit: `MemoryLimit=200M`
   - Reload: `sudo systemctl daemon-reload`

4. **Monitor resources**
   - `watch -n 2 free -h` (RAM)
   - `watch -n 2 'ps aux | grep bot'` (process info)

## Docker Alternative (if available)

```bash
# Build image
docker build -t subitomonitor .

# Run container
docker run -d \
  --env-file .env \
  -v $(pwd)/affari_bot.db:/app/affari_bot.db \
  --name subitomonitor \
  subitomonitor

# View logs
docker logs -f subitomonitor

# Stop
docker stop subitomonitor
```

## Updating

```bash
# Stop bot
sudo systemctl stop affari_bot

# Update code
git pull

# Update dependencies
pip install -r requirements.txt

# Restart
sudo systemctl start affari_bot
```

---

Last Updated: January 2026
