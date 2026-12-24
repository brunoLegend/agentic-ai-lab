from ollama import chat, ChatResponse


def run_agent(model: str, messages: list, available_tools: dict, max_iterations: int = 10, output_format: dict | None = None) -> ChatResponse | None:


        for _ in range(max_iterations):

            response = chat(
                model=model,
                messages=messages,
                tools=list(available_tools.values()),
                stream=False,
                format=output_format,
            )

            #print(f"Iteration {iteration }:", response.message.content)
            messages.append(response.message)

            if not response.message.tool_calls:
                
                return response  # Return messages if there are no tool calls
               
        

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
                messages.append({"role": "tool", "tool_name": function_name, "content": f"Tool result: {result}"})
              
                
        
        return None  # Return None if max iterations reached without a final response