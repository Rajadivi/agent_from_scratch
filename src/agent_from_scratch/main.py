from .llm_client import ask_llm_with_tools
from .tools import TOOLS_info_for_llm


def main():
    """
    # call the LLM with the user prompt and no tools
    user_prompt = "Hello, What is an AI agent?"
    response = ask_llm(user_prompt)
    print("User Prompt with No tools:", user_prompt)
    print("AI Response:", response)

    """

    # call the LLM with the user prompt and with tools

    user_prompt_with_tools = "what is the time right now in New Delhi?"
    response_with_tools = ask_llm_with_tools(user_prompt_with_tools, TOOLS_info_for_llm)
    print("User Prompt with tools:", user_prompt_with_tools)
    print("AI Response with tools:", response_with_tools)


if __name__ == "__main__":
    main()
