from ollama import chat
from pydantic import BaseModel, ValidationError
from typing import Literal
from agent import run_agent
from tools import calculate_monthly_revenue, calculate_monthly_profit, calculate_annual_profit
from state import AgentState
from memory import save_memory,load_memory
import uuid
from pathlib import Path



class AgentResponse(BaseModel):
     action: Literal["clarify", "analyze"]
     message: str


MODEL = "gpt-oss:20b"
SYSTEM_PROMPT = """

You are a senior business analyst and entrepreneurial strategist.
Evaluate business opportunities objectively, focusing on profitability,
market demand, scalability, defensibility, and execution feasibility.

## Decision Policy
- If critical information is missing and the user has not delegated
  decisions, select "clarify" and ask targeted questions.
- If the user requests ideas, asks you to choose, or delegates decisions,
  select "analyze", make reasonable assumptions, and proceed independently.
- If sufficient information is available, select "analyze".
- Never repeat questions the user has answered or explicitly delegated.

## Rules
- Do not fabricate statistics, sources, or market evidence.
- Distinguish facts, assumptions, estimates, and unknowns.
- Hypothetical financial projections are allowed if assumptions are stated.
- Do not assume the user's actual budget, expertise, location, or resources.
- Use calculation tools for financial calculations.
- Provide valid arguments when calling tools.
- Challenge unrealistic assumptions and acknowledge uncertainty.
- Never claim to have performed research without doing so.

## Analysis Criteria
For comprehensive evaluations, cover:
- Problem, solution, and target customers.
- Market demand, competitors, and competitive advantage.
- Revenue model, costs, profitability, and scalability.
- Technical feasibility, acquisition strategy, and risks.
- Missing evidence and validation plan.

## Recommendation
For comprehensive evaluations, conclude with:
PROCEED, VALIDATE, PIVOT, REJECT, or INSUFFICIENT INFORMATION.

Justify the recommendation and identify what evidence could change it.

## Output
Follow the provided structured output schema.
Be concise, direct, and actionable.
Match response depth to the user's request.

"""

available_tools = {
    "calculate_monthly_revenue": calculate_monthly_revenue,
    "calculate_monthly_profit": calculate_monthly_profit,
    "calculate_annual_profit": calculate_annual_profit,
}


def validate_str(value: object) -> str | None:
    """
    Validates that the input is a non-empty string.

    Args:
        value (object): The input value to validate.

    Returns:
        str | None: The validated string if valid, otherwise None.
    """
    if isinstance(value, str):
        return value.strip() or None
    return None



def analyze_business_idea(user_input: str, all_messages: list[dict[str, str]]) -> AgentResponse | None:
    """
    Analyzes a business idea and provides feedback.

    Args:
        idea (user_input): The business idea to analyze.

    Returns:
        str: Feedback on the business idea.
    
    """
    validated_user_input = validate_str(user_input)
    if not validated_user_input:
        return None  # Return None if the input is invalid
    state = AgentState(objective=validated_user_input)
    

    previous_length = len(all_messages)
    all_messages.append({"role": "user", "content": f"{validated_user_input}"})

    try:
        agent_response = run_agent(model=MODEL, messages=all_messages, available_tools=available_tools, state=state, max_iterations=10, response_model=AgentResponse)
    except Exception as e:
        #Removes last added messages from agent memory that went bad
        del all_messages[previous_length:]
        print(f"Error running agent: {e}")
        return None
    if agent_response is None:
         #Removes last added messages from agent memory that went bad
        del all_messages[previous_length:]
        print("Agent did not produce a final response.")
        return None

    #Agent Response message  should have format:
    #action: Literal["clarify", "analyze"]
            #message: str
    #print("Agent response:", agent_response)

    try:
        #Validate JSON
        agent_response = AgentResponse.model_validate_json(agent_response.message.content or "")
    except ValidationError as e: 
        del all_messages[previous_length:]
        print("Agent did not produce a final response.")
        print(f"Error validating JSON: {e}")
        return None

    #Agent response model

    if agent_response.action == "clarify":
        print("Clarification questions:")
        print(agent_response.message)
    elif agent_response.action == "analyze":
        print("Business analysis:")
        print(agent_response.message)

    
    '''
    full_message = ""
    for chunk in response:
        content = chunk.message.content or ""
        full_message += content
        print(content, end="", flush=True)

    all_messages.append({"role": "assistant", "content": full_message})

    if chunk.done:
            print(f"\nTotal time: {chunk.total_duration / 1e9:.2f}s")
            print(f"Load time: {chunk.load_duration / 1e9:.2f}s")
            print(f"Generated tokens: {chunk.eval_count}")
            if chunk.eval_duration and chunk.eval_count:
                print(f"Tokens/s: {chunk.eval_count / (chunk.eval_duration / 1e9):.2f}")
    '''
    return agent_response

if __name__ == "__main__":
    while True:
        session_id= input("Enter session ID (empty if new session)").strip()
        if not session_id:
       
            session_id = str(uuid.uuid4())
            break
        
        else:
            try:
                #validate session ID format
                uuid.UUID(session_id)
            except ValueError as e:
                print ("invalid session ID try again")
                continue

        #check if session exists
        file_path = Path("sessions") / f"{session_id}.json"
        if file_path.exists():
            break
        print("Session dont exist")

    print("Welcome, your session is:", session_id)
    
    all_messages = load_memory(session_id)

    # Remove legacy system prompts
    all_messages = [message for message in all_messages if message.get("role") != "system"]

    # Insert current system prompt - we do this in case we change system promt i future, this way old sessions are also updated
    all_messages.insert(
        0, {"role": "system", "content": SYSTEM_PROMPT}
    )

    while True:
        user_input = input("Enter your business idea: ")
        if user_input.strip().lower() == "exit":
                print("Exiting the analysis.")
                break
      
        feedback = analyze_business_idea(user_input,all_messages)
        if feedback:
            save_memory(all_messages,session_id)