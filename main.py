
from llm import LLMAPI

def main():
    try:
        llmapi = LLMAPI()
        model_name = llmapi.get_model_name()
        print(f"Connected model: {model_name}")
        print("\nAI Assistant is ready!")
        print("Commands: /reset, /history, /exit\n")
        print("Enter 1. For Normal Repsonse, 2. For Structured Response, 3. For Streaming Response, 4. For Tool Assistance")
        choice = input("Your Choice : ").strip()
        while True:
            user_message = input("You : ").strip()

            if not user_message:
                continue

            if user_message.lower() in {'/exit', 'exit', 'quit'}:
                print("Bye Bye !!!")
                break

            if user_message == "/reset":
                llmapi.memory.reset()
                continue

            if user_message == "/history":
                llmapi.memory.show_history()
                continue

            match choice:
                case '1':
                    response = llmapi.generate_text(user_message, model_name)
                case '2':
                    response = llmapi.get_structured_response(user_message, model_name)
                case '3':
                    response = llmapi.get_streaming_response(user_message, model_name)
                case '4':
                    response = llmapi.generate_with_tools(user_message, model_name)
                case _:
                    response = llmapi.generate_text(user_message, model_name)

            if response is not None:
                print(f"LLM : {response}")

    except (KeyboardInterrupt, EOFError):
        print("\nBye Bye !!!")
    except Exception as e:
        print(f"Error while generating response : {e}")


if __name__ == "__main__":
    main()
