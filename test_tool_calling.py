
from tools import calculate_monthly_revenue, calculate_monthly_profit, calculate_annual_profit
from agent import run_agent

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

    response = run_agent(available_tools=available_tools, model="gpt-oss:20b", messages=all_messages, max_iterations=MAX_ITERATIONS)

    if response is not None:
        print("Agent response:", response.message.content)
    else:
        print("Agent did not provide a final response after maximum iterations. - meaning that agent kept calling tools and did not reach a final answer.")
    #rint(f"Iteration {iteration }:", response.message.content)
    


    