from pydantic import   BaseModel, Field
import uuid
from task import Task
from pydantic import model_validator

class Plan (BaseModel):
    id : str = Field(default_factory=lambda: str(uuid.uuid4()))
    objective: str = Field (min_length=1)
    tasks: list[Task] = Field(min_length=1)
    
    @property
    def execution_status(self) -> str:
        
            if any (task.execution_status== "failed" for task in self.tasks ) :
                return "failed"
            elif all(task.execution_status== "completed" for task in self.tasks ):
                return "completed"
            elif all(task.execution_status== "pending" for task in self.tasks ):
                return "pending"
            else: 
                return "running"

    @model_validator(mode="after")                       
    def validate_tasks(self) :

        task_ids =  {task.id for task in self.tasks}

        for task in self.tasks:
             for dependency in task.dependencies:
                  
                  if dependency not in task_ids or dependency==task.id:
                   raise ValueError("Invalid task dependency")                       
        return self