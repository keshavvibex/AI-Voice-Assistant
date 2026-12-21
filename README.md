# VoiceLLM

A local AI assistant with tool calling (SerpAPI web search) and streaming voice output (Kokoro MLX TTS) backed by an OpenAI-compatible LLM server (such as `llama.cpp`).

## Project Structure

```
VoiceLLM/
├── main.py                      # Entrypoint
├── pyproject.toml
├── src/
│   ├── main.py                  # Interactive CLI loop
│   ├── config.py                # Environment variables & settings
│   ├── llm/
│   │   ├── service.py           # LLMAPI client (tools + streaming voice)
│   │   ├── memory.py            # Conversation history & trimming
│   │   ├── prompts.py           # System, structured, and tool prompts
│   │   └── schemas.py           # Pydantic response models
│   ├── tts/
│   │   └── service.py           # Kokoro MLX TTS streaming service
│   └── tools/
│       ├── schema.py            # OpenAI tool definitions
│       ├── runner.py            # Tool registry & execution
│       └── web_search.py        # SerpAPI web search
└── tests/
    ├── test_structured.py
    ├── evaluate_tts.py
    ├── evaluate_streaming.py
    └── benchmarks.py
```

## Setup

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Configure `.env` (see `.env.example`):
   ```env
   LLM_BASE_URL=http://127.0.0.1:8080/v1
   LLM_API_KEY=not-needed
   LLM_MAX_TOKENS=256
   SERPAPI_API_KEY=your_serpapi_key
   ```

3. Start your local OpenAI-compatible LLM server (e.g., `llama.cpp` on port `8080`).

## Usage

```bash
uv run main.py
```

Choose a mode at startup:
- `1` — **LLM with Tool Assistant**: Streams responses and calls `search_web` when current information is needed.
- `2` — **Voice AI**: Streams LLM output and plays Kokoro MLX TTS audio sentence/clause-by-clause with TTFA metrics.

In-chat commands:
- `/reset` — Clear conversation history
- `/history` — Print conversation history
- `/exit` — Exit the assistant
