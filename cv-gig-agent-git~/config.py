import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent

# Load .env if present
load_dotenv(BASE_DIR / ".env")

# API Keys & Secrets
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

# Gemini Model Selection (Defaults to gemini-3.8-flash with auto-fallback to 3.5, 3.1-flash-lite)
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()

# Scoring Thresholds
MIN_MATCH_SCORE_ALERT = int(os.getenv("MIN_MATCH_SCORE_ALERT", "65"))  # Send Telegram alert if score >= 65
MIN_MATCH_SCORE_SAVE = int(os.getenv("MIN_MATCH_SCORE_SAVE", "40"))    # Keep in database & report if score >= 40

# Directories & Database
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
DB_PATH = DATA_DIR / "gigs.db"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Fetch limits per source to respect free rate limits
MAX_ITEMS_PER_SOURCE = int(os.getenv("MAX_ITEMS_PER_SOURCE", "15"))

# ==============================================================================
# FEATURE FLAGS FOR FAILURE ISOLATION & SOURCE TOGGLING (V2)
# ==============================================================================
def _bool_env(name: str, default: bool = True) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("true", "1", "yes", "on")

# Core Freelance & Remote Sources (V1 Preserved)
ENABLE_UPWORK = _bool_env("ENABLE_UPWORK", True)
ENABLE_REDDIT = _bool_env("ENABLE_REDDIT", True)
ENABLE_REMOTEOK = _bool_env("ENABLE_REMOTEOK", True)
ENABLE_JOBICY = _bool_env("ENABLE_JOBICY", True)
ENABLE_WEWORKREMOTELY = _bool_env("ENABLE_WEWORKREMOTELY", True)

# V2 Expanded Sources & Meta-Discovery
ENABLE_GOOGLE_DISCOVERY = _bool_env("ENABLE_GOOGLE_DISCOVERY", True)
ENABLE_LINKEDIN_DISCOVERY = _bool_env("ENABLE_LINKEDIN_DISCOVERY", True)
ENABLE_WELLFOUND_DISCOVERY = _bool_env("ENABLE_WELLFOUND_DISCOVERY", True)
ENABLE_GREENHOUSE_DISCOVERY = _bool_env("ENABLE_GREENHOUSE_DISCOVERY", True)
ENABLE_LEVER_DISCOVERY = _bool_env("ENABLE_LEVER_DISCOVERY", True)
ENABLE_INDEED_DISCOVERY = _bool_env("ENABLE_INDEED_DISCOVERY", True)
ENABLE_AI_DATA_DISCOVERY = _bool_env("ENABLE_AI_DATA_DISCOVERY", True)
