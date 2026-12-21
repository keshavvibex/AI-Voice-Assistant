import os

from dotenv import load_dotenv

load_dotenv()
class Settings:
    # LLM
    LLM_BASE_URL = os.getenv(
        "LLM_BASE_URL",
        "http://127.0.0.1:8080/v1",
    )

    LLM_API_KEY = os.getenv(
        "LLM_API_KEY",
        "not-needed",
    )

    LLM_MAX_TOKENS = int(
        os.getenv("LLM_MAX_TOKENS", "256")
    )

    MAX_HISTORY_MESSAGES = int(
        os.getenv("LLM_MAX_HISTORY_MESSAGES", "50")
    )   

    # Serpe API
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY", "")

    # STT
    STT_MODEL = os.getenv("STT_MODEL", "base")
    STT_LANGUAGE = os.getenv("STT_LANGUAGE", "en")
    STT_DEVICE = os.getenv("STT_DEVICE", "cpu")

    STT_COMPUTE_TYPE = os.getenv(
        "STT_COMPUTE_TYPE",
        "int8",
    )

    # TTS
    TTS_VOICE = os.getenv(
        "TTS_VOICE",
        "af_heart",
    )

    TTS_SPEED = float(
        os.getenv("TTS_SPEED", "1.0")
    )

    TTS_SAMPLE_RATE = int(
        os.getenv("TTS_SAMPLE_RATE", "24000")
    )

    # Audio
    AUDIO_SAMPLE_RATE = int(
        os.getenv("AUDIO_SAMPLE_RATE", "16000")
    )

    AUDIO_CHANNELS = int(
        os.getenv("AUDIO_CHANNELS", "1")
    )

    AUDIO_RECORD_SECONDS = int(
        os.getenv("AUDIO_RECORD_SECONDS", "5")
    )


settings = Settings()
