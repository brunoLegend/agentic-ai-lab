from ollama import chat

def analyze_business_idea (idea: str) -> str:
    """
    Analyzes a business idea and provides feedback.

    Args:
        idea (str): The business idea to analyze.

    Returns:
        str: Feedback on the business idea.
    
    """
    response = chat(
        model="qwen3.8:27b-q4_K_M",
        messages=[
            {"role": "system", "content": "You are a business analyst."},
            {"role": "user", "content": f"Analyze the following business idea: {idea}"}
        ]
    )
    return response.message.content

if __name__ == "__main__":
    business_idea = input("Enter your business idea: ")
    feedback = analyze_business_idea(business_idea)
    print("Feedback on your business idea:")
    print(feedback)