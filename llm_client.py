from ollama import chat, ChatResponse
from pydantic import ValidationError,BaseModel

class OllamaClient:
    
    def __init__(self, model:str):
        self.model = model

    def call_model(self,messages: list, available_tools: dict | None = None,response_model:type[BaseModel] | None = None) -> ChatResponse:
        return chat(
                        model=self.model,
                        messages=messages,
                        tools=(
                            list(available_tools.values())
                            if available_tools is not None
                            else None
                        ),
                        stream=False,
                        format=(response_model.model_json_schema() 
                                if response_model is not None 
                                else None),
        
            )
