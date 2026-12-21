
import time

from kokoro_mlx import KokoroTTS

import torch

if not hasattr(torch.jit, "script"):
    torch.jit.script = lambda fn, *args, **kwargs: fn

TEXT = (
    "Hello! Welcome to your AI voice assistant. "
    "I can help you understand different topics. "
    "Let's start learning together."
)

VOICE = "af_heart"


def main():
    print("Loading model...")

    with KokoroTTS.from_pretrained() as tts:

        # Warm-up
        tts.generate(
            text="Warmup sentence.",
            voice=VOICE,
            speed=1.0,
            sample_rate=24000,
        )

        start = time.perf_counter()

        first_chunk_time = None
        chunk_count = 0

        for chunk in tts.generate_stream(
            text=TEXT,
            voice=VOICE,
            speed=1.0,
            sample_rate=24000,
        ):

            now = time.perf_counter()

            if first_chunk_time is None:
                first_chunk_time = now

                ttfa = first_chunk_time - start

                print(f"TTFA: {ttfa:.3f}s")

            chunk_count += 1

            print(f"Received chunk: {chunk_count}")

        total_time = time.perf_counter() - start

        print("\n--- Streaming Results ---")
        print(f"Chunks: {chunk_count}")
        print(f"TTFA: {ttfa:.3f}s")
        print(f"Total generation time: {total_time:.3f}s")


if __name__ == "__main__":
    main()
