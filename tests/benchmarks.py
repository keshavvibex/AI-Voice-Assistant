
import os
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY", "not-needed"),
)

model_name = client.models.list().data[0].id

messages = [
    {
        "role": "system",
        "content": "Answer clearly and concisely."
    },
    {
        "role": "user",
        "content": "tell me a story of game of thrones, and in that story mention all the characters of game of thrones"
    }
]


def normal_generation():

    start = time.perf_counter()

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0,
        max_tokens=256,
    )

    end = time.perf_counter()

    answer = response.choices[0].message.content or ""

    return {
        "answer": answer,
        "total_time": end - start,
        "tokens": (
            response.usage.completion_tokens
            if response.usage else None
        )
    }


def streaming_generation():

    start = time.perf_counter()
    first_token = None
    answer = []
    tokens = None

    stream = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0,
        max_tokens=256,
        stream=True,
        stream_options={"include_usage": True},
    )

    for chunk in stream:

        if chunk.usage is not None:
            tokens = chunk.usage.completion_tokens

        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if content:
            if first_token is None:
                first_token = time.perf_counter()

            answer.append(content)

        print(content, end="", flush=True)

    end = time.perf_counter()

    return {
        "answer": "".join(answer),
        "ttft": (
            first_token - start
            if first_token else None
        ),
        "total_time": end - start,
        "tokens": tokens,
    }


print("\nRunning normal generation...")
normal = normal_generation()

print("\nRunning streaming generation...")
streamed = streaming_generation()

print("\n========== BENCHMARK ==========")

print("\nNormal:")
print(f"Total time: {normal['total_time']:.3f}s")
print(f"Tokens: {normal['tokens']}")

print("\nStreaming:")
print(f"TTFT: {streamed['ttft']:.3f}s" if streamed['ttft'] is not None else "TTFT: N/A")
print(f"Total time: {streamed['total_time']:.3f}s")
print(f"Tokens: {streamed['tokens']}")

if streamed["tokens"] is not None and streamed["total_time"] > 0:
    print(
        "Streaming throughput: "
        f"{streamed['tokens'] / streamed['total_time']:.2f} tokens/sec"
    )

print("\n===============================")
