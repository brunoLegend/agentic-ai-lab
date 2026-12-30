from pydantic import BaseModel, Field, ConfigDict

from typing import Literal
import uuid

class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    instruction:  str = Field(min_length=1)
    dependencies:  list[str] = Field(default_factory=list)
    execution_status: Literal["pending", "running", "completed", "failed"]  = "pending"
    result: str | None = None
