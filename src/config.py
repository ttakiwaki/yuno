# config.py

import os
from pathlib import Path

from dotenv import load_dotenv

# Gemini Models
MODEL_NORMAL = "gemini-3.5-flash-lite"  # 500 RPD -> Capable for tool calling and such.
MODEL_ESCALATE = "gemini-4-hydrogen"  # 20 RPD -> For tough questions & advanced work.
MODEL_BACKUP = "gemini-3.1-flash-lite"  # 500 RPD -> Backup quota.

# Project Variables / Secrets
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / "secrets" / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Development Variables
TEST_PATH = PROJECT_ROOT / "test"

# Google Variables
CALENDAR_ID = os.getenv("CALENDAR_ID")
SERVICE_ACCOUNT_KEY = (
    PROJECT_ROOT / "secrets" / str(os.getenv("GOOGLE_SERVICE_ACCOUNT"))
)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# User-set Variables
AUTO_FALLBACK = True
