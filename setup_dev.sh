#!/bin/bash

# Development setup script (for local development, not Raspberry Pi)

echo "🤖 Subito Monitor Bot - Development Setup"
echo "=========================================="

# Install Python and dependencies
echo "🐍 Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python -m src.init_db

# Setup .env
if [ ! -f ".env" ]; then
    cp .env.template .env
    echo "⚠️  Please edit .env and add your credentials"
else
    echo "✅ Configuration file exists"
fi

echo ""
echo "✅ Setup completed!"
echo ""
echo "📋 To start the bot:"
echo "python -m src.bot"
