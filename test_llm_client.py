import pytest
from unittest.mock import patch, Mock
from pydantic import BaseModel

from llm_client import OllamaClient


def test_call_without_tools():
    client = OllamaClient("test-model")
    messages = [{"role": "user", "content": "Hello"}]

    with patch("llm_client.chat") as mock_chat:
        response = client.call_model(messages)

        mock_chat.assert_called_once_with(
            model="test-model",
            messages=messages,
            tools=None,
            stream=False,
            format=None
        )

        assert response is mock_chat.return_value


def test_call_with_tools():
    client = OllamaClient("test-model")
    messages = [{"role": "user", "content": "Calculate profit"}]

    def calculate_profit():
        return 100

    tools = {"calculate_profit": calculate_profit}

    with patch("llm_client.chat") as mock_chat:
        client.call_model(messages, available_tools=tools)

        assert mock_chat.call_args.kwargs["tools"] == [
            calculate_profit
        ]


def test_structured_output():
    class ResponseModel(BaseModel):
        answer: str

    client = OllamaClient("test-model")

    with patch("llm_client.chat") as mock_chat:
        client.call_model([], response_model=ResponseModel)

        assert mock_chat.call_args.kwargs["format"] == (
            ResponseModel.model_json_schema()
        )


def test_model_failure():
    client = OllamaClient("test-model")

    with patch(
        "llm_client.chat",
        side_effect=RuntimeError("Model unavailable")
    ):
        with pytest.raises(RuntimeError, match="Model unavailable"):
            client.call_model([])