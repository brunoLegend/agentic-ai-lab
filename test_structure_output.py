from ollama import chat
from main import AgentResponse, SYSTEM_PROMPT, MODEL, available_tools


messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {
        "role": "user",
        "content": (
            "Use calculate_monthly_revenue to calculate "
            "revenue for 500 customers paying 19.99 euros per month."
        )
    }
]

# Initial LLM call
response = chat(
    model=MODEL,
    messages=messages,
    tools=list(available_tools.values()),
    format=AgentResponse.model_json_schema(),
    stream=False,
    think="low",
    options={"temperature": 0}
)

print("Thinking:", response.message.thinking)
print("Content:", repr(response.message.content))
print("Tool calls:", response.message.tool_calls)

messages.append(response.message)

if response.message.tool_calls:

    # Execute requested tools
    for tool_call in response.message.tool_calls:

        function_name = tool_call.function.name
        arguments = tool_call.function.arguments

        result = available_tools[function_name](**arguments)

        print("Tool executed:", function_name)
        print("Tool result:", result)

        messages.append({
            "role": "tool",
            "tool_name": function_name,
            "content": str(result)
        })

    # Compare structured outputs with and without tools
    for include_tools in [False, True]:

        print(f"\n--- Tools enabled: {include_tools} ---")

        final_messages = messages + [
    {
        "role": "user",
        "content": (
            "Return your final answer strictly as a JSON "
            "object with two fields: action and message. "
            "Action must be either clarify or analyze. "
            "Do not include Markdown or additional text."
        )
    }
]

        final_response = chat(
            model=MODEL,
            messages=messages,
            tools=(
                list(available_tools.values())
                if include_tools else None
            ),
            format=AgentResponse.model_json_schema(),
            stream=False,
            think="low",
            options={"temperature": 0}
        )

        print("Thinking:", final_response.message.thinking)
        print("Content:", repr(final_response.message.content))
        print("Tool calls:", final_response.message.tool_calls)

        if not final_response.message.tool_calls:

            try:
                validated = AgentResponse.model_validate_json(
                    final_response.message.content or ""
                )

                print("VALID:", validated)

            except ValueError as e:
                print("INVALID:", e)

else:

    try:
        validated = AgentResponse.model_validate_json(
            response.message.content or ""
        )

        print("VALID:", validated)

    except ValueError as e:
        print("INVALID:", e)