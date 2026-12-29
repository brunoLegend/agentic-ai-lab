import json
from pathlib import Path


def save_memory(messages: list,session_id: str) -> None:
    """
    Saves the messages to memory.json file.

    Args:
        messages (list): List of message dictionaries to save.
    """

    serialized_messages=[]

    for message in messages:
        if isinstance(message,dict):
            serialized_messages.append(message)
        else:
            serialized_messages.append(message.model_dump(mode="json",exclude_none=True))
    serialized_messages = [message for message in serialized_messages if message.get("role") != "system"]
    
    file_path=Path("sessions")/f"{session_id}.json"
    print ("saving session info into",file_path)
    file_path.parent.mkdir(exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(serialized_messages, f, ensure_ascii=False, indent=4)


def load_memory(session_id:str) -> list:
    """
    Loads the messages from memory.json file.

    Returns:
        list: List of message dictionaries loaded from the file.
    """
    file_path=Path("sessions")/f"{session_id}.json"
    try:
        
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as e:
        raise ValueError("Memory file is corrupted") from e