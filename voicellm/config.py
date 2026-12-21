import os
from enum import Enum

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
class VoiceChoice(str, Enum):
    HF_ALLOY = "hf_alloy"
    HF_AOEDE = "hf_aoede"
    HF_BELLA = "hf_bella"
    HF_HEART = "hf_heart"
    HF_JESSICA = "hf_jessica"
    HF_KORE = "hf_kore"
    HF_NICOLE = "hf_nicole"
    HF_NOVA = "hf_nova"
    HF_RIVER = "hf_river"
    HF_SARAH = "hf_sarah"
    HF_SKY = "hf_sky"

    AF_ALLOY = "af_alloy"
    AF_AOEDE = "af_aoede"
    AF_BELLA = "af_bella"
    AF_HEART = "af_heart"
    AF_JESSICA = "af_jessica"
    AF_KORE = "af_kore"
    AF_NICOLE = "af_nicole"
    AF_NOVA = "af_nova"
    AF_RIVER = "af_river"
    AF_SARAH = "af_sarah"
    AF_SKY = "af_sky"