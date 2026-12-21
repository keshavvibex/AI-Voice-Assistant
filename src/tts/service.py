
from pathlib import Path
from datetime import datetime
from src.config import VoiceChoice

from time import perf_counter
import torch

if not hasattr(torch.jit, "script"):
    torch.jit.script = lambda fn, *args, **kwargs: fn

import numpy as np
import sounddevice as sd
from kokoro_mlx import KokoroTTS


OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


class TTSService():
    def __init__(self, voices: list[VoiceChoice]| None=None, default: VoiceChoice = VoiceChoice.AF_HEART):
        self.tts = KokoroTTS.from_pretrained()
        self.voices = voices if voices is not None else list(VoiceChoice)
        self.default_voice = default
        self.voice_choice = default
        # Warm up Kokoro MLX graph at startup so first-turn TTFA isn't penalized
        for _ in self.tts.generate_stream(
            text="hi",
            voice=self.voice_choice.value,
            speed=1.0,
            sample_rate=24000,
        ):
            pass

    def select_voice(self) -> VoiceChoice:
        print("\nAvailable voices:")
        print("-" * 35)

        for index, voice in enumerate(self.voices, start=1):
            default_label = " (default)" if voice == self.default_voice else ""
            print(f"{index:2}. {voice.value}{default_label}")

        print("-" * 35)

        while True:
            choice = input(
                f"Select voice [1-{len(self.voices)}] "
                f"(default: {self.default_voice.value}): "
            ).strip()

            if not choice:
                return self.default_voice

            if choice.isdigit():
                index = int(choice)

                if 1 <= index <= len(self.voices):
                    self.voice_choice = self.voices[index - 1]

            print("Invalid selection. Please try again.")


    def generate_speech(self, text:str):
        start_time = perf_counter()
        result = self.tts.generate(
            text = text,
            voice = self.voice_choice.value,
            speed = 1.0,
            sample_rate = 24000
        )
        generation_time = perf_counter() - start_time

        rtf = generation_time / result.duration
        print("\n--- TTS Metrics ---")
        print(f"Voice: {result.voice}")
        print(f"Sample rate: {result.sample_rate} Hz")
        print(f"Audio duration: {result.duration:.2f} seconds")
        print(f"Generation time: {generation_time:.2f} seconds")
        print(f"RTF: {rtf:.3f}")
        return result

    def play_audio(self, speed_object):
        sd.play(speed_object.audio, speed_object.sample_rate)
        sd.wait()

    def stream_speech(self, text: str, on_first_audio=None):
        """Stream and play speech chunks using KokoroTTS.generate_stream and sd.OutputStream."""
        with sd.OutputStream(samplerate=24000, channels=1, dtype="float32") as out_stream:
            for chunk in self.tts.generate_stream(
                text=text,
                voice=self.voice_choice.value,
                speed=1.0,
                sample_rate=24000,
            ):
                if on_first_audio is not None:
                    on_first_audio()
                    on_first_audio = None
                chunk = np.asarray(chunk, dtype=np.float32).reshape(-1)
                out_stream.write(chunk)

    def close(self):
        self.tts.close()