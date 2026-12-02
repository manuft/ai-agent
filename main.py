import argparse
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat.chat_completion_message import ChatCompletionMessage
from openai.types.chat.chat_completion_message_param import ChatCompletionMessageParam

from call_function import available_functions, call_function
from prompts import system_prompt


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()

def get_api_key() -> str:
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("api key not found :(")
    else:
        return api_key

def main():
    args : argparse.Namespace = parse_arguments()
    api_key : str = get_api_key()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    # Create list of messages
    messages : list[ChatCompletionMessageParam] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    for _ in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )

        message: ChatCompletionMessage = response.choices[0].message
        messages.append(message)
        answer = message.content

        if message.tool_calls:
            for tool_call in message.tool_calls:
                #function_args = json.loads(tool_call.function.arguments or "{}")
                #print(f"Calling function: {tool_call.function.name}({function_args})")
                result_message = call_function(tool_call=tool_call, verbose=args.verbose)
                if not result_message["content"]:
                    raise Exception("function call had no result message")
                if args.verbose:
                    print(f"-> {result_message['content']}")

                messages.append(result_message)
        else:
            print(answer)
            sys.exit(0)

        if not response.usage:
            raise RuntimeError("failed API request")
        prompt_tokens = response.usage.prompt_tokens
        completion_tokens = response.usage.total_tokens

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {completion_tokens}")

    # if after 20 iterations theres still no final response
    print("couldn't reach a final response after 20 iterations of calls")
    sys.exit(1)



if __name__ == "__main__":
    main()
