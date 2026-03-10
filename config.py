import os
from dotenv import load_dotenv

load_dotenv()

# YouTube
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_SEARCH_QUERIES = [
    "product review",
    "product unboxing",
    "best product ad",
    "product launch event",
    "product commercial",
    "new product release",
    "product demo",
    "product advertisement",
    "product promotion video",
    "product showcase",
]
YOUTUBE_MIN_LIKES = 100_000
YOUTUBE_MAX_RESULTS_PER_QUERY = 50
YOUTUBE_MAX_VIDEOS = 10

# TikTok
TIKTOK_ENABLED = os.getenv("TIKTOK_ENABLED", "false").lower() == "true"
TIKTOK_SEARCH_QUERIES = [
    "product marketing",
    "marketing strategy",
    "how to sell a product",
]
TIKTOK_MIN_LIKES = 100_000

# Email
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO")
EMAIL_FROM = os.getenv("EMAIL_FROM")

# Proxy
HTTP_PROXY = os.getenv("HTTP_PROXY", "")
HTTPS_PROXY = os.getenv("HTTPS_PROXY", "")

# MiniMax AI
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY")
MINIMAX_BASE_URL = "https://api.minimax.chat/v1"
MINIMAX_MODEL = "MiniMax-Text-01"

# Database
DB_PATH = os.path.join(os.path.dirname(__file__), "sent_videos.db")
KEYWORDS_PATH = os.path.join(os.path.dirname(__file__), "keywords.json")
