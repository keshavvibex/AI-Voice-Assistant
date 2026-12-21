from voicellm.prompts import SYSTEM_PROMPT
from voicellm.config import settings 

class Conversation:
    def __init__(self):
        self.history = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]
    
    def add_user_message(self,message:str):
        self.history.append({
            "role": "user",
            "content": message
        })

    def add_ai_message(self,message:str):
        self.history.append({
            "role":"assistant",
            "content": message
        })

    def trim_history(self):
        """
        Trim history to max 10 messages, keeping system prompt 
        """
        
        recent_messages = self.history[1:] 

        if len(recent_messages) > settings.MAX_HISTORY_MESSAGES:
            recent_messages = recent_messages[-settings.MAX_HISTORY_MESSAGES:]

        self.history = [
            self.history[0],
            *recent_messages
        ]

    def reset(self):
        self.history = [self.history[0]]
        print(f"Conversation history cleared !!!")

    def show_history(self):
        print("------------Conversation History----------------\n")
        for message in self.history:
            print(f"{message['role']}: {message['content']}")

        print("------------------------------------------------\n")

    def get_history(self):
        return self.history            

    def pop(self):
        if len(self.history) > 1:
            self.history.pop()