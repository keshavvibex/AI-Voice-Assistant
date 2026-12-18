
from llm import LLMAPI

def main():
    try:
        llmapi = LLMAPI()
        model_name = llmapi.get_model_name()
        print(f"Connected model: {model_name}")
        print("\nAI Assistant is ready!")
        print("Commands: /reset, /history, /exit\n")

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

            response = llmapi.generate_text(user_message, model_name)
            if response is not None:
                print(f"LLM : {response}")

    except (KeyboardInterrupt, EOFError):
        print("\nBye Bye !!!")
    except Exception as e:
        print(f"Error while generating response : {e}")


if __name__ == "__main__":
    main()
