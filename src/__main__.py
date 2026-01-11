"""
__main__ file to allow running bot as module: python -m src.bot
"""
from src.bot import main
import asyncio

if __name__ == '__main__':
    asyncio.run(main())
