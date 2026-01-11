#!/bin/bash

# Installation script for Subito Monitor Bot on Raspberry Pi

echo "🤖 Subito Monitor Bot - Installation Script"
echo "==========================================="

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null && [ -z "$FORCE_INSTALL" ]; then
    echo "⚠️  This script is designed for Raspberry Pi."
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Update system
echo "📦 Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install Python and pip
echo "🐍 Installing Python 3.12..."
sudo apt-get install -y python3.12 python3.12-venv python3-pip

# Create project directory
PROJECT_DIR="/home/pi/subitomonitor"
if [ ! -d "$PROJECT_DIR" ]; then
    echo "📁 Creating project directory at $PROJECT_DIR..."
    sudo mkdir -p "$PROJECT_DIR"
    sudo chown pi:pi "$PROJECT_DIR"
else
    echo "✅ Project directory already exists"
fi

# Navigate to project
cd "$PROJECT_DIR" || exit 1

# Create virtual environment
echo "🔧 Creating Python virtual environment..."
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Copy configuration
echo "⚙️  Setting up configuration..."
if [ ! -f ".env" ]; then
    cp .env.template .env
    echo "⚠️  Please edit .env and add your credentials:"
    echo "   - TELEGRAM_BOT_TOKEN"
    echo "   - XAI_API_KEY"
    read -p "Press Enter when done..."
else
    echo "✅ Configuration file already exists"
fi

# Initialize database
echo "🗄️  Initializing database..."
python3 -m src.init_db

# Copy systemd service
echo "🔧 Installing systemd service..."
sudo cp systemd/affari_bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable affari_bot.service

# Create logs directory
sudo mkdir -p /var/log
touch /var/log/subitomonitor.log
sudo chown pi:pi /var/log/subitomonitor.log

# Provide instructions
echo ""
echo "✅ Installation completed!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your credentials:"
echo "   nano $PROJECT_DIR/.env"
echo ""
echo "2. Start the bot:"
echo "   sudo systemctl start affari_bot"
echo ""
echo "3. Check status:"
echo "   sudo systemctl status affari_bot"
echo ""
echo "4. View logs:"
echo "   tail -f /var/log/subitomonitor.log"
echo ""
echo "5. To stop the bot:"
echo "   sudo systemctl stop affari_bot"
echo ""
echo "⚠️  Remember to monitor RAM usage (target: <100MB)"
echo "   Use: free -h"
