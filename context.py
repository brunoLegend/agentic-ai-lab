from ollama import ChatResponse

def monitor_context(response: ChatResponse,context_limit: int) -> None:

    #System prompt + conversation history + tools + user message
    input_tokens = response.prompt_eval_count

    #Generated reasoning, response and/or tool calls
    output_tokens = response.eval_count

    context= input_tokens+output_tokens
    remaining_context= context_limit-context

    print("------------utilization:---------------", 100-(remaining_context*100)/context_limit)
    print("remaining: ", remaining_context)

    return None