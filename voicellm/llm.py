import json
import time

from typing import Optional
from openai import OpenAI

from voicellm.config import settings
from voicellm.schemas import AssistantResponse
from voicellm.memory import Conversation
from voicellm.prompts import STRUCTURED_INSTRUCTIONS, TOOL_INSTRUCTIONS
from voicellm.tools.schema import TOOLS
from voicellm.tools.runner import run_tool
from voicellm.tts import TTSService

class LLMAPI:
    def __init__(self, base_url: str = settings.BASE_URL, api_key: str = settings.API_KEY, max_tokens: int = settings.MAX_TOKENS):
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
        self.is_voice_mode_enabled : bool = False 
        self.tts_engine = TTSService()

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
            
            print(f"Is_Voice_mode : {self.is_voice_mode_enabled}")
            if(self.is_voice_mode_enabled):
                result = self.tts_engine.generate_speech(content)
                self.tts_engine.play_audio(result)
                


            return content
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response: {e}")
            return None
    
    def get_structured_response(self, user_message: str, model_name: Optional[str] = None) -> Optional[AssistantResponse]:
        self.memory.add_user_message(user_message)
        try:
            messages = [
                *self.memory.get_history(),
                {"role": "system", "content": STRUCTURED_INSTRUCTIONS},
            ]
            result = self.client.chat.completions.create(
                model=model_name or self.get_model_name(),
                messages=messages,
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

    def get_streaming_response(self, user_message: str, model_name: Optional[str]=None):
        self.memory.add_user_message(user_message)
        start_time = time.perf_counter()
        first_token_time = None
        content_parts = [] 
        completion_tokens = None

        print("\n Assistant: ", end="", flush=True)
        try:
            stream = self.client.chat.completions.create(
                model = self.model_name,
                messages=self.memory.get_history(),
                temperature=0.3,
                max_tokens=self.max_tokens,
                stream=True,
                stream_options = {
                    "include_usage": True
                },
            )

            for chunk in stream:
                if chunk.usage is not None:
                    completion_tokens = (chunk.usage.completion_tokens)

                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta
                content =   delta.content 

                if content:
                    if first_token_time is None:
                        first_token_time = time.perf_counter()
                    print(content, end="", flush=True)
                    content_parts.append(content)
                    
            end_time = time.perf_counter()
            content_string = "".join(content_parts)

            if not content_string:
                raise ValueError("The model returned an empty response.")

            self.memory.add_ai_message(content_string)
            self.memory.trim_history()

            print("\n\n ------ Performace Metrics ----- ")

            total_time = end_time - start_time

            if first_token_time is not None:
                ttft = first_token_time - start_time
                print(f"\n\n First token time: {ttft:.3f}s")
            else:
                print("TTFT : Not available")
            
            print(f"Total generation time: {total_time:.3f}s")
           
            if completion_tokens is not None:
                print(f"Completion token: {completion_tokens}")

                if total_time>0:
                    print("Generation speed : "f"{completion_tokens/total_time:.2f} tokens/sec")
            else:
                print("Generation speed :  token usage not provided by server ")
            return {
                "response": content_string,
                "tokens": completion_tokens,
                "time": end_time - start_time,
            }      
                
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response : {e}")
    
    def generate_with_tools(self, user_message: str, model_name: Optional[str] = None) -> Optional[str]:
        """Send a message to the LLM with tool calling enabled and return the final response."""
        self.memory.add_user_message(user_message)
        model = model_name or self.get_model_name()
        try:
            messages = [
                *self.memory.get_history(),
                {"role": "system", "content": TOOL_INSTRUCTIONS},
            ]
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
                temperature=0.3,
                max_tokens=self.max_tokens,
            )

            message = response.choices[0].message

            if message.tool_calls:
                messages.append(message)
                for tool_call in message.tool_calls:
                    print(f"\n[Tool: {tool_call.function.name}({tool_call.function.arguments})]")
                    result = run_tool(tool_call.function.name, tool_call.function.arguments)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    })

                print("\n Assistant: ", end="", flush=True)
                stream = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=self.max_tokens,
                    stream=True,
                )
                content_parts = []
                sentence_buffer = ""
                for chunk in stream:
                    if not chunk.choices:
                        continue
                    token = chunk.choices[0].delta.content
                    if token:
                        print(token, end="", flush=True)
                        content_parts.append(token)
                        if self.is_voice_mode_enabled:
                            sentence_buffer += token
                            if any(p in sentence_buffer for p in (".", "!", "?", "\n")):
                                sentence = sentence_buffer.strip()
                                if sentence:
                                    audio = self.tts_engine.generate_speech(sentence)
                                    self.tts_engine.play_audio(audio)
                                sentence_buffer = ""
                print()
                if self.is_voice_mode_enabled and sentence_buffer.strip():
                    audio = self.tts_engine.generate_speech(sentence_buffer.strip())
                    self.tts_engine.play_audio(audio)
                content = "".join(content_parts)
            else:
                content = message.content or ""
                print(f"\n Assistant: {content}")
                if self.is_voice_mode_enabled and content:
                    audio = self.tts_engine.generate_speech(content)
                    self.tts_engine.play_audio(audio)

            if not content:
                raise ValueError("The model returned an empty response.")

            self.memory.add_ai_message(content)
            self.memory.trim_history()
            return None
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response: {e}")
            return None

    def set_voice_mode(self, is_voice_mode_enabled: bool):
        self.is_voice_mode_enabled = is_voice_mode_enabled

    def generate_streaming_voice(self, user_message: str, model_name: Optional[str] = None) -> Optional[str]:
        """Stream LLM response and play TTS audio sentence-by-sentence with TTFA metrics."""
        self.memory.add_user_message(user_message)
        start_time = time.perf_counter()
        first_audio_time = None
        content_parts = []
        sentence_buffer = ""

        def mark_first_audio():
            nonlocal first_audio_time
            if first_audio_time is None:
                first_audio_time = time.perf_counter()

        print("\n Assistant: ", end="", flush=True)
        try:
            stream = self.client.chat.completions.create(
                model=model_name or self.get_model_name(),
                messages=self.memory.get_history(),
                temperature=0.3,
                max_tokens=self.max_tokens,
                stream=True,
            )

            for chunk in stream:
                if not chunk.choices:
                    continue
                token = chunk.choices[0].delta.content
                if token:
                    print(token, end="", flush=True)
                    content_parts.append(token)
                    sentence_buffer += token
                    if any(p in sentence_buffer for p in (".", "!", "?", "\n")) or (
                        len(sentence_buffer) >= 20 and any(p in sentence_buffer for p in (",", ";", ":"))
                    ):
                        sentence = sentence_buffer.strip()
                        if sentence:
                            self.tts_engine.stream_speech(sentence, on_first_audio=mark_first_audio)
                        sentence_buffer = ""

            print()
            if sentence_buffer.strip():
                self.tts_engine.stream_speech(sentence_buffer.strip(), on_first_audio=mark_first_audio)

            end_time = time.perf_counter()
            content = "".join(content_parts)
            if not content:
                raise ValueError("The model returned an empty response.")

            self.memory.add_ai_message(content)
            self.memory.trim_history()

            print("\n------ Voice Performance Metrics ------")
            if first_audio_time is not None:
                print(f"TTFA (Time To First Audio): {first_audio_time - start_time:.2f}s")
            print(f"Total Time: {end_time - start_time:.2f}s")
            return None
        except Exception as e:
            self.memory.pop()
            print(f"Error generating response: {e}")
            return None