"""
Configuration for the Product Intelligence Agent.
All thresholds and settings are centralized here for easy tuning.
"""

import os

# ─── Product Performance Thresholds ───────────────────────────────────────────
# These define how products are classified into performance tiers.
# Adjust these to match your specific domain or marketplace.

HIGH_PERFORMING = {
    "min_rating": 4.3,       # Minimum average rating
    "min_reviews": 100,      # Minimum number of reviews
}

AVERAGE_PERFORMING = {
    "min_rating": 3.8,       # Rating >= 3.8
    "max_rating": 4.3,       # Rating < 4.3
    "min_reviews": 30,       # Reviews >= 30
    "max_reviews": 100,      # Reviews < 100
}

# Anything below AVERAGE thresholds is UNDERPERFORMING

# ─── Scraping Settings ────────────────────────────────────────────────────────

MAX_RETRIES = 3              # Number of retry attempts for failed HTTP requests
RETRY_DELAY = 2              # Seconds to wait between retries (exponential backoff base)
REQUEST_TIMEOUT = 15         # Seconds before a request times out

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# ─── AI / LLM Settings ───────────────────────────────────────────────────────
# Set LLM_ENABLED to True and provide an API key to use real LLM analysis.
# When disabled, the agent uses rule-based mock analysis instead.

LLM_ENABLED = False
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ─── Export Settings ──────────────────────────────────────────────────────────

DEFAULT_EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "exports")
