import json

from typing import Optional
from openai import OpenAI

from config import BASE_URL, API_KEY, MAX_TOKENS
from schemas import AssistantResponse   
from conversations import Conversation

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
        self.model_name: Optional[str] = None
        self.memory = Conversation()

    def get_model_name(self) -> str:
        """ Get the model ID exposed by local server """
        if self.model_name is not None:
            return self.model_name

        models = self.client.models.list()

        if not models.data:
            raise RuntimeError("NO model is loaded in llama.cpp")

        self.model_name = models.data[0].id
        return self.model_name

    def generate_text(self, user_message: str, model_name: Optional[str] = None) -> Optional[str]:
        """Send a message to the LLM and return its response."""

        self.memory.add_user_message(user_message)
        try:
            response = self.client.chat.completions.create(
                model=model_name or self.get_model_name(),
                messages=self.memory.get_history(),
                temperature=0.3,
                max_tokens=self.max_tokens,
            )

            content = response.choices[0].message.content or ""

            self.memory.add_ai_message(content)
            self.memory.trim_history()   

            return content
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response: {e}")
            return None
    
    def get_structured_response(self, user_message: str, model_name: Optional[str] = None) -> Optional[AssistantResponse]:
        self.memory.add_user_message(user_message)
        try:
            result = self.client.chat.completions.create(
                model=model_name or self.get_model_name(),
                messages=self.memory.get_history(),
                temperature=0,
                max_tokens=self.max_tokens,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "AssistantResponse",
                        "schema": AssistantResponse.model_json_schema(),
                    },
                }
            )

            content = result.choices[0].message.content
            if not content:
                raise ValueError("The model returned an empty response.")

            data = json.loads(content)
            self.memory.add_ai_message(content)
            self.memory.trim_history()
            return data
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response: {e}")
            return None