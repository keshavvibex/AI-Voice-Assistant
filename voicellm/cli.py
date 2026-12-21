from voicellm.llm import LLMAPI
import traceback

def run_cli() -> None:
    try:
        llmapi = LLMAPI()
        model_name = llmapi.get_model_name()
        print(f"Connected model: {model_name}")
        print("\nAI Assistant is ready!")
        print("Commands: /reset, /history, /exit\n")
        print("Enter 1. LLM with Tool Assistant, 2. Voice AI")
        choice = input("Your Choice : ").strip()
        while True:
            user_message = input("You : ").strip()

            if not user_message:
                continue

            if user_message.lower() in {"/exit", "exit", "quit"}:
                print("Bye Bye !!!")
                break

            if user_message == "/reset":
                llmapi.memory.reset()
                continue

            if user_message == "/history":
                llmapi.memory.show_history()
                continue

            match choice:
                case "1":
                    response = llmapi.generate_with_tools(user_message, model_name)
                case "2":
                    response = llmapi.generate_streaming_voice(user_message, model_name)
                case _:
                    response = llmapi.generate_with_tools(user_message, model_name)

            if response is not None:
                print(f"LLM : {response}")

    except (KeyboardInterrupt, EOFError):
        print("\nBye Bye !!!")
    except Exception as e:
        print(e.__cause__)
        print(f"Error while generating response : {e}")
        traceback.print_exc()
