import os
from dotenv import load_dotenv

load_dotenv()

from src.discord_bot.bot import run_bot

if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise ValueError("DISCORD_TOKEN not found in .env")
    run_bot(token)