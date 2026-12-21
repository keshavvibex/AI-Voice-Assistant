
import csv
import statistics
import time

from pathlib import Path

import torch

if not hasattr(torch.jit, "script"):
    torch.jit.script = lambda fn, *args, **kwargs: fn

from kokoro_mlx import KokoroTTS


SAMPLE_RATE = 24000
REPEATS = 3

VOICES = [
    "af_heart",
    "am_adam",
]

TEST_CASES = [
    {
        "id": "short",
        "text": "Hello! How are you today?",
    },
    {
        "id": "medium",
        "text": (
            "Welcome to your AI voice assistant. "
            "I can answer questions and help you "
            "with your everyday tasks."
        ),
    },
    {
        "id": "long",
        "text": (
            "Artificial intelligence is changing "
            "the way people interact with technology. "
            "Voice assistants make these interactions "
            "more natural by allowing people to communicate "
            "using everyday language."
        ),
    },
]

def percentile(values, percent):
    sorted_values = sorted(values)

    if not sorted_values:
        return 0.0

    index = (len(sorted_values) - 1) * percent / 100

    lower = int(index)
    upper = min(lower + 1, len(sorted_values) - 1)

    fraction = index - lower

    return (
        sorted_values[lower] * (1 - fraction)
        + sorted_values[upper] * fraction
    )
def main():
    output_dir = Path("evaluation")
    output_dir.mkdir(exist_ok=True)

    all_results = []

    print("Loading TTS model...")

    with KokoroTTS.from_pretrained() as tts:

        # Warm-up: don't include this in benchmark results.
        print("Warming up model...")

        tts.generate(
            text="This is a warmup sentence.",
            voice=VOICES[0],
            speed=1.0,
            sample_rate=SAMPLE_RATE,
        )

        print("Starting benchmark...")

        for voice in VOICES:

            for test_case in TEST_CASES:

                print(
                    f"\nTesting voice={voice}, "
                    f"case={test_case['id']}"
                )

                for run in range(1, REPEATS + 1):

                    start = time.perf_counter()

                    result = tts.generate(
                        text=test_case["text"],
                        voice=voice,
                        speed=1.0,
                        sample_rate=SAMPLE_RATE,
                    )

                    generation_time = (
                        time.perf_counter() - start
                    )

                    audio_duration = result.duration

                    rtf = (
                        generation_time / audio_duration
                        if audio_duration > 0
                        else 0
                    )

                    row = {
                        "voice": voice,
                        "test_case": test_case["id"],
                        "run": run,
                        "generation_time": round(
                            generation_time, 4
                        ),
                        "audio_duration": round(
                            audio_duration, 4
                        ),
                        "rtf": round(rtf, 4),
                    }

                    all_results.append(row)

                    print(
                        f"Run {run}: "
                        f"Generation={generation_time:.3f}s, "
                        f"Audio={audio_duration:.3f}s, "
                        f"RTF={rtf:.3f}"
                    )

    # Save individual measurements.
    csv_path = output_dir / "tts_benchmark.csv"

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=all_results[0].keys(),
        )

        writer.writeheader()
        writer.writerows(all_results)

    # Group results by voice.
    print("\n========== SUMMARY ==========")

    for voice in VOICES:

        rows = [
            row for row in all_results
            if row["voice"] == voice
        ]

        latencies = [
            row["generation_time"]
            for row in rows
        ]

        rtfs = [
            row["rtf"]
            for row in rows
        ]

        print(f"\nVoice: {voice}")
        print(
            f"Average latency: "
            f"{statistics.mean(latencies):.3f}s"
        )
        print(
            f"p50 latency: "
            f"{percentile(latencies, 50):.3f}s"
        )
        print(
            f"p95 latency: "
            f"{percentile(latencies, 95):.3f}s"
        )
        print(
            f"Average RTF: "
            f"{statistics.mean(rtfs):.3f}"
        )

    print(f"\nResults saved to: {csv_path}")


if __name__ == "__main__":
    main()
