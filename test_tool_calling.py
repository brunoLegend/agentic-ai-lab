from ollama import chat
from tools import calculate_monthly_revenue, calculate_monthly_profit, calculate_annual_profit

available_tools = {
    "calculate_monthly_revenue": calculate_monthly_revenue,
    "calculate_monthly_profit": calculate_monthly_profit,
    "calculate_annual_profit": calculate_annual_profit,
}

all_messages = []
MAX_ITERATIONS = 10

while True:
    user_input = input("Enter your request (or 'exit' to quit): ")
    if user_input.lower() == 'exit':
        break

    all_messages.append({"role": "user", "content": user_input})

    for iteration in range(MAX_ITERATIONS):

        response = chat(
            model="gpt-oss:20b",
            messages=all_messages,
            tools=list(available_tools.values()),
            stream=False
        )

        #rint(f"Iteration {iteration }:", response.message.content)
        all_messages.append(response.message)

        if not response.message.tool_calls:
            print("ex:",response.message.content)
            break  # No tool calls, exit the loop
    

        for tool_call in response.message.tool_calls or []:
            print(f"Tool called: {tool_call.function.name}")
            function_name = tool_call.function.name
            print(f"Arguments: {tool_call.function.arguments}")
            function_args = tool_call.function.arguments or {}
            my_function = available_tools.get(function_name)
            if my_function:
                try:
                    result = my_function(**function_args)
                except Exception as e:
                    print(f"Error occurred while calling {function_name}: {e}")
                    result = f"Error: {e}"
            else:
                print(f"Function not found: {function_name}")
                result = f"Error: Function '{function_name}' not found."   
            all_messages.append({"role": "tool", "tool_name": function_name, "content": f"Tool result: {result}"})
            print(f"Result: {result}")
            
    else:
        print("Warning: Reached max tool iterations without a final response.")