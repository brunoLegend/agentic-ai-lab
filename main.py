from ollama import chat

MODEL = "qwen3.8:27b-q4_K_M"
SYSTEM_PROMPT = "You are a business analyst."

def validate_str(value: str) -> str | None:
    """
    Validates that the input is a non-empty string.

    Args:
        value (str): The input value to validate.

    Returns:
        str | None: The validated string if valid, otherwise None.
    """
    if isinstance(value, str) and value.strip():
        print (value.strip())
        return value.strip()
    return None



def analyze_business_idea(idea: str) -> str:
    """
    Analyzes a business idea and provides feedback.

    Args:
        idea (str): The business idea to analyze.

    Returns:
        str: Feedback on the business idea.
    
    """
    validated_idea = validate_str(idea)
    if not validated_idea:
        return "Invalid business idea provided."

    response = chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze the following business idea: {validated_idea}"}
        ]
    )
    return response.message.content or ""

if __name__ == "__main__":
    business_idea = input("Enter your business idea: ")
    feedback = analyze_business_idea(business_idea)
    print("Feedback on your business idea:")
    print(feedback)