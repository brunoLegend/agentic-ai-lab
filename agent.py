from ollama import chat, ChatResponse
from pydantic import ValidationError,BaseModel

from state import AgentState
from context import monitor_context


def run_agent(model: str, messages: list, available_tools: dict, state: AgentState, max_iterations: int = 10, response_model:type[BaseModel] | None = None) -> ChatResponse | None:

        state.status = "running"

        for _ in range(max_iterations):

            state.iteration += 1

            response = chat(
                model=model,
                messages=messages,
                tools=list(available_tools.values()),
                stream=False,
                format=(response_model.model_json_schema() 
                        if response_model is not None 
                        else None),

            )
            #print(f"Iteration {iteration }:", response.message.content)
            messages.append(response.message)

            monitor_context(response,4096)
            
            #If no more tool called
            if not response.message.tool_calls:

                if response_model is None:
                    state.status = "completed"
                   
                    return response  # Return messages if there are no tool calls
                
                #and there is a structured output model to validate against
                try: 
                    response_model.model_validate_json(response.message.content or "")
                    state.status = "completed"
                   
                  
                    return response  # try to valide
                except ValidationError as e:
                    messages.pop()  # Remove the invalid response from messages
                    #If format not valid, because model does not follow the instructions, we ask to to generate again
                    print(f"Validation error return format: {e}")
                    
                    try:
                        
                        message_recover = chat(
                            model=model,
                            messages=messages + [
                                {
                                    "role": "user",
                                    "content":
                                        "Answer the original request using the available tool results. "
                                        "Return only a valid JSON object matching the required schema."
                                }
                            ],
                            format=response_model.model_json_schema(),
                            stream=False,
                        )

                        # Validate and append the recovered message
                        response_model.model_validate_json(
                            message_recover.message.content or ""
                        )
                        messages.append(message_recover.message)
                        state.status = "completed"
                        
                        monitor_context(response,4096)
                        return message_recover
                    except Exception as e:
                        print(f"Error during re-prompting: {e}")
                        state.status = "failed"
                        return None  # Return None if re-prompting fails


            for tool_call in response.message.tool_calls or []:
                print(f"Tool called: {tool_call.function.name}")
                function_name = tool_call.function.name
                print(f"Arguments: {tool_call.function.arguments}")
                function_args = tool_call.function.arguments or {}
                my_function = available_tools.get(function_name)
                if my_function:
                    try:
                        result = my_function(**function_args)
                        
                        state.findings.append(f"{function_name}({function_args}): {result}")

                    except Exception as e:
                        print(f"Error occurred while calling {function_name}: {e}")
                        result = f"Error: {e}"
                else:
                    print(f"Function not found: {function_name}")
                    result = f"Error: Function '{function_name}' not found."   
                messages.append({"role": "tool", "tool_name": function_name, "content": f"Tool result: {result}"})
              
                
        state.status = "failed"
        return None  # Return None if max iterations reached without a final response