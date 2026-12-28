from pydantic import BaseModel, Field, ConfigDict

from typing import Literal

class AgentState(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    objective: str
    status: Literal["pending", "running", "completed", "failed"]  = "pending"
    completed_tasks: list[str] = Field(default_factory=list)
    pending_tasks: list[str] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)
    iteration: int = 0
