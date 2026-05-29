"""
Configuration for the Slack platform bot.
All values loaded from environment variables.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Slack
    SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
    SLACK_SIGNING_SECRET = os.environ.get("SLACK_SIGNING_SECRET")

    # Platform OAuth / SSO
    PLATFORM_CLIENT_ID = os.environ.get("PLATFORM_CLIENT_ID", "demo-client-id")
    PLATFORM_CLIENT_SECRET = os.environ.get("PLATFORM_CLIENT_SECRET", "demo-client-secret")
    PLATFORM_BASE_URL = os.environ.get("PLATFORM_BASE_URL", "https://api.example-platform.com/v1")
    PLATFORM_REDIRECT_URI = os.environ.get("PLATFORM_REDIRECT_URI", "http://localhost:3000/auth/callback")

    # App
    APP_BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:3000")
    PORT = int(os.environ.get("PORT", 3000))
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

    @classmethod
    def validate(cls):
        errors = []
        if not cls.SLACK_BOT_TOKEN:
            errors.append("SLACK_BOT_TOKEN is required")
        if not cls.SLACK_SIGNING_SECRET:
            errors.append("SLACK_SIGNING_SECRET is required")
        if errors:
            for e in errors:
                print(f"  - {e}")
            sys.exit(1)
