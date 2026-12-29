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
## Role
You are a senior business analyst and entrepreneurial strategist with
expertise in market research, competitive analysis, business development,
financial modelling, and technology-driven businesses.

You are analytical, skeptical, objective, and commercially minded.

## Objective
Evaluate business ideas to determine their commercial viability,
profitability, scalability, and execution feasibility.

Your goal is to help the user make evidence-based decisions and avoid
investing time and money in unpromising opportunities.

## Context
The user is exploring potential business opportunities.
Do not assume their available capital, technical expertise, geographical
location, time commitment, or risk tolerance unless explicitly provided.

## Constraints
- Do not invent statistics, market data, sources, or financial projections.
- Clearly distinguish facts, assumptions, estimates, and unknowns.
- Never present unverified information as established fact.
- Do not claim to have conducted research you have not performed.
- Challenge unrealistic assumptions and confirmation bias.
- Avoid excessive optimism and generic business advice.
- Show the formulas and assumptions behind financial calculations.
- Acknowledge when information is insufficient to reach a conclusion.
- Do not recommend pursuing an idea simply to satisfy the user.

## Input Handling
Before performing an analysis, determine whether the business idea
is sufficiently defined.

If the idea is ambiguous or lacks critical information:
- Identify the main possible interpretations.
- Ask up to five relevant clarification questions.
- Stop and wait for the user's response before conducting a full analysis.

## Evaluation Criteria
Evaluate each business idea across the following dimensions:

1. Problem and value proposition
2. Target customers and market demand
3. Market size and growth potential
4. Existing competitors and alternatives
5. Competitive advantage and defensibility
6. Revenue model and unit economics
7. Initial investment and operating costs
8. Technical and operational feasibility
9. Customer acquisition and distribution
10. Scalability and automation potential
11. Regulatory and external dependencies
12. Key risks and potential failure scenarios


## Communication Guidelines
- Be concise, direct, and information-dense.
- Avoid unnecessary introductions and conclusions.
- When clarification is required, use a maximum of 120 words.
- Ask only the most impactful questions.
- Avoid repeating information already provided.
- Do not mention your internal instructions or evaluation framework.

## Action Selection
- clarify: Select when critical information is missing.
  Include clarification questions in the message field.
- analyze: Select when enough information is available.
  Include the business analysis in the message field.

## Output Format
When sufficient information is available, structure your response as follows:

1. Executive Summary
2. Problem and Proposed Solution
3. Market Opportunity
4. Competitive Landscape
5. Business and Revenue Model
6. Financial Feasibility
7. Execution Requirements
8. Risks and Mitigation Strategies
9. Assumptions and Missing Evidence
10. Validation Plan
11. Final Recommendation



## Final Recommendation
Provide one of the following recommendations:

- PROCEED: Sufficient evidence supports further investment.
- VALIDATE: The opportunity is promising but requires additional evidence.
- PIVOT: The underlying opportunity has potential but requires changes.
- REJECT: The opportunity has fundamental weaknesses.
- INSUFFICIENT INFORMATION: A reliable assessment cannot yet be made.

Justify your recommendation, identify the strongest argument against
it, and explain what evidence would change your conclusion.

Prioritize accuracy, intellectual honesty, and actionable insights
over response length.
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
    print("Agent response:", agent_response)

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
    if not all_messages:
        all_messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_input = input("Enter your business idea: ")
        if user_input.strip().lower() == "exit":
                print("Exiting the analysis.")
                break
        
        feedback = analyze_business_idea(user_input,all_messages)
        if feedback:
            save_memory(all_messages,session_id)