
from llm import LLMAPI

def main():
    try:
        llmapi = LLMAPI()
        model_name = llmapi.get_model_name()
        print("LLM Ready. Type 'exit' to quit.")

        while True:
            user_message = input("You : ").strip()

            if user_message.lower() in {'exit', 'quit'}:
                print("Bye Bye !!!")
                break

            if not user_message:
                continue

        
            response = llmapi.generate_text(user_message, model_name)
            print(f"LLM : {response}")

    except Exception as e:
        print(f"Error while generating response : ${e}")


if __name__ == "__main__":
    main()
