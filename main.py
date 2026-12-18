from sys import exec_prefix
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = os.getenv(
    "LLM_BASE_URL",
    "http://127.0.0.1:8080/v1"
)

API_KEY = os.getenv("LLM_API_KEY", "not-needed")
MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "256"))

# Connect to the local llama.cpp server.
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=120.0,
    max_retries=0,
)

def get_model_name() -> str :
    """ Get the model ID exposed by local server """
    models = client.models.list()

    if not models.data:
        raise RuntimeError("NO model is loaded in llama.cpp")

    model_name = models.data[0].id
    print(f"Using model: {model_name}")
    return model_name

def generate_text(user_message: str, model_name: str) -> str:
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

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0.3,
        max_tokens=MAX_TOKENS,
    )

    return response.choices[0].message.content or ""


def main():
    try:
        model_name = get_model_name()
        print("LLM Ready. Type 'exit' to quit.")

        while True:
            user_message = input("You : ").strip()

            if user_message.lower() in {'exit', 'quit'}:
                print("Bye Bye !!!")
                break

            if not user_message:
                continue

        
            response = generate_text(user_message, model_name)
            print(f"LLM : {response}")

    except Exception as e:
        print(f"Error while generating response : ${e}")



if __name__ == "__main__":
    main()
