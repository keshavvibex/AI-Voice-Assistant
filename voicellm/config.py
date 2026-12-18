import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv(
    "LLM_BASE_URL",
    "http://127.0.0.1:8080/v1"
)

API_KEY = os.getenv("LLM_API_KEY", "not-needed")
MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "256"))
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY", "")

MAX_HISTORY_MESSAGES = int(os.getenv("LLM_MAX_HISTORY_MESSAGES", "10"))