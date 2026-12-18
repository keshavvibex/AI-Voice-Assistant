import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from voicellm.llm import LLMAPI

llm = LLMAPI()

result = llm.get_structured_response(
    "Remind me tomorrow at 9 AM to study Python"
)

if result is not None:
    print(result.model_dump_json(indent=2))