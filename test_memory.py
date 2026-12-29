from memory import save_memory, load_memory
from uuid import uuid4
from pathlib import Path


def test_session_isolation():
    session_a = str(uuid4())
    session_b = str(uuid4())

    messages_a = [
        {"role": "user", "content": "TikTok business"}
    ]

    messages_b = [
        {"role": "user", "content": "Parking application"}
    ]

    try:
        # Test session A
        save_memory(messages_a, session_a)
        assert load_memory(session_a) == messages_a

        # Test session B
        save_memory(messages_b, session_b)
        assert load_memory(session_b) == messages_b

        # Test session isolation
        assert load_memory(session_a) == messages_a

        # Test nonexistent session
        assert load_memory(str(uuid4())) == []

        print("All memory tests passed!")

    finally:
        # Remove generated test files
        for session_id in [session_a, session_b]:
            file_path = Path("sessions") / f"{session_id}.json"
            file_path.unlink(missing_ok=True)


if __name__ == "__main__":
    test_session_isolation()