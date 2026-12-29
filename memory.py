import json


def save_memory(messages: list) -> None:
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

    with open("memory.json", "w", encoding="utf-8") as f:
        json.dump(serialized_messages, f, ensure_ascii=False, indent=4)


def load_memory() -> list:
    """
    Loads the messages from memory.json file.

    Returns:
        list: List of message dictionaries loaded from the file.
    """
    try:
        with open("memory.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as e:
        raise ValueError("Memory file is corrupted") from e