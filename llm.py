from openai import OpenAI
from config import BASE_URL, API_KEY, MAX_TOKENS

class LLMAPI:
    def __init__(self, base_url: str = BASE_URL, api_key: str = API_KEY, max_tokens: int = MAX_TOKENS):
        self.base_url = base_url
        self.api_key = api_key
        self.max_tokens = max_tokens
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=120.0,
            max_retries=0,
        )

    def get_model_name(self) -> str :
        """ Get the model ID exposed by local server """
        models = self.client.models.list()

        if not models.data:
            raise RuntimeError("NO model is loaded in llama.cpp")

        model_name = models.data[0].id
        print(f"Using model: {model_name}")
        return model_name

    def generate_text(self, user_message: str, model_name: str) -> str:
        """Send a message to the LLM and return its response."""
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful voice assistant. "
                    "Give clear, friendly and concise answers. "
                    "Use simple language."
                ),
            },
            {
                "role": "user",
                "content": user_message,
            },
        ]

        response = self.client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.3,
            max_tokens=MAX_TOKENS,
        )

        return response.choices[0].message.content or ""